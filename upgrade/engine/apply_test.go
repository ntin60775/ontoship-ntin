package main

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// spec: docs/plans/upgrade-engine.md#Г4 — apply идёт в порядке записи реестра,
// ведёт журнал, умеет resume и abort, требует чистого дерева, различает коды
// выхода 0, 2, 3 и 4.

func TestApplyRunsStepsInLedgerOrder(t *testing.T) {
	// The record order is deliberately not alphabetical: a sort anywhere in
	// the engine would show up as a wrong order file.
	ledger := ledgerOf("v1.0.0",
		record("v1.0.0", []string{"zulu", "alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"zulu": manifest("zulu", "v1.0.0", "stop", nil,
			step("run", `printf 'zulu\n' >> order.txt`)),
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("run", `printf 'alpha\n' >> order.txt`)),
	})
	consumer := buildConsumer(t)

	code, stdout, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, "готово: v1.0.0") {
		t.Fatalf("stdout = %q", stdout)
	}
	order, _ := readFile(t, consumer, "order.txt")
	if order != "zulu\nalpha\n" {
		t.Fatalf("order = %q, want ledger record order", order)
	}
	stamp, err := readStamp(consumer)
	if err != nil || stamp == nil {
		t.Fatalf("stamp = %#v, err = %v", stamp, err)
	}
	if stamp.Version != "v1.0.0" {
		t.Fatalf("stamp version = %q", stamp.Version)
	}
	if len(stamp.Packages) != 2 || stamp.Packages[0] != "zulu" {
		t.Fatalf("stamp packages = %#v", stamp.Packages)
	}
	install, ok := readFile(t, producer, "install-args.log")
	if !ok || !strings.Contains(install, consumer) {
		t.Fatalf("install step log = %q, ok = %v", install, ok)
	}
	// Only the engine's own lock may stay behind: any other uncommitted path
	// means the package commit missed a file.
	for _, path := range rawDirty(t, consumer) {
		if path != ".agents/upgrade/lock" {
			t.Fatalf("uncommitted path after apply: %s", path)
		}
	}
	if tracked, err := git(consumer, "ls-files", "upgrade"); err != nil || tracked != "" {
		t.Fatalf("unexpected tracked upgrade path: %q, %v", tracked, err)
	}
	if _, err := git(consumer, "ls-files", "--error-unmatch", ".agents/upgrade/journal.json"); err != nil {
		t.Fatalf("the journal is not committed with the package: %v", err)
	}
}

func TestApplyNoOpOnTargetState(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("run", "printf 'once\\n' >> order.txt")),
	})
	consumer := buildConsumer(t)

	if code, _, stderr := applyWithBriefs(t, producer, consumer); code != exitOK {
		t.Fatalf("first apply exit = %d, stderr = %s", code, stderr)
	}
	headBefore, err := head(consumer)
	if err != nil {
		t.Fatal(err)
	}
	code, stdout, stderr := applyConsumer(t, producer, consumer)
	if code != exitOK {
		t.Fatalf("second apply exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, "no-op") {
		t.Fatalf("stdout = %q, want no-op", stdout)
	}
	order, _ := readFile(t, consumer, "order.txt")
	if order != "once\n" {
		t.Fatalf("order = %q, want one run", order)
	}
	install, _ := readFile(t, producer, "install-args.log")
	if strings.Count(install, "\n") != 1 {
		t.Fatalf("install log = %q, want one supply run", install)
	}
	headAfter, err := head(consumer)
	if err != nil {
		t.Fatal(err)
	}
	if headBefore != headAfter {
		t.Fatalf("no-op committed a change: %s -> %s", headBefore, headAfter)
	}
}

func TestApplyStopsOnDirtyTreeBeforeFirstStep(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("run", "printf 'ran\\n' >> order.txt")),
	})
	consumer := buildConsumer(t)
	if err := os.WriteFile(filepath.Join(consumer, "dirty.txt"), []byte("x"), 0o644); err != nil {
		t.Fatal(err)
	}

	code, stdout, stderr := applyConsumer(t, producer, consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "грязное дерево") || !strings.Contains(stderr, "dirty.txt") {
		t.Fatalf("stderr = %q, want a named dirty tree", stderr)
	}
	if stdout != "" {
		t.Fatalf("stdout = %q, want empty", stdout)
	}
	if _, ok := readFile(t, consumer, "order.txt"); ok {
		t.Fatal("a step ran on a dirty tree")
	}
}

