package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"strings"
)

const (
	exitAsk   = 3
	exitBrief = 4
)

// applyOptions are the flags of upgrade apply.
type applyOptions struct {
	dryRun     bool
	resume     bool
	abort      bool
	answer     string
	profile    string
	rolesCheck string
	json       bool
}

// applyReport is the machine answer of upgrade apply --json.
type applyReport struct {
	Result   string          `json:"result"`
	Target   string          `json:"target,omitempty"`
	Executed []string        `json:"executed,omitempty"`
	Paused   *Pause          `json:"paused,omitempty"`
	Skipped  []statusPackage `json:"skipped,omitempty"`
	Base0    string          `json:"base0,omitempty"`
	Note     string          `json:"note,omitempty"`
}

// applyRun executes a fresh run or continues an unfinished one.
func applyRun(root, consumer string, opts applyOptions, stdout, stderr io.Writer) int {
	if opts.abort {
		return abortRun(consumer, opts, stdout, stderr)
	}
	ledger, err := ReadLedger(root)
	if err != nil {
		return stop(stderr, err.Error())
	}
	if problems := ValidateLedger(ledger, root); len(problems) > 0 {
		return stop(stderr, "реестр версий невалиден: "+strings.Join(problems, "; "))
	}
	target, err := ledger.Target()
	if err != nil {
		return stop(stderr, err.Error())
	}
	journal, err := readJournal(consumer)
	if err != nil {
		return stop(stderr, err.Error())
	}
	if opts.resume {
		if journal == nil || journal.Finished {
			return stop(stderr, "незавершённого прогона нет: --resume нечего продолжать")
		}
		if journal.Pause == nil || journal.Pause.Kind != "agent" {
			if err := requireOwnChangesOnly(consumer, journal); err != nil {
				return stop(stderr, err.Error())
			}
		}
	} else {
		if journal != nil && !journal.Finished {
			return stop(stderr, "незавершённый прогон: продолжи --resume или откатись --abort")
		}
		stamp, err := readStamp(consumer)
		if err != nil {
			return stop(stderr, err.Error())
		}
		if stamp != nil && stamp.Version == target {
			drift, err := driftSkills(root, consumer)
			if err != nil {
				return stop(stderr, err.Error())
			}
			if len(drift) == 0 {
				report := applyReport{Result: "no-op", Target: target}
				if err := emitApply(stdout, opts.json, report,
					fmt.Sprintf("no-op: потребитель уже на %s\n", target)); err != nil {
					return stop(stderr, err.Error())
				}
				return exitOK
			}
		}
	}
	if !opts.resume {
		if err := requireCleanTree(consumer); err != nil {
			return stop(stderr, err.Error())
		}
		if _, err := requireWorkBranch(consumer); err != nil {
			return stop(stderr, err.Error())
		}
	}
	if !opts.dryRun {
		lock, err := lockRun(consumer)
		if err != nil {
			return stop(stderr, err.Error())
		}
		defer unlockRun(lock)
	}

	report := applyReport{Result: "done", Target: target}
	var run []runStep
	if opts.resume {
		run, err = stepsOf(root, consumer, journal)
		if err != nil {
			return stop(stderr, err.Error())
		}
		report.Base0 = journal.Base0
	} else {
		verdicts, err := packageVerdicts(root, consumer, ledger)
		if err != nil {
			return stop(stderr, err.Error())
		}
		journal, run, err = newJournal(root, consumer, target, verdicts)
		if err != nil {
			return stop(stderr, err.Error())
		}
		report.Base0 = journal.Base0
		for _, verdict := range verdicts {
			if verdict.Verdict == "stop" {
				return stop(stderr, fmt.Sprintf("пакет %s: %s", verdict.ID, verdict.Reason))
			}
		}
	}
	// The journal carries the verdicts of the run: a resume answers with the
	// same skip lines as the fresh call that stopped at a brief.
	for _, pkg := range journal.Packages {
		if pkg.Verdict != "applicable" {
			report.Skipped = append(report.Skipped, statusPackage{
				ID: pkg.ID, Verdict: pkg.Verdict, Reason: pkg.Reason})
		}
	}
	if pendingSupplyBrief(run, journal) {
		if problems := deliveryProblems(root); len(problems) > 0 {
			return stop(stderr, strings.Join(problems, "; "))
		}
	}
	if opts.dryRun {
		report.Result = "dry-run"
		var lines strings.Builder
		fmt.Fprintf(&lines, "цель: %s\n", target)
		for _, skipped := range report.Skipped {
			fmt.Fprintf(&lines, "skip: %s — %s\n", skipped.ID, skipped.Reason)
		}
		for _, step := range run {
			fmt.Fprintf(&lines, "would %s: %s:%d %s\n",
				step.Step.Type, step.Package, step.Index, firstLine(step.Step.Payload))
			report.Executed = append(report.Executed,
				fmt.Sprintf("%s:%d", step.Package, step.Index))
		}
		if err := emitApply(stdout, opts.json, report, lines.String()); err != nil {
			return stop(stderr, err.Error())
		}
		return exitOK
	}
	if !opts.resume {
		if err := writeJournal(consumer, journal); err != nil {
			return stop(stderr, err.Error())
		}
	}
	for index := 0; index < len(run); index++ {
		step := run[index]
		state := &journal.Steps[index]
		if state.Status == "done" {
			continue
		}
		if journal.Pause != nil && journal.Pause.Package == step.Package &&
			journal.Pause.Index == step.Index {
			// --resume answers the pause: an ask needs the operator's answer,
			// an agent brief was executed by the calling session.
			if step.Step.Type == "ask" {
				if opts.answer == "" {
					if err := emitAsk(stdout, opts.json, step.Step.Payload); err != nil {
						return stop(stderr, err.Error())
					}
					return exitAsk
				}
				if isRefusal(opts.answer) {
					journal.Pause = nil
					journal.Finished = true
					journal.Failed = fmt.Sprintf("ask отклонён оператором: %s", step.Step.Payload)
					if err := writeJournal(consumer, journal); err != nil {
						return stop(stderr, err.Error())
					}
					layout := "unknown"
					if stamp, err := readStamp(consumer); err == nil && stamp != nil {
						layout = stamp.Layout
					}
					note, err := writeUpgradeAct(root, consumer, target,
						opts.profile, opts.rolesCheck, layout, "failed")
					if err != nil {
						return stop(stderr, "ask отклонён оператором: "+
							step.Step.Payload+"; акт не записан: "+err.Error())
					}
					message := "ask отклонён оператором: " + step.Step.Payload
					if note != "" {
						message += "; " + note
					}
					return stop(stderr, message)
				}
				state.Answer = opts.answer
			}
			if step.Step.Type == "agent" {
				if err := recordTouched(consumer, journal); err != nil {
					return stop(stderr, err.Error())
				}
			}
			state.Status = "done"
			journal.Pause = nil
			if err := writeJournal(consumer, journal); err != nil {
				return stop(stderr, err.Error())
			}
			if lastStepOfPackage(run, index) {
				if err := finishPackage(consumer, journal, step.Package); err != nil {
					return stop(stderr, err.Error())
				}
			}
			continue
		}
		switch step.Step.Type {
		case "run", "check":
			var out, errOut bytes.Buffer
			err := runShell(consumer, root, step.Step.Payload, &out, &errOut)
			stdout.Write(out.Bytes())
			if err != nil {
				if touchErr := recordTouched(consumer, journal); touchErr != nil {
					return stop(stderr, fmt.Sprintf("шаг %s:%d (%s) не выполнен: %s%s; правки не записаны: %s",
						step.Package, step.Index, step.Step.Type, err, tail(errOut.String()), touchErr))
				}
				journal.Failed = fmt.Sprintf("шаг %s:%d (%s) не выполнен: %s%s",
					step.Package, step.Index, step.Step.Type, err, tail(errOut.String()))
				if writeErr := writeJournal(consumer, journal); writeErr != nil {
					return stop(stderr, journal.Failed+"; журнал не записан: "+writeErr.Error())
				}
				return stop(stderr, journal.Failed)
			}
			stderr.Write(errOut.Bytes())
			state.Status = "done"
			state.Artifacts = artifactsOf(out.String())
			report.Executed = append(report.Executed,
				fmt.Sprintf("%s:%d", step.Package, step.Index))
			if err := recordTouched(consumer, journal); err != nil {
				return stop(stderr, err.Error())
			}
			if err := writeJournal(consumer, journal); err != nil {
				return stop(stderr, err.Error())
			}
			if lastStepOfPackage(run, index) {
				if err := finishPackage(consumer, journal, step.Package); err != nil {
					return stop(stderr, err.Error())
				}
			}
		case "ask":
			journal.Pause = &Pause{Kind: "ask", Package: step.Package,
				Index: step.Index, Text: step.Step.Payload}
			if err := writeJournal(consumer, journal); err != nil {
				return stop(stderr, err.Error())
			}
			report.Result = "ask"
			report.Paused = journal.Pause
			if err := emitApply(stdout, opts.json, report,
				fmt.Sprintf("ask: %s\n", step.Step.Payload)); err != nil {
				return stop(stderr, err.Error())
			}
			return exitAsk
		case "agent":
			journal.Pause = &Pause{Kind: "agent", Package: step.Package,
				Index: step.Index, Text: step.Step.Payload}
			if err := writeJournal(consumer, journal); err != nil {
				return stop(stderr, err.Error())
			}
			report.Result = "brief"
			report.Paused = journal.Pause
			if err := emitApply(stdout, opts.json, report,
				fmt.Sprintf("бриф:\n%s\n", step.Step.Payload)); err != nil {
				return stop(stderr, err.Error())
			}
			return exitBrief
		}
	}
	stamp, err := readStamp(consumer)
	if err != nil {
		return stop(stderr, err.Error())
	}
	layout := "unknown"
	if stamp != nil {
		layout = stamp.Layout
	}
	if err := validateUpgradeAct(root, consumer, opts.profile, opts.rolesCheck, layout); err != nil {
		return stop(stderr, err.Error())
	}
	applied := []string{}
	for _, pkg := range journal.Packages {
		if pkg.Verdict == "applicable" {
			applied = append(applied, pkg.ID)
		}
	}
	if err := writeStamp(consumer, newStamp(stamp, target, applied)); err != nil {
		return stop(stderr, err.Error())
	}
	journal.Finished = true
	journal.Pause = nil
	journal.Failed = ""
	if err := writeJournal(consumer, journal); err != nil {
		return stop(stderr, err.Error())
	}
	if err := commitPaths(consumer, "upgrade: печать версии "+target,
		[]string{".agents/ontoship.json", ".agents/upgrade/journal.json"}); err != nil {
		return stop(stderr, err.Error())
	}
	note, err := writeUpgradeAct(root, consumer, target,
		opts.profile, opts.rolesCheck, layout, "ok")
	if err != nil {
		return stop(stderr, err.Error())
	}
	report.Note = note
	message := fmt.Sprintf("готово: %s\n", target)
	if note != "" {
		message += note + "\n"
	}
	if err := emitApply(stdout, opts.json, report, message); err != nil {
		return stop(stderr, err.Error())
	}
	return exitOK
}

