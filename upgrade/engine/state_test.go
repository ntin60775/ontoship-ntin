package main

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// spec: docs/plans/upgrade-engine.md#Г4 — status называет версию из печати или
// «неизвестна», дрейф или «не вычислим», пакеты с вердиктами и незавершённый
// прогон; plan идёт в порядке записи реестра и показывает skip.

func TestStatusWithoutStamp(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "skip",
			[]string{"test -f absent.txt"}, step("run", "true")),
	})
	consumer := buildConsumer(t)

	code, stdout, stderr := runEngine(t, producer,
		"status", "--consumer", consumer, "--json")
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	for _, want := range []string{
		`"version": "неизвестна"`,
		`"version_known": false`,
		`"drift": "не вычислим"`,
		`"target": "v1.0.0"`,
		`"verdict": "skip"`,
	} {
		if !strings.Contains(stdout, want) {
			t.Fatalf("status json misses %s: %s", want, stdout)
		}
	}
}

func TestStatusReportsDriftAgainstProducerCanon(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	consumer := buildConsumer(t)
	// The installed copy of the demo skill differs from the producer canon.
	installed := filepath.Join(consumer, ".agents", "skills", "demo")
	if err := os.MkdirAll(installed, 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(installed, "SKILL.md"), []byte("# old\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := writeStamp(consumer, validStamp("v1.0.0")); err != nil {
		t.Fatal(err)
	}

	code, stdout, stderr := runEngine(t, producer,
		"status", "--consumer", consumer, "--json")
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, `"drift": "1 скилл: demo"`) {
		t.Fatalf("status json = %s, want one drifted skill", stdout)
	}
}

func TestGlobalSkillIsNotProjectCanon(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "skip", nil, step("run", "true")),
	})
	global := filepath.Join(producer, "skills", "simplified-technical-russian")
	if err := os.MkdirAll(global, 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(global, "SKILL.md"), []byte("# utr\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	consumer := buildConsumer(t)
	// The consumer carries the regular project skill, so only the global
	// skill is under test here.
	consumerDemo := filepath.Join(consumer, ".agents", "skills", "demo")
	if err := os.MkdirAll(consumerDemo, 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(consumerDemo, "SKILL.md"), []byte("# demo\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := writeStamp(consumer, validStamp("v1.0.0")); err != nil {
		t.Fatal(err)
	}

	// A consumer without the global skill is not missing a project skill.
	code, stdout, stderr := runEngine(t, producer,
		"status", "--consumer", consumer, "--json")
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, `"drift": "нет"`) {
		t.Fatalf("status json = %s, want no drift for a global skill", stdout)
	}

	// An old project copy is not a project skill either: install.sh removes it.
	old := filepath.Join(consumer, ".agents", "skills", "simplified-technical-russian")
	if err := os.MkdirAll(old, 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(old, "SKILL.md"), []byte("# old\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	code, stdout, stderr = runEngine(t, producer,
		"status", "--consumer", consumer, "--json")
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, `"drift": "нет"`) {
		t.Fatalf("status json = %s, want no drift for an old global skill copy", stdout)
	}
}

func TestStatusNamesUnfinishedRun(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil,
			step("ask", "Продолжить?")),
	})
	consumer := buildConsumer(t)
	if code, _, _ := applyWithBriefs(t, producer, consumer); code != exitAsk {
		t.Fatalf("exit = %d, want ask", code)
	}
	code, stdout, stderr := runEngine(t, producer,
		"status", "--consumer", consumer)
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, "незавершённый прогон: ask на пакете alpha") {
		t.Fatalf("status = %q", stdout)
	}
}

func TestPlanListsStepsInRecordOrderAndSkips(t *testing.T) {
	ledger := ledgerOf("v1.0.0",
		record("v1.0.0", []string{"alpha", "beta"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "skip",
			[]string{"test -f absent.txt"},
			step("run", "first"), step("check", "second")),
		"beta": manifest("beta", "stop", nil, step("run", "third")),
	})
	consumer := buildConsumer(t)

	code, stdout, stderr := runEngine(t, producer,
		"plan", "--consumer", consumer)
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	lines := strings.Split(strings.TrimSpace(stdout), "\n")
	if lines[0] != "цель: v1.0.0" {
		t.Fatalf("plan = %q", stdout)
	}
	// The delivery steps lead the plan, then the ledger records in order.
	if !strings.HasPrefix(lines[1], "supply: run ") || !strings.HasPrefix(lines[2], "supply: agent init:") {
		t.Fatalf("plan misses the delivery steps: %q", stdout)
	}
	if !strings.Contains(stdout, "skip: alpha — предикат не выполнен") {
		t.Fatalf("plan misses the skip line: %q", stdout)
	}
	if !strings.Contains(stdout, "beta: run third") {
		t.Fatalf("plan misses the beta step: %q", stdout)
	}
}

