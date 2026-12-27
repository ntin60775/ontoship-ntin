// Package-level probe for the transition packages (upgrade-engine Т08):
// the closed specs of the snapshot are brought to the dry-contract genre, the
// traffic addresses become plan items, the chronicle leaves the text, the
// format is migrated and checked, and the whole package chain reaches
// the ledger target.
package main

import (
	"bytes"
	"encoding/json"
	"errors"
	"os"
	"os/exec"
	"path/filepath"
	"strconv"
	"strings"
	"testing"

	"gopkg.in/yaml.v3"
)

// spec: docs/plans/upgrade-engine.md#Г7 — пакет kb-dry-contract: жанр
// спеки, адреса #Г<n>, вычистка хроники, skip; цепочка пакетов на
// снимке upgrade/probe до цели реестра.
// spec: docs/plans/upgrade-engine.md#Г7 — число брифов цепочки: один init
// плюс по одному на пакет с agent-шагом; журнал и повтор — no-op.

// runPackageAction calls the package script the way the manifest does: as
// `bash <script> <action> <consumer>` with the consumer as the working
// directory.
func runPackageAction(t *testing.T, action, consumer string) (int, string, string) {
	t.Helper()
	script := filepath.Join(repoRoot(t), "upgrade", "packages",
		"kb-dry-contract", "apply.sh")
	cmd := exec.Command("bash", script, action, consumer)
	cmd.Dir = consumer
	var stdout, stderr bytes.Buffer
	cmd.Stdout, cmd.Stderr = &stdout, &stderr
	err := cmd.Run()
	code := 0
	if err != nil {
		var exit *exec.ExitError
		if !errors.As(err, &exit) {
			t.Fatalf("пакет %s: %v", action, err)
		}
		code = exit.ExitCode()
	}
	return code, stdout.String(), stderr.String()
}

// replaceInFile substitutes one literal in a fixture file and fails the test
// when the fixture no longer carries it: a silent no-op replacement would
// turn the session stub into a lie.
func replaceInFile(t *testing.T, path, old, new string) {
	t.Helper()
	data, err := os.ReadFile(path)
	if err != nil {
		t.Fatalf("фикстура: %v", err)
	}
	if !strings.Contains(string(data), old) {
		t.Fatalf("фикстура %s не несёт %q", path, old)
	}
	if err := os.WriteFile(path, []byte(strings.Replace(string(data), old, new, 1)), 0o644); err != nil {
		t.Fatal(err)
	}
}

// cutSection drops a `## ` section to the end of the file: the chronicle of
// the snapshot stays in git, and the fixture carries it at the tail.
func cutSection(t *testing.T, path, heading string) {
	t.Helper()
	data, err := os.ReadFile(path)
	if err != nil {
		t.Fatalf("фикстура: %v", err)
	}
	text := string(data)
	index := strings.Index(text, "\n"+heading)
	if index < 0 {
		t.Fatalf("фикстура %s не несёт раздел %q", path, heading)
	}
	if err := os.WriteFile(path, []byte(text[:index]+"\n"), 0o644); err != nil {
		t.Fatal(err)
	}
}

// executeMapBrief is the calling session's work for the continue-state brief:
// the plan the map calls closed gets `unit: done`, its ticket the merge line.
func executeMapBrief(t *testing.T, consumer string) {
	t.Helper()
	replaceInFile(t, filepath.Join(consumer, "docs", "plans", "stale-unit.md"),
		"unit: open", "unit: done")
	ticket := filepath.Join(consumer, "tickets", "stale-unit", "01-stale-step.md")
	data, err := os.ReadFile(ticket)
	if err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(ticket, append(data,
		"\nСтатус: влит 2026-11-10.\n"...), 0o644); err != nil {
		t.Fatal(err)
	}
}