func TestApplyAskPausesAndResumeContinues(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("run", `printf 'a\n' >> order.txt`),
			step("ask", "Продолжить?"),
			step("run", `printf 'b\n' >> order.txt`)),
	})
	consumer := buildConsumer(t)

	code, stdout, _ := applyWithBriefs(t, producer, consumer)
	if code != exitAsk {
		t.Fatalf("exit = %d, want %d (ask)", code, exitAsk)
	}
	if !strings.Contains(stdout, "ask: Продолжить?") {
		t.Fatalf("stdout = %q", stdout)
	}
	journal, err := readJournal(consumer)
	if err != nil || journal == nil {
		t.Fatalf("journal = %#v, err = %v", journal, err)
	}
	if journal.Pause == nil || journal.Pause.Kind != "ask" {
		t.Fatalf("pause = %#v", journal.Pause)
	}
	order, _ := readFile(t, consumer, "order.txt")
	if order != "a\n" {
		t.Fatalf("order before resume = %q", order)
	}

	code, stdout, stderr := applyConsumer(t, producer, consumer, "--resume", "--answer", "да")
	if code != exitOK {
		t.Fatalf("resume exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, "готово: v1.0.0") {
		t.Fatalf("stdout = %q", stdout)
	}
	order, _ = readFile(t, consumer, "order.txt")
	if order != "a\nb\n" {
		t.Fatalf("order after resume = %q, want only the unfinished step", order)
	}
	journal, err = readJournal(consumer)
	if err != nil || journal == nil || !journal.Finished {
		t.Fatalf("journal after resume = %#v, err = %v", journal, err)
	}
	var answer string
	for _, state := range journal.Steps {
		if state.Type == "ask" {
			answer = state.Answer
		}
	}
	if answer != "да" {
		t.Fatalf("ask answer = %q", answer)
	}
}

func TestApplyAskWithoutAnswerAsksAgain(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("ask", "Продолжить?")),
	})
	consumer := buildConsumer(t)
	if code, _, _ := applyWithBriefs(t, producer, consumer); code != exitAsk {
		t.Fatalf("exit = %d, want ask", code)
	}
	code, stdout, _ := applyConsumer(t, producer, consumer, "--resume")
	if code != exitAsk {
		t.Fatalf("resume without answer exit = %d, want ask", code)
	}
	if !strings.Contains(stdout, "ask: Продолжить?") {
		t.Fatalf("stdout = %q, want the ask again", stdout)
	}
}

func TestApplyAgentPausesWithBrief(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("agent", "Исполнить бриф init"),
			step("run", `printf 'after-brief\n' >> order.txt`)),
	})
	consumer := buildConsumer(t)

	code, stdout, _ := applyConsumer(t, producer, consumer)
	if code != exitBrief {
		t.Fatalf("delivery exit = %d, want %d (brief)", code, exitBrief)
	}
	// The delivery brief comes first; the package's own brief is the pause
	// under test.
	code, stdout, _ = applyConsumer(t, producer, consumer, "--resume")
	if code != exitBrief {
		t.Fatalf("exit = %d, want %d (brief)", code, exitBrief)
	}
	if !strings.Contains(stdout, "бриф:\nИсполнить бриф init") {
		t.Fatalf("stdout = %q", stdout)
	}
	if _, ok := readFile(t, consumer, "order.txt"); ok {
		t.Fatal("a step after the brief ran before the resume")
	}
	code, _, stderr := applyConsumer(t, producer, consumer, "--resume")
	if code != exitOK {
		t.Fatalf("resume exit = %d, stderr = %s", code, stderr)
	}
	order, _ := readFile(t, consumer, "order.txt")
	if order != "after-brief\n" {
		t.Fatalf("order = %q", order)
	}
}

func TestApplyAbortReturnsToBase0(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("run", "printf 'made\\n' > made.txt")),
	})
	consumer := buildConsumer(t)
	base0, err := head(consumer)
	if err != nil {
		t.Fatal(err)
	}

	if code, _, stderr := applyWithBriefs(t, producer, consumer); code != exitOK {
		t.Fatalf("apply exit = %d, stderr = %s", code, stderr)
	}
	if _, ok := readFile(t, consumer, "made.txt"); !ok {
		t.Fatal("the run step did not make made.txt")
	}

	code, stdout, stderr := applyConsumer(t, producer, consumer, "--abort")
	if code != exitOK {
		t.Fatalf("abort exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, "откат к BASE0") {
		t.Fatalf("stdout = %q", stdout)
	}
	after, err := head(consumer)
	if err != nil {
		t.Fatal(err)
	}
	if after != base0 {
		t.Fatalf("head after abort = %s, want BASE0 %s", after, base0)
	}
	if _, ok := readFile(t, consumer, "made.txt"); ok {
		t.Fatal("abort left the run's file behind")
	}
	if journal, err := readJournal(consumer); err != nil || journal != nil {
		t.Fatalf("journal after abort = %#v, err = %v", journal, err)
	}
}