func TestStampRoundTripAndSchema(t *testing.T) {
	consumer := buildConsumer(t)
	stamp := newStamp(nil, "v1.0.0", []string{"alpha"})
	if stamp.Schema != stampSchema || stamp.Channel != "unknown" || stamp.Layout != "unknown" {
		t.Fatalf("stamp = %#v", stamp)
	}
	if err := writeStamp(consumer, stamp); err != nil {
		t.Fatal(err)
	}
	read, err := readStamp(consumer)
	if err != nil || read == nil {
		t.Fatalf("readStamp = %#v, err = %v", read, err)
	}
	if read.Version != "v1.0.0" || len(read.Packages) != 1 {
		t.Fatalf("stamp = %#v", read)
	}

	broken := validStamp("v1.0.0")
	broken.Schema = "ontoship-stamp/2"
	if err := writeStamp(consumer, broken); err != nil {
		t.Fatal(err)
	}
	if _, err := readStamp(consumer); err == nil ||
		!strings.Contains(err.Error(), "ontoship-stamp/1") {
		t.Fatalf("readStamp accepted a foreign schema: %v", err)
	}
}

func TestRunLockRefusesASecondRun(t *testing.T) {
	consumer := buildConsumer(t)
	first, err := lockRun(consumer)
	if err != nil {
		t.Fatal(err)
	}
	defer unlockRun(first)
	if _, err := lockRun(consumer); err == nil ||
		!strings.Contains(err.Error(), "замок прогона занят") {
		t.Fatalf("second lock = %v, want a named refusal", err)
	}
}