// executeGenreBrief is the calling session's work for the kb-dry-contract
// brief: Г-ID 1:1, the address moves to a plan item, the chronicle and the
// process state leave the text.
func executeGenreBrief(t *testing.T, consumer string) {
	t.Helper()
	legacy := filepath.Join(consumer, "docs", "plans", "legacy-unit.md")
	replaceInFile(t, legacy, "- **Переход сделан.**", "- **Г1 — Переход сделан.**")
	replaceInFile(t, legacy, "- **Доказательство.**", "- **Г2 — Доказательство.**")
	cutSection(t, legacy, "## Хроника")
	stale := filepath.Join(consumer, "docs", "plans", "stale-unit.md")
	replaceInFile(t, stale,
		"- **Шаг сделан.** Влит 2026-11-10, доказательство — тикет.",
		"- **Г1 — Шаг сделан.** Доказательство — тикет.")
	cutSection(t, stale, "## Хроника")
	replaceInFile(t, filepath.Join(consumer, "tests", "test_legacy_step.py"),
		"#готово", "#Г1")
}

// sessionApply runs apply the way the calling session does: the run stops on
// a brief, the session executes it and answers with --resume. An ask or a
// stop ends the loop and is returned as is. Unlike applyWithBriefs it never
// resumes silently: a chain test must execute the brief's work.
func sessionApply(t *testing.T, producer, consumer string,
	execute func(packageID string)) (int, []string, string, string) {
	t.Helper()
	var briefs []string
	code, stdout, stderr := applyConsumer(t, producer, consumer)
	for resumes := 0; code == exitBrief; resumes++ {
		if resumes >= 9 {
			t.Fatalf("брифы не кончаются: %q", stdout)
		}
		journal, err := readJournal(consumer)
		if err != nil || journal == nil || journal.Pause == nil {
			t.Fatalf("бриф без паузы в журнале: %v, %#v", err, journal)
		}
		briefs = append(briefs, journal.Pause.Package)
		execute(journal.Pause.Package)
		code, stdout, stderr = applyConsumer(t, producer, consumer, "--resume")
	}
	return code, briefs, stdout, stderr
}

// probeSession executes the briefs of the snapshot; the init brief's project
// entry files (AGENTS.md block, .gitignore rows) belong to Т05 and are not
// read by any check of the chain, so the stub names them instead of copying
// the init template into a second carrier.
func probeSession(t *testing.T, consumer string) func(string) {
	return func(packageID string) {
		switch packageID {
		case supplyPackage:
			if _, ok := readFile(t, consumer, "issues/README.md"); !ok {
				t.Fatalf("бриф init: в снимке нет issues/README.md")
			}
		case "continue-state":
			executeMapBrief(t, consumer)
		case "kb-dry-contract":
			executeGenreBrief(t, consumer)
		default:
			t.Fatalf("неизвестный пакет брифа: %s", packageID)
		}
	}
}

// isolatedHome gives the run its own DSH_HOME with the old-shape live layout
// the snapshot carries beside its tree.
func isolatedHome(t *testing.T) {
	t.Helper()
	home := t.TempDir()
	seedHostLayout(t, home)
	t.Setenv("DSH_HOME", home)
}