func TestApplyAbortRequiresARun(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("run", "true")),
	})
	consumer := buildConsumer(t)
	code, _, stderr := applyConsumer(t, producer, consumer, "--abort")
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "незавершённого прогона нет") {
		t.Fatalf("stderr = %q", stderr)
	}
}

func TestApplyRejectsDetachedHead(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("run", "true")),
	})
	consumer := buildConsumer(t)
	if _, err := git(consumer, "checkout", "--detach"); err != nil {
		t.Fatal(err)
	}
	code, _, stderr := applyConsumer(t, producer, consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "detached HEAD") {
		t.Fatalf("stderr = %q", stderr)
	}
}

func TestApplyStopsOnFailedRunStep(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("run", "exit 7")),
	})
	consumer := buildConsumer(t)
	code, _, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "не выполнен") {
		t.Fatalf("stderr = %q", stderr)
	}
}

func TestApplyStopsOnFalsePredicate(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop",
			[]string{"test -f absent.txt"},
			step("run", "true")),
	})
	consumer := buildConsumer(t)
	code, _, stderr := applyConsumer(t, producer, consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "предикат не выполнен") {
		t.Fatalf("stderr = %q", stderr)
	}
}

func TestApplySkipsInapplicablePackage(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha", "beta"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "skip",
			[]string{"test -f absent.txt"},
			step("run", "printf 'alpha\\n' >> order.txt")),
		"beta": manifest("beta", "v1.0.0", "stop", nil,
			step("run", "printf 'beta\\n' >> order.txt")),
	})
	consumer := buildConsumer(t)

	// The fresh answer stops at the delivery brief and already names the skip;
	// the resume answer carries it from the journal, not from the verdicts.
	fresh, freshOut, _ := applyConsumer(t, producer, consumer, "--json")
	if fresh != exitBrief || !strings.Contains(freshOut, `"verdict": "skip"`) {
		t.Fatalf("fresh apply = %d, %q, want the skip verdict on the brief", fresh, freshOut)
	}
	code, stdout, stderr := resumeUntilStop(t, producer, consumer, "--json")
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, `"verdict": "skip"`) {
		t.Fatalf("stdout = %q, want the skip verdict", stdout)
	}
	order, _ := readFile(t, consumer, "order.txt")
	if order != "beta\n" {
		t.Fatalf("order = %q, want only the applicable package", order)
	}
}

func TestApplyDryRunNamesStepsWithoutExecuting(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("run", "printf 'ran\\n' >> order.txt")),
	})
	consumer := buildConsumer(t)
	code, stdout, stderr := applyConsumer(t, producer, consumer, "--dry-run")
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	for _, want := range []string{"would run: supply:1", "would agent: supply:2",
		"would run: alpha:1"} {
		if !strings.Contains(stdout, want) {
			t.Fatalf("stdout = %q, want %q", stdout, want)
		}
	}
	if _, ok := readFile(t, consumer, "order.txt"); ok {
		t.Fatal("--dry-run executed a step")
	}
	if journal, err := readJournal(consumer); err != nil || journal != nil {
		t.Fatalf("dry-run wrote a journal: %#v, err = %v", journal, err)
	}
	if dirty := rawDirty(t, consumer); len(dirty) > 0 {
		t.Fatalf("dry-run left the tree dirty: %#v", dirty)
	}
}

func TestApplyResumeWithoutRun(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil, step("run", "true")),
	})
	consumer := buildConsumer(t)
	code, _, stderr := applyConsumer(t, producer, consumer, "--resume")
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "незавершённого прогона нет") {
		t.Fatalf("stderr = %q", stderr)
	}
}