func TestStatusCountsExtraInstalledSkillAsDrift(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	consumer := buildConsumer(t)
	// The consumer carries demo equal to the canon and a skill the target
	// version does not ship: only the extra one is drift.
	installed := filepath.Join(consumer, ".agents", "skills")
	for _, name := range []string{"demo", "migrate"} {
		if err := os.MkdirAll(filepath.Join(installed, name), 0o755); err != nil {
			t.Fatal(err)
		}
	}
	body := "# demo\n"
	if err := os.WriteFile(filepath.Join(installed, "demo", "SKILL.md"), []byte(body), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(installed, "migrate", "SKILL.md"), []byte("# old\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := writeStamp(consumer, validStamp("v1.0.0")); err != nil {
		t.Fatal(err)
	}
	report, err := buildStatus(producer, consumer)
	if err != nil {
		t.Fatal(err)
	}
	if len(report.DriftSkills) != 1 || report.DriftSkills[0] != "migrate" {
		t.Fatalf("drift = %#v, want the extra skill only", report.DriftSkills)
	}
}

// spec: docs/plans/upgrade-engine.md#Г4 — контроль ядра касается только
// скиллов OntoShip; чужие скиллы проекта не дрейф.
func TestStatusIgnoresProjectOwnedSkill(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	consumer := buildConsumer(t)
	installed := filepath.Join(consumer, ".agents", "skills")
	if err := os.MkdirAll(filepath.Join(installed, "demo"), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(installed, "demo", "SKILL.md"), []byte("# demo\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.MkdirAll(filepath.Join(installed, "project-skill"), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(installed, "project-skill", "SKILL.md"), []byte("# own\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := writeStamp(consumer, validStamp("v1.0.0")); err != nil {
		t.Fatal(err)
	}
	report, err := buildStatus(producer, consumer)
	if err != nil {
		t.Fatal(err)
	}
	if len(report.DriftSkills) != 0 {
		t.Fatalf("drift = %#v, want none for a project-owned skill", report.DriftSkills)
	}
}

// spec: docs/plans/upgrade-engine.md#Г4 — канал ядра определяется только
// по скиллам OntoShip; чужие записи любого типа не делают дерево смешанным.
func TestChannelIgnoresProjectOwnedSkills(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})

	linkConsumer := buildConsumer(t)
	linkSkills := filepath.Join(linkConsumer, ".agents", "skills")
	if err := os.MkdirAll(linkSkills, 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.Symlink(filepath.Join(producer, "skills", "demo"),
		filepath.Join(linkSkills, "demo")); err != nil {
		t.Fatal(err)
	}
	if err := os.MkdirAll(filepath.Join(linkSkills, "project-skill"), 0o755); err != nil {
		t.Fatal(err)
	}
	channel, err := installChannel(producer, linkConsumer, nil)
	if err != nil {
		t.Fatal(err)
	}
	if channel != "link" {
		t.Fatalf("channel = %q, want link with a project-owned directory", channel)
	}

	copyConsumer := buildConsumer(t)
	copySkills := filepath.Join(copyConsumer, ".agents", "skills")
	if err := os.MkdirAll(filepath.Join(copySkills, "demo"), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.Symlink(filepath.Join(producer, "skills", "demo"),
		filepath.Join(copySkills, "project-link")); err != nil {
		t.Fatal(err)
	}
	channel, err = installChannel(producer, copyConsumer, nil)
	if err != nil {
		t.Fatal(err)
	}
	if channel != "copy" {
		t.Fatalf("channel = %q, want copy with a project-owned link", channel)
	}
}

// spec: docs/plans/upgrade-engine.md#решения — решение 12: дрейф — байтовое
// расхождение установленного ядра с каноном целевой версии; лишний файл
// внутри скилла тоже расхождение, не только лишний каталог.
func TestStatusCountsExtraFileInsideSkillAsDrift(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	consumer := buildConsumer(t)
	installed := filepath.Join(consumer, ".agents", "skills", "demo")
	if err := os.MkdirAll(installed, 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(installed, "SKILL.md"), []byte("# demo\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(installed, "EXTRA.md"), []byte("local\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := writeStamp(consumer, validStamp("v1.0.0")); err != nil {
		t.Fatal(err)
	}
	report, err := buildStatus(producer, consumer)
	if err != nil {
		t.Fatal(err)
	}
	if len(report.DriftSkills) != 1 || report.DriftSkills[0] != "demo" {
		t.Fatalf("drift = %#v, want the skill with the extra file", report.DriftSkills)
	}
}

// spec: docs/plans/upgrade-engine.md#Г5 — смешанное состояние без печати:
// версия неизвестна, дрейф не вычислим, план строится по предикатам, а
// dev-печать ниже base читается как «старше базы», не стоп.
func TestMixedStateWithoutStampPlansByPredicates(t *testing.T) {
	ledger := ledgerOf("v1.0.0",
		record("v1.0.0", []string{"state-file", "role-registry"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"state-file": manifest("state-file", "skip",
			[]string{"test -f docs/ops/continue.md"}, step("run", "true")),
		"role-registry": manifest("role-registry", "skip",
			[]string{"test -f .agents/config.toml"}, step("run", "true")),
	})
	// The consumer already went through the transitions: the state file is
	// archived, the role registry is gone, issues/ never existed, no stamp.
	consumer := buildConsumer(t)
	plan, err := buildPlan(producer, consumer, mustLedger(t, producer))
	if err != nil {
		t.Fatal(err)
	}
	var skipped []planStep
	for _, step := range plan.Steps {
		if step.Kind == "skip" {
			skipped = append(skipped, step)
		}
	}
	if len(skipped) != 2 || skipped[0].Package != "state-file" {
		t.Fatalf("plan = %#v, want two skips", plan.Steps)
	}
	status, err := buildStatus(producer, consumer)
	if err != nil {
		t.Fatal(err)
	}
	if status.VersionKnown || status.Drift != "не вычислим" {
		t.Fatalf("status = %#v", status)
	}
}

// mustLedger reads the producer ledger for tests that build a plan by hand.
func mustLedger(t *testing.T, producer string) *Ledger {
	t.Helper()
	ledger, err := ReadLedger(producer)
	if err != nil {
		t.Fatal(err)
	}
	return ledger
}

// spec: docs/plans/upgrade-engine.md#Г5 — дрейф — байтовое расхождение
// установленного ядра с каноном, а не канал: link-поставка сравнивается по
// байтам, на которые указывает ссылка.
func TestStatusDriftFollowsLinkedInstall(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	consumer := buildConsumer(t)
	installed := filepath.Join(consumer, ".agents", "skills")
	if err := os.MkdirAll(installed, 0o755); err != nil {
		t.Fatal(err)
	}
	link := filepath.Join(installed, "demo")
	if err := os.Symlink(filepath.Join(producer, "skills", "demo"), link); err != nil {
		t.Fatal(err)
	}
	if err := writeStamp(consumer, validStamp("v1.0.0")); err != nil {
		t.Fatal(err)
	}
	report, err := buildStatus(producer, consumer)
	if err != nil {
		t.Fatal(err)
	}
	if report.Drift != "нет" {
		t.Fatalf("drift = %q, want нет for a link install", report.Drift)
	}

	// A link to other bytes is drift: the content, not the channel, decides.
	other := t.TempDir()
	if err := os.WriteFile(filepath.Join(other, "SKILL.md"), []byte("# other\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.Remove(link); err != nil {
		t.Fatal(err)
	}
	if err := os.Symlink(other, link); err != nil {
		t.Fatal(err)
	}
	report, err = buildStatus(producer, consumer)
	if err != nil {
		t.Fatal(err)
	}
	if report.Drift != "1 скилл: demo" {
		t.Fatalf("drift = %q, want the linked skill", report.Drift)
	}
}