// runStep pairs a journal step with its manifest step.
type runStep struct {
	Package string
	Index   int
	Step    Step
}

// newJournal builds the journal of a fresh run: BASE0 is the consumer HEAD,
// the delivery steps come first, then the steps of the applicable packages in
// ledger order.
func newJournal(root, consumer, target string, verdicts []Verdict) (*Journal, []runStep, error) {
	base0, err := head(consumer)
	if err != nil {
		return nil, nil, err
	}
	journal := &Journal{Schema: journalSchema, Base0: base0, Head: base0, Target: target}
	var run []runStep
	// The delivery steps are the engine's own and are not a ledger package:
	// the stamp's applied packages stay the transition packages only.
	drift, err := driftedInstalled(root, consumer)
	if err != nil {
		return nil, nil, err
	}
	channel, err := supplyChannel(root, consumer)
	if err != nil {
		return nil, nil, err
	}
	journal.DriftSkills = drift
	journal.SupplyChannel = channel
	supply, err := supplySteps(root, consumer, drift, channel)
	if err != nil {
		return nil, nil, err
	}
	for index, step := range supply {
		journal.Steps = append(journal.Steps, JournalStep{
			Package: supplyPackage, Index: index + 1, Type: step.Type, Status: "pending"})
		run = append(run, runStep{Package: supplyPackage, Index: index + 1, Step: step})
	}
	for _, verdict := range verdicts {
		journal.Packages = append(journal.Packages, JournalPackage{
			ID: verdict.ID, Verdict: verdict.Verdict, Reason: verdict.Reason})
		if verdict.Verdict != "applicable" {
			continue
		}
		for index, step := range verdict.Manifest.Steps {
			journal.Steps = append(journal.Steps, JournalStep{
				Package: verdict.ID, Index: index + 1, Type: step.Type, Status: "pending"})
			run = append(run, runStep{Package: verdict.ID, Index: index + 1, Step: step})
		}
	}
	return journal, run, nil
}