func TestApplyCommitsPackageEndingWithAskOnResume(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("run", `printf 'work\n' > made.txt`),
			step("ask", "Принять результат?")),
	})
	consumer := buildConsumer(t)

	if code, _, stderr := applyWithBriefs(t, producer, consumer); code != exitAsk {
		t.Fatalf("exit = %d, want ask: %s", code, stderr)
	}
	if code, _, stderr := applyConsumer(t, producer, consumer,
		"--resume", "--answer", "да"); code != exitOK {
		t.Fatalf("resume exit = %d, stderr = %s", code, stderr)
	}
	// The package's last step is the ask: its commit must happen on resume,
	// otherwise the tree stays dirty and the next run stops on its own work.
	for _, path := range rawDirty(t, consumer) {
		if path != ".agents/upgrade/lock" {
			t.Fatalf("uncommitted path after resume: %s", path)
		}
	}
	if _, err := git(consumer, "show", "--stat", "--oneline", "HEAD"); err != nil {
		t.Fatalf("no commit after the package: %v", err)
	}
}

func TestApplyAbortAfterPauseAllowsOwnChanges(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("run", `printf 'work\n' > made.txt`),
			step("ask", "Принять результат?")),
	})
	consumer := buildConsumer(t)
	base0, err := head(consumer)
	if err != nil {
		t.Fatal(err)
	}
	if code, _, _ := applyWithBriefs(t, producer, consumer); code != exitAsk {
		t.Fatalf("exit = %d, want ask", code)
	}
	code, _, stderr := applyConsumer(t, producer, consumer, "--abort")
	if code != exitOK {
		t.Fatalf("abort exit = %d, stderr = %s", code, stderr)
	}
	after, err := head(consumer)
	if err != nil {
		t.Fatal(err)
	}
	if after != base0 {
		t.Fatalf("head after abort = %s, want %s", after, base0)
	}
	if _, ok := readFile(t, consumer, "made.txt"); ok {
		t.Fatal("abort left the run's file behind")
	}
}

func TestApplyAbortRefusesForeignChanges(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("ask", "Принять результат?")),
	})
	consumer := buildConsumer(t)
	if code, _, _ := applyWithBriefs(t, producer, consumer); code != exitAsk {
		t.Fatalf("exit = %d, want ask", code)
	}
	if err := os.WriteFile(filepath.Join(consumer, "foreign.txt"), []byte("x"), 0o644); err != nil {
		t.Fatal(err)
	}
	code, _, stderr := applyConsumer(t, producer, consumer, "--abort")
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "чужие правки") || !strings.Contains(stderr, "foreign.txt") {
		t.Fatalf("stderr = %q", stderr)
	}
}

func TestApplyRefusalIsTerminal(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("ask", "Продолжить?")),
	})
	consumer := buildConsumer(t)
	if code, _, _ := applyWithBriefs(t, producer, consumer); code != exitAsk {
		t.Fatalf("exit = %d, want ask", code)
	}
	code, _, stderr := applyConsumer(t, producer, consumer,
		"--resume", "--answer", "нет")
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "ask отклонён оператором") {
		t.Fatalf("stderr = %q", stderr)
	}
	if stamp, err := readStamp(consumer); err != nil || stamp != nil {
		t.Fatalf("refused run wrote a stamp: %#v, err = %v", stamp, err)
	}
	// A repeated apply asks again (decision 10).
	if code, _, stderr := applyWithBriefs(t, producer, consumer); code != exitAsk {
		t.Fatalf("repeated apply exit = %d, want ask: %s", code, stderr)
	}
}

// spec: docs/plans/upgrade-engine.md#Г4 — упавший шаг не закрывает прогон:
// журнал называет отказ и держит незавершённый шаг для --resume.
func TestApplyFailureKeepsTheRunResumable(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("run", "true"),
			step("run", "exit 7")),
	})
	consumer := buildConsumer(t)
	code, _, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stderr, "не выполнен") {
		t.Fatalf("stderr = %q", stderr)
	}
	journal, err := readJournal(consumer)
	if err != nil || journal == nil {
		t.Fatalf("journal = %#v, err = %v", journal, err)
	}
	if journal.Failed == "" {
		t.Fatal("the journal does not name the failed step")
	}
	if journal.Finished {
		t.Fatal("a failed run was closed as finished")
	}
	// The delivery steps lead the run; the package's first step is done and
	// the failing one stays pending for --resume.
	if journal.Steps[0].Package != supplyPackage || journal.Steps[0].Status != "done" ||
		journal.Steps[1].Status != "done" {
		t.Fatalf("delivery steps = %#v", journal.Steps[:2])
	}
	if journal.Steps[2].Status != "done" || journal.Steps[3].Status != "pending" {
		t.Fatalf("steps = %#v", journal.Steps)
	}
}