// spec: docs/plans/upgrade-engine.md#Г7 — манифест объявляет жанр, адреса,
// вычистку и skip; шаги с expect и evidence; verify --package зелёный.
func TestKbDryContractVerifyPackageIsGreen(t *testing.T) {
	code, stdout, stderr := runEngine(t, repoRoot(t), "verify", "--package", "kb-dry-contract")
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, "verify: ok") {
		t.Fatalf("stdout = %q", stdout)
	}
	manifest, err := ValidatePackage(repoRoot(t), "kb-dry-contract")
	if err != nil {
		t.Fatal(err)
	}
	if manifest.OnInapplicable != "skip" || len(manifest.AppliesWhen) != 1 ||
		!strings.Contains(manifest.AppliesWhen[0], "apply.sh\" scan") {
		t.Fatalf("manifest = %#v, want the scan predicate and the skip policy", manifest)
	}
	wantTypes := []string{"run", "agent", "check"}
	if len(manifest.Steps) != len(wantTypes) {
		t.Fatalf("steps = %#v, want run, agent, check", manifest.Steps)
	}
	for index, step := range manifest.Steps {
		if step.Type != wantTypes[index] {
			t.Fatalf("шаг %d: тип %q, ожидался %q", index+1, step.Type, wantTypes[index])
		}
		if step.Expect == "" || step.Evidence == "" {
			t.Fatalf("шаг %d без expect или evidence: %#v", index+1, step)
		}
	}
	for _, want := range []string{"corpus", "scan"} {
		found := false
		for _, step := range manifest.Steps {
			if strings.Contains(step.Payload, want) {
				found = true
			}
		}
		if !found {
			t.Fatalf("шаги не зовут %q: %#v", want, manifest.Steps)
		}
	}
}

// spec: docs/plans/upgrade-engine.md#Г7 — скан называет оба класса находок
// (пункты без Г-ID и адрес на секцию), а на приведённом дереве молчит:
// это же условие применимости пакета.
func TestKbDryContractScanNamesTheOldGenreAndPassesTheConvertedTree(t *testing.T) {
	consumer := buildProbe(t)
	code, stdout, stderr := runPackageAction(t, "corpus", consumer)
	if code != 0 {
		t.Fatalf("corpus exit = %d, stderr = %s", code, stderr)
	}
	for _, want := range []string{
		"пункт «Готово» без Г-ID",
		"адрес не на пункт «Готово»: #готово",
		"## Хроника",
	} {
		if !strings.Contains(stdout, want) {
			t.Fatalf("corpus не назвал %q:\n%s", want, stdout)
		}
	}
	code, _, stderr = runPackageAction(t, "scan", consumer)
	if code != 1 {
		t.Fatalf("scan на старом жанре = %d, want 1; stderr = %s", code, stderr)
	}
	if !strings.Contains(stderr, "без Г-ID") {
		t.Fatalf("stderr = %q, want the named finding", stderr)
	}

	executeGenreBrief(t, consumer)
	code, _, stderr = runPackageAction(t, "scan", consumer)
	if code != 0 {
		t.Fatalf("scan на приведённом дереве = %d, stderr = %s", code, stderr)
	}
}

// spec: docs/plans/upgrade-engine.md#Г7 — бриф не исполнен: шаг check
// останавливает прогон, а не закрывает переход молча.
func TestKbDryContractStopsWhenTheBriefWasNotExecuted(t *testing.T) {
	producer := repoRoot(t)
	consumer := buildProbe(t)
	isolatedHome(t)
	code, briefs, stdout, stderr := sessionApply(t, producer, consumer,
		func(packageID string) {
			if packageID == "continue-state" {
				executeMapBrief(t, consumer)
			}
		})
	if code != exitStop {
		t.Fatalf("exit = %d, want %d; stdout = %s, stderr = %s",
			code, exitStop, stdout, stderr)
	}
	want := []string{"supply", "continue-state", "kb-dry-contract"}
	if strings.Join(briefs, ",") != strings.Join(want, ",") {
		t.Fatalf("брифы = %#v, want %#v", briefs, want)
	}
	if !strings.Contains(stderr, "адрес не на пункт") {
		t.Fatalf("стоп не назвал находку: %s", stderr)
	}
}

// ledgerTarget reads the last ledger record without the code under test:
// the target is data, and a version literal in the test goes stale with every
// new record.
func ledgerTarget(t *testing.T, root string) string {
	t.Helper()
	path := filepath.Join(root, "upgrade", "ledger.yaml")
	data, err := os.ReadFile(path)
	if err != nil {
		t.Fatalf("реестр: %v", err)
	}
	var ledger struct {
		Versions []struct {
			Version string `yaml:"version"`
		} `yaml:"versions"`
	}
	if err := yaml.Unmarshal(data, &ledger); err != nil {
		t.Fatalf("реестр: %v", err)
	}
	if len(ledger.Versions) == 0 {
		t.Fatalf("реестр без записей: %s", path)
	}
	return ledger.Versions[len(ledger.Versions)-1].Version
}