// stepsOf rebuilds the run steps of an unfinished journal from the recorded
// package order and the manifests; a broken manifest is a stop. The delivery
// steps are rebuilt from the engine, not from a manifest.
func stepsOf(root, consumer string, journal *Journal) ([]runStep, error) {
	manifests := map[string]*Manifest{}
	supply, err := supplySteps(root, consumer, journal.DriftSkills, journal.SupplyChannel)
	if err != nil {
		return nil, err
	}
	var run []runStep
	for _, state := range journal.Steps {
		if state.Package == supplyPackage {
			if state.Index < 1 || state.Index > len(supply) {
				return nil, fmt.Errorf("журнал: поставка не несёт шага %d", state.Index)
			}
			run = append(run, runStep{
				Package: supplyPackage,
				Index:   state.Index,
				Step:    supply[state.Index-1],
			})
			continue
		}
		manifest, ok := manifests[state.Package]
		if !ok {
			loaded, err := ValidatePackage(root, state.Package)
			if err != nil {
				return nil, err
			}
			manifests[state.Package] = loaded
			manifest = loaded
		}
		if state.Index < 1 || state.Index > len(manifest.Steps) {
			return nil, fmt.Errorf("журнал: пакет %s не несёт шага %d",
				state.Package, state.Index)
		}
		if want := manifest.Steps[state.Index-1].Type; state.Type != want {
			return nil, fmt.Errorf("журнал: пакет %s: шаг %d в журнале типа %s, манифест %s",
				state.Package, state.Index, state.Type, want)
		}
		run = append(run, runStep{
			Package: state.Package,
			Index:   state.Index,
			Step:    manifest.Steps[state.Index-1],
		})
	}
	// A resume must not silently skip a step the current manifest added, nor
	// run a step the journal never had: the journal names the step count of
	// every applied package.
	for _, state := range journal.Packages {
		if state.Verdict != "applicable" || state.ID == supplyPackage {
			continue
		}
		manifest, ok := manifests[state.ID]
		if !ok {
			loaded, err := ValidatePackage(root, state.ID)
			if err != nil {
				return nil, err
			}
			manifests[state.ID] = loaded
			manifest = loaded
		}
		count := 0
		for _, journalStep := range journal.Steps {
			if journalStep.Package == state.ID {
				count++
			}
		}
		if len(manifest.Steps) != count {
			return nil, fmt.Errorf("журнал: пакет %s: манифест несёт %d шагов, журнал %d",
				state.ID, len(manifest.Steps), count)
		}
	}
	return run, nil
}

