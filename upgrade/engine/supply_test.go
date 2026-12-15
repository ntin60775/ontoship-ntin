package main

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// spec: docs/plans/upgrade-engine.md#Г6 — apply исполняет scripts/install.sh
// как шаг run и отдаёт init брифом agent; бриф называет проверки плагина и
// покрытие ролей; отказ плагина или пробел покрытия — стоп с названной
// причиной, повтор на целевом состоянии — no-op, --dry-run называет шаги.

// TestSupplyRunsInstallThenHandsTheInitBrief closes К5.1 and К5.2: the run
// step installs the core, then the agent step returns the init brief and the
// run stops at code 4.
func TestSupplyRunsInstallThenHandsTheInitBrief(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil, step("run", "true")),
	})
	consumer := buildConsumer(t)

	code, stdout, stderr := applyConsumer(t, producer, consumer)
	if code != exitBrief {
		t.Fatalf("exit = %d, want %d (brief), stderr = %s", code, exitBrief, stderr)
	}
	// К5.1: the run step executed the producer's install script and the
	// fixture now carries the core.
	install, ok := readFile(t, producer, "install-args.log")
	if !ok || !strings.Contains(install, consumer) {
		t.Fatalf("install step did not run: %q, ok = %v", install, ok)
	}
	installed, ok := readFile(t, consumer, ".agents/skills/demo/SKILL.md")
	if !ok || installed != "# demo\n" {
		t.Fatalf("installed core = %q, ok = %v", installed, ok)
	}
	// К5.2: the agent step carries the plugin and the role coverage checks.
	for _, want := range []string{"spawn_role", "spawn_batch_begin",
		"spawn_batch_end", "roles_check", "Покрытие ролей"} {
		if !strings.Contains(stdout, want) {
			t.Fatalf("brief misses %q: %s", want, stdout)
		}
	}
	journal, err := readJournal(consumer)
	if err != nil || journal == nil {
		t.Fatalf("journal = %#v, err = %v", journal, err)
	}
	if journal.Pause == nil || journal.Pause.Kind != "agent" ||
		journal.Pause.Package != supplyPackage || journal.Pause.Index != 2 {
		t.Fatalf("pause = %#v", journal.Pause)
	}
}

// TestSupplyStopsWithoutTheLayoutPlugin closes the plugin half of К5.3: a
// producer that ships no layout plugin stops the delivery with a named reason
// before the first step, not silently.
func TestSupplyStopsWithoutTheLayoutPlugin(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil, step("run", "true")),
	})
	if err := os.RemoveAll(filepath.Join(producer, "plugins")); err != nil {
		t.Fatal(err)
	}
	consumer := buildConsumer(t)

	code, stdout, stderr := applyConsumer(t, producer, consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d, stdout = %q", code, exitStop, stdout)
	}
	if !strings.Contains(stderr, "плагин dsh-ontoship не поставляется") {
		t.Fatalf("stderr = %q, want the named plugin refusal", stderr)
	}
	if _, ok := readFile(t, producer, "install-args.log"); ok {
		t.Fatal("the delivery ran a step without the plugin")
	}
	if journal, err := readJournal(consumer); err != nil || journal != nil {
		t.Fatalf("journal = %#v, err = %v", journal, err)
	}
}

// TestSupplyStopsOnRoleCoverageGap closes the coverage half of К5.3: a role on
// an undeclared route and a layout that drops a role are both named.
func TestSupplyStopsOnRoleCoverageGap(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil, step("run", "true")),
	})
	matrix := `routes:
  - name: q38
layouts:
  - name: fresh
    active: true
    roles:
      critic: q38
      reviewer-code: cash
  - name: crisis
    active: false
    roles:
      reviewer-code: q38
`
	path := filepath.Join(producer, "plugins", "dsh-ontoship", "layouts.example.yaml")
	if err := os.WriteFile(path, []byte(matrix), 0o644); err != nil {
		t.Fatal(err)
	}
	consumer := buildConsumer(t)

	code, _, stderr := applyConsumer(t, producer, consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	for _, want := range []string{
		"пробел покрытия ролей",
		"роль reviewer-code ведёт на незаявленный маршрут cash",
		"раскладка crisis не несёт роли: critic",
	} {
		if !strings.Contains(stderr, want) {
			t.Fatalf("stderr = %q, want %q", stderr, want)
		}
	}
}

// TestSupplyDryRunNamesStepsWithoutExecuting closes К5.4's first half: the dry
// run names the delivery and the package steps and writes nothing.
func TestSupplyDryRunNamesStepsWithoutExecuting(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("run", `printf 'ran\n' >> order.txt`)),
	})
	consumer := buildConsumer(t)

	code, stdout, stderr := applyConsumer(t, producer, consumer, "--dry-run")
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	for _, want := range []string{"would run: supply:1", "would agent: supply:2"} {
		if !strings.Contains(stdout, want) {
			t.Fatalf("stdout = %q, want %q", stdout, want)
		}
	}
	if _, ok := readFile(t, producer, "install-args.log"); ok {
		t.Fatal("--dry-run executed the install step")
	}
	if journal, err := readJournal(consumer); err != nil || journal != nil {
		t.Fatalf("--dry-run wrote a journal: %#v, err = %v", journal, err)
	}
}

// TestSupplyRepeatOnTargetStateIsNoOp closes К5.4's second half: the second
// apply on the target state runs no step and commits nothing.
func TestSupplyRepeatOnTargetStateIsNoOp(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil, step("run", "true")),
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
		t.Fatalf("repeat exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, "no-op") {
		t.Fatalf("stdout = %q, want no-op", stdout)
	}
	install, _ := readFile(t, producer, "install-args.log")
	if strings.Count(install, "\n") != 1 {
		t.Fatalf("install log = %q, want one run", install)
	}
	headAfter, err := head(consumer)
	if err != nil {
		t.Fatal(err)
	}
	if headBefore != headAfter {
		t.Fatalf("no-op committed a change: %s -> %s", headBefore, headAfter)
	}
}

// spec: docs/plans/upgrade-engine.md#Г6 — канал поставки не меняется молча:
// copy-потребитель обновляется копией, а не ссылкой (правило deliver).
func TestSupplyKeepsTheStampChannel(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil, step("run", "true")),
	})
	consumer := buildConsumer(t)
	if err := writeStamp(consumer, validStamp("v0.9.0")); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "add", "-A"); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "commit", "-m", "stamp"); err != nil {
		t.Fatal(err)
	}

	code, _, stderr := applyConsumer(t, producer, consumer)
	if code != exitBrief {
		t.Fatalf("exit = %d, want %d (brief), stderr = %s", code, exitBrief, stderr)
	}
	install, ok := readFile(t, producer, "install-args.log")
	if !ok || !strings.Contains(install, "--copy") {
		t.Fatalf("install args = %q, ok = %v, want --copy", install, ok)
	}
}