// spec: docs/plans/upgrade-engine.md#Г7 — цепочка пакетов на снимке
// до цели реестра: три брифа (init и по одному на пакет с agent-шагом),
// status и verify зелёные, план на целевом состоянии — skip, повтор — no-op.
// spec: docs/plans/criteria-class-and-runner.md#Г5 — запись v4.0.0 с
// пакетом criteria-class-runner входит в цепочку пакетов реестра.
// spec: docs/plans/specialist-roles-flow.md#Г8 — пакет v5.0.0 останавливает
// цепочку на старом активном юните снимка до ручного перехода оператора.
// spec: docs/plans/spawn-fresh-layout.md#Г6 — запись v6.0.0 с пакетом
// spawn-fresh-layout входит в цепочку пакетов реестра.
// spec: docs/plans/unit-worktree.md#Г7 — пакет unit-worktree останавливает
// цепочку на открытом unit: open и продолжает после ручного закрытия юнита
// оператором.
func TestProbeChainReachesTheTargetAndRepeatsAsNoop(t *testing.T) {
	producer := repoRoot(t)
	consumer := buildProbe(t)
	isolatedHome(t)

	code, briefs, stdout, stderr := sessionApply(t, producer, consumer,
		probeSession(t, consumer))
	if code != exitStop || !strings.Contains(stderr, "specialist-roles-flow") {
		t.Fatalf("пакет specialist-roles-flow не остановил цепочку: %d, %s, %s", code, stdout, stderr)
	}
	executeSpecialistRolesFlowManual(t, consumer)
	code, stdout, stderr = applyConsumer(t, producer, consumer, "--resume")
	if code != exitStop || !strings.Contains(stderr, "unit-worktree") {
		t.Fatalf("пакет unit-worktree не остановил цепочку на открытом юните: %d, stdout=%s, stderr=%s",
			code, stdout, stderr)
	}
	closeOpenUnitsForUnitWorktree(t, consumer)
	code, stdout, stderr = applyConsumer(t, producer, consumer, "--resume")
	if code != exitOK {
		t.Fatalf("прогон после закрытия открытого юнита = %d, stdout = %s, stderr = %s", code, stdout, stderr)
	}
	want := []string{"supply", "continue-state", "kb-dry-contract"}
	if strings.Join(briefs, ",") != strings.Join(want, ",") {
		t.Fatalf("брифы цепочки = %#v, want %#v", briefs, want)
	}

	journal, err := readJournal(consumer)
	if err != nil || journal == nil {
		t.Fatalf("журнал = %#v, err = %v", journal, err)
	}
	if !journal.Finished {
		t.Fatalf("журнал не закрыт: %#v", journal)
	}
	var applied []string
	for _, pkg := range journal.Packages {
		if pkg.Verdict != "applicable" {
			t.Fatalf("пакет %s: вердикт %q", pkg.ID, pkg.Verdict)
		}
		applied = append(applied, pkg.ID)
	}
	if strings.Join(applied, ",") != "continue-state,roles-layout,kb-dry-contract,kb-plan-format,operator-text-rule,criteria-class-runner,specialist-roles-flow,spawn-fresh-layout,unit-worktree" {
		t.Fatalf("журнал: пакеты %#v", applied)
	}

	legacy, _ := readFile(t, consumer, "docs/plans/legacy-unit.md")
	if strings.Contains(legacy, "## Хроника") || !strings.Contains(legacy, "**Г2 — Доказательство.**") {
		t.Fatalf("закрытая спека не приведена к жанру:\n%s", legacy)
	}
	marker, _ := readFile(t, consumer, "tests/test_legacy_step.py")
	if !strings.Contains(marker, "#Г1") || strings.Contains(marker, "#готово") {
		t.Fatalf("адрес трассировки не переведён на пункт:\n%s", marker)
	}

	code, statusOut, stderr := runEngine(t, producer, "status", "--json", "--consumer", consumer)
	if code != exitOK {
		t.Fatalf("status exit = %d, stderr = %s", code, stderr)
	}
	var status statusReport
	if err := json.Unmarshal([]byte(statusOut), &status); err != nil {
		t.Fatalf("status --json: %v: %q", err, statusOut)
	}
	wanted := ledgerTarget(t, producer)
	if status.Version != wanted || !status.VersionKnown || status.Target != wanted {
		t.Fatalf("status = %#v, want target %s", status, wanted)
	}
	if status.Unfinished != "" || status.Drift != "нет" {
		t.Fatalf("status = %#v, want a finished run and no drift", status)
	}
	code, verifyOut, stderr := runEngine(t, producer, "verify", "--consumer", consumer)
	if code != exitOK || !strings.Contains(verifyOut, "verify: ok") {
		t.Fatalf("verify = %d, %q, stderr = %q", code, verifyOut, stderr)
	}

	code, planOut, stderr := runEngine(t, producer, "plan", "--consumer", consumer)
	if code != exitOK {
		t.Fatalf("plan exit = %d, stderr = %s", code, stderr)
	}
	for _, id := range []string{"continue-state", "roles-layout",
		"kb-dry-contract", "kb-plan-format", "operator-text-rule",
		"criteria-class-runner", "specialist-roles-flow",
		"spawn-fresh-layout", "unit-worktree"} {
		if !strings.Contains(planOut, "skip: "+id) {
			t.Fatalf("plan на целевом состоянии не назвал skip: %s\n%s", id, planOut)
		}
	}

	headBefore, err := head(consumer)
	if err != nil {
		t.Fatal(err)
	}
	code, stdout, stderr = applyConsumer(t, producer, consumer)
	if code != exitOK || !strings.Contains(stdout, "no-op") {
		t.Fatalf("повтор = %d, %q, stderr = %q", code, stdout, stderr)
	}
	headAfter, err := head(consumer)
	if err != nil {
		t.Fatal(err)
	}
	if headBefore != headAfter {
		t.Fatalf("no-op сделал коммит: %s -> %s", headBefore, headAfter)
	}
}