// artifactPrefix marks a step output line that names a file the step keeps
// outside the consumer tree: a named copy taken before the edit (decision 11,
// «предел отката»). The line is printed to the operator as is, and the path is
// recorded in the journal, where the act of the delivery finds it.
const artifactPrefix = "artifact: "

// artifactsOf collects the artifact paths a step declared in its output.
func artifactsOf(output string) []string {
	var paths []string
	for _, line := range strings.Split(output, "\n") {
		if !strings.HasPrefix(line, artifactPrefix) {
			continue
		}
		path := strings.TrimSpace(strings.TrimPrefix(line, artifactPrefix))
		if path != "" {
			paths = append(paths, path)
		}
	}
	return paths
}

// emitAsk writes the answer of a repeated ask.
func emitAsk(stdout io.Writer, asJSON bool, text string) error {
	report := applyReport{Result: "ask", Paused: &Pause{Kind: "ask", Text: text}}
	return emitApply(stdout, asJSON, report, fmt.Sprintf("ask: %s\n", text))
}

// recordTouched remembers the paths the run changed, so --abort can tell its
// own changes from someone else's.
func recordTouched(consumer string, journal *Journal) error {
	paths, err := dirtyPaths(consumer)
	if err != nil {
		return err
	}
	known := map[string]bool{}
	for _, path := range journal.Touched {
		known[path] = true
	}
	for _, path := range paths {
		if !known[path] {
			journal.Touched = append(journal.Touched, path)
			known[path] = true
		}
	}
	return nil
}

// isRefusal reports an ask answer that refuses the transition: the refusal is
// terminal, the run ends and a repeated apply asks again.
func isRefusal(answer string) bool {
	switch strings.ToLower(strings.TrimSpace(answer)) {
	case "нет", "no", "n", "отказ":
		return true
	}
	return false
}

// lastStepOfPackage reports whether the step is the last one of its package.
func lastStepOfPackage(run []runStep, index int) bool {
	if index+1 >= len(run) {
		return true
	}
	return run[index+1].Package != run[index].Package
}