// splitPlanWithOpenUnit делит спеку на части вокруг разделителей frontmatter
// и сообщает, что frontmatter несёт `unit: open`.
func splitPlanWithOpenUnit(text string) ([]string, bool) {
	parts := strings.SplitN(text, "---", 3)
	if len(parts) != 3 || !strings.Contains("\n"+parts[1]+"\n", "\nunit: open\n") {
		return nil, false
	}
	return parts, true
}

// executeSpecialistRolesFlowManual — ручной шаг оператора по спеке юнита:
// добавить разделы границ в открытые спеки, «Границу» в тикеты открытых
// юнитов и закоммитить правки до upgrade apply --resume.
func executeSpecialistRolesFlowManual(t *testing.T, consumer string) {
	t.Helper()
	plansDir := filepath.Join(consumer, "docs", "plans")
	plans, err := os.ReadDir(plansDir)
	if err != nil {
		t.Fatal(err)
	}
	const specBlock = "### Архитектурные границы\n\n" +
		"Группы изменений: формат. Владельцы ответственности: автор юнита. " +
		"Разрешённые связи: только тесты. Общие части: нет.\n\n" +
		"### Интерфейсные поверхности\n\nнет.\n"
	const ticketBlock = "\n\n## Граница\n\n" +
		"- Ответственность: правка формата тикета.\n" +
		"- Разрешённые связи: только файлы тикета.\n" +
		"- Общие части: нет.\n" +
		"- Интерфейсные поверхности: нет.\n"

	for _, entry := range plans {
		if !strings.HasSuffix(entry.Name(), ".md") {
			continue
		}
		path := filepath.Join(plansDir, entry.Name())
		raw, err := os.ReadFile(path)
		if err != nil {
			t.Fatal(err)
		}
		text := string(raw)
		if _, ok := splitPlanWithOpenUnit(text); !ok {
			continue
		}
		if !strings.Contains(text, "### Архитектурные границы") {
			lines := strings.Split(text, "\n")
			out := make([]string, 0, len(lines)+6)
			inserted := false
			for _, line := range lines {
				out = append(out, line)
				if !inserted && strings.TrimSpace(line) == "## Рамки" {
					out = append(out, "", specBlock)
					inserted = true
				}
			}
			if !inserted {
				out = append(out, "", "## Рамки", "", specBlock)
			}
			text = strings.Join(out, "\n")
		}
		if err := os.WriteFile(path, []byte(text), 0o644); err != nil {
			t.Fatal(err)
		}

		slug := strings.TrimSuffix(entry.Name(), ".md")
		ticketsDir := filepath.Join(consumer, "tickets", slug)
		tickets, err := os.ReadDir(ticketsDir)
		if err != nil {
			if os.IsNotExist(err) {
				continue
			}
			t.Fatal(err)
		}
		for _, tk := range tickets {
			name := tk.Name()
			if !strings.HasSuffix(name, ".md") || strings.HasSuffix(name, "-ui-scenario.md") {
				continue
			}
			prefix := strings.SplitN(name, "-", 2)[0]
			number, convErr := strconv.Atoi(prefix)
			if convErr != nil || number < 1 {
				continue
			}
			tpath := filepath.Join(ticketsDir, name)
			traw, err := os.ReadFile(tpath)
			if err != nil {
				t.Fatal(err)
			}
			if strings.Contains(string(traw), "## Граница") {
				continue
			}
			if err := os.WriteFile(tpath, []byte(strings.TrimRight(string(traw), "\n")+"\n"+ticketBlock), 0o644); err != nil {
				t.Fatal(err)
			}
		}
	}

	if _, err := git(consumer, "add", "-A"); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "commit", "-qm", "probe: ручной переход specialist-roles-flow"); err != nil {
		t.Fatal(err)
	}
}