// commitPackage commits the changes of one package by name, the run journal
// included: the journal is the resume and abort carrier, not a local file.
// The delivery steps commit as the supply of the core, not as a package.
func commitPackage(consumer, packageID string) error {
	paths, err := dirtyPaths(consumer)
	if err != nil {
		return err
	}
	journal := filepath.Join(".agents", "upgrade", "journal.json")
	if _, err := os.Stat(filepath.Join(consumer, journal)); err == nil {
		paths = append(paths, journal)
	}
	message := "upgrade: пакет " + packageID
	if packageID == supplyPackage {
		message = "upgrade: поставка ядра и init"
	}
	return commitPaths(consumer, message, paths)
}

// finishPackage commits one package and records the new head of the run.
// The recorded head is the commit the next resume or abort starts from; an
// old journal without it stays without it, so old runs never get a reset
// they cannot substantiate.
func finishPackage(consumer string, journal *Journal, packageID string) error {
	if err := commitPackage(consumer, packageID); err != nil {
		return err
	}
	journal.Touched = nil
	if journal.Head != "" {
		current, err := head(consumer)
		if err != nil {
			return err
		}
		journal.Head = current
	}
	return writeJournal(consumer, journal)
}

// abortRun returns the consumer to BASE0, the run's start commit.
func abortRun(consumer string, opts applyOptions, stdout, stderr io.Writer) int {
	journal, err := readJournal(consumer)
	if err != nil {
		return stop(stderr, err.Error())
	}
	if journal == nil {
		return stop(stderr, "незавершённого прогона нет: --abort нечего откатывать")
	}
	if journal.Head == "" {
		return stop(stderr, "журнал без записанной головы прогона: --abort не откатывает; закрой прогон вручную")
	}
	current, err := head(consumer)
	if err != nil {
		return stop(stderr, err.Error())
	}
	if current != journal.Head {
		moved := fmt.Sprintf("голова потребителя %s не равна записанной голове прогона %s: --abort остановлен", current, journal.Head)
		if !journal.Finished {
			return stop(stderr, moved)
		}
		parent, err := git(consumer, "rev-parse", "HEAD^")
		if err != nil || strings.TrimSpace(parent) != journal.Head {
			return stop(stderr, moved)
		}
	}
	if err := requireOwnChangesOnly(consumer, journal); err != nil {
		return stop(stderr, err.Error())
	}
	if _, err := requireWorkBranch(consumer); err != nil {
		return stop(stderr, err.Error())
	}
	// --abort returns the tracked tree to BASE0 and removes the run's own
	// untracked files; reset --hard alone leaves them behind.
	untracked, err := git(consumer, "ls-files", "--others", "--exclude-standard")
	if err != nil {
		return stop(stderr, err.Error())
	}
	own := map[string]bool{}
	for _, path := range journal.Touched {
		own[path] = true
	}
	var remove []string
	for _, path := range strings.Split(strings.TrimSpace(untracked), "\n") {
		path = strings.TrimSpace(path)
		if path != "" && own[path] {
			remove = append(remove, path)
		}
	}
	if len(remove) > 0 {
		args := append([]string{"clean", "-f", "--"}, remove...)
		if _, err := git(consumer, args...); err != nil {
			return stop(stderr, err.Error())
		}
	}
	if _, err := git(consumer, "reset", "--hard", journal.Base0); err != nil {
		return stop(stderr, err.Error())
	}
	if err := removeJournal(consumer); err != nil {
		return stop(stderr, err.Error())
	}
	report := applyReport{Result: "aborted", Base0: journal.Base0}
	message := fmt.Sprintf(
		"откат к BASE0 %s; файлы вне git к BASE0 не возвращаются\n", journal.Base0)
	if err := emitApply(stdout, opts.json, report, message); err != nil {
		return stop(stderr, err.Error())
	}
	return exitOK
}

// emitApply writes the answer of apply: text or one JSON document. A JSON
// answer that cannot be encoded is an error, never a quiet text fallback.
func emitApply(stdout io.Writer, asJSON bool, report applyReport, text string) error {
	if !asJSON {
		fmt.Fprint(stdout, text)
		return nil
	}
	data, err := json.MarshalIndent(report, "", "  ")
	if err != nil {
		return err
	}
	fmt.Fprintf(stdout, "%s\n", data)
	return nil
}

// tail keeps the last line of a step's stderr, for a named refusal.
func tail(text string) string {
	lines := strings.Split(strings.TrimSpace(text), "\n")
	last := strings.TrimSpace(lines[len(lines)-1])
	if last == "" {
		return ""
	}
	return ": " + last
}