// closeOpenUnitsForUnitWorktree моделирует решение оператора закрыть или
// отменить открытый юнит на прежней версии перед обновлением и коммитит это
// в снимок до upgrade apply --resume.
func closeOpenUnitsForUnitWorktree(t *testing.T, consumer string) {
	t.Helper()
	plansDir := filepath.Join(consumer, "docs", "plans")
	plans, err := os.ReadDir(plansDir)
	if err != nil {
		t.Fatal(err)
	}
	closed := 0
	for _, entry := range plans {
		if !strings.HasSuffix(entry.Name(), ".md") {
			continue
		}
		path := filepath.Join(plansDir, entry.Name())
		raw, err := os.ReadFile(path)
		if err != nil {
			t.Fatal(err)
		}
		text := string(raw)
		parts, ok := splitPlanWithOpenUnit(text)
		if !ok {
			continue
		}
		lines := strings.Split(parts[1], "\n")
		for index, line := range lines {
			if line == "unit: open" {
				lines[index] = "unit: cancelled"
			}
		}
		parts[1] = strings.Join(lines, "\n")
		if err := os.WriteFile(path, []byte(strings.Join(parts, "---")), 0o644); err != nil {
			t.Fatal(err)
		}
		closed++
	}
	if closed == 0 {
		t.Fatal("снимок не содержит открытого юнита с unit: open")
	}
	if _, err := git(consumer, "add", "-A"); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "commit", "-qm", "probe: закрытие открытого юнита перед unit-worktree"); err != nil {
		t.Fatal(err)
	}
}
