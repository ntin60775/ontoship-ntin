package main

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// spec: docs/plans/layouts-panel-creation.md#Г6 — проверка поставки читает
// scripts/install.sh и каталог плагина с package.json, шаблон раскладки не
// читает и покрытие ролей по матрице не проверяет; бриф init называет
// отказ «раскладка не настроена» и создание раскладки в панели.
// spec: docs/plans/upgrade-engine.md#Г6 — apply исполняет scripts/install.sh
// как шаг run и отдаёт init брифом agent; повтор на целевом состоянии —
// no-op, --dry-run называет шаги.

// TestSupplyRunsInstallThenHandsTheInitBrief closes К5.1 and К5.2: the run
// step installs the core, then the agent step returns the init brief and the
// run stops at code 4.
func TestSupplyRunsInstallThenHandsTheInitBrief(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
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
	for _, want := range []string{"spawn_role", "roles_check", "Покрытие ролей",
		"раскладка не настроена", "создать раскладку в панели"} {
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
	// status names the paused delivery: the operator sees the run stopped at
	// the init brief, with the first line of its text.
	code, status, stderr := runEngine(t, producer, "status", "--consumer", consumer)
	if code != exitOK {
		t.Fatalf("status exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(status, "незавершённый прогон: agent на пакете supply, шаг 2: init:") {
		t.Fatalf("status = %q, want the paused delivery", status)
	}
}

// spec: docs/plans/spawn-fresh-layout.md#Г5 — бриф init требует ровно два
// инструмента плагина до roles_check, перезагрузку плагина или процесса DSH
// и продолжение через --resume; старого списка четырёх инструментов нет.
func TestInitBriefRequiresTwoToolsAndReload(t *testing.T) {
	flat := strings.Join(strings.Fields(initBrief), " ")
	const item = "1) Плагин раскладок: из инструментов плагина в сессии есть " +
		"только spawn_role и roles_check, других инструментов плагина нет. " +
		"Нет их или есть другие инструменты плагина — стоп: плагин старой " +
		"версии, не перезагружен или не установлен в профиль <профиль>. " +
		"Поставь бандл плагина в профиль и перезагрузи плагин в профиле " +
		"или перезапусти процесс DSH, затем повтори проверку до roles_check " +
		"и продолжи upgrade apply --consumer <путь> --resume."
	if !strings.Contains(flat, item) {
		t.Fatalf("init brief item 1 = %q, want %q", flat, item)
	}
	for _, want := range []string{
		"из инструментов плагина в сессии есть только spawn_role и roles_check",
		"перезагруз",
		"Покрытие ролей",
		"раскладка не настроена",
		"создать раскладку в панели",
		"upgrade apply --resume --profile <профиль> --roles-check <результат roles_check>",
	} {
		if !strings.Contains(flat, want) {
			t.Fatalf("init brief misses %q: %s", want, flat)
		}
	}
	if strings.Contains(flat, "и roles_check. Нет хотя бы одного") {
		t.Fatal("init brief carries the old four-tool list")
	}
	if strings.Index(flat, item) > strings.Index(flat, "2) Покрытие ролей") {
		t.Fatal("init brief checks the tool set after the role coverage")
	}
}

// spec: docs/plans/upgrade-engine.md#Г9 — К11.2: apply asks before installing
// on a drifted copy; spec: Г6 — the supply keeps its channel across resume.
// target: живой дрейф erp-demo — install до ask падал «copy differs».
//
// TestSupplyAsksToRemoveDriftThenInstalls closes the live drift path: an
// installed old copy is a destructive replacement, so the run asks first;
// after the answer it removes the named entries and installs the canon. The
// journal keeps the drift list and the channel across the resume.
func TestSupplyAsksToRemoveDriftThenInstalls(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", nil, "без переходов"))
	producer := buildProducer(t, ledger, map[string]string{})
	// A real installer refuses an existing drifted copy; the stub mirrors
	// that so the test proves the removal ran before the install.
	refusing := `#!/usr/bin/env bash
set -euo pipefail
printf '%s\n' "$*" >> "$UPGRADE_PRODUCER/install-args.log"
if [ -e "$UPGRADE_CONSUMER/.agents/skills/demo" ]; then
  echo "copy differs: demo" >&2
  exit 1
fi
mkdir -p "$UPGRADE_CONSUMER/.agents/skills"
cp -R "$UPGRADE_PRODUCER/skills/." "$UPGRADE_CONSUMER/.agents/skills/"
`
	installPath := filepath.Join(producer, "scripts", "install.sh")
	if err := os.WriteFile(installPath, []byte(refusing), 0o755); err != nil {
		t.Fatal(err)
	}
	consumer := buildConsumer(t)
	skill := filepath.Join(consumer, ".agents", "skills", "demo", "SKILL.md")
	if err := os.MkdirAll(filepath.Dir(skill), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(skill, []byte("# old demo\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "add", "-A"); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "commit", "-m", "old core"); err != nil {
		t.Fatal(err)
	}

	planCode, planOut, planErr := runEngine(t, producer, "plan", "--consumer", consumer)
	if planCode != exitOK {
		t.Fatalf("plan exit = %d, stderr = %s", planCode, planErr)
	}
	if !strings.Contains(planOut, ".agents/skills/demo") {
		t.Fatalf("plan does not name the drift path: %s", planOut)
	}

	code, stdout, stderr := applyConsumer(t, producer, consumer)
	if code != exitAsk {
		t.Fatalf("exit = %d, want ask; stdout = %q, stderr = %s", code, stdout, stderr)
	}
	if !strings.Contains(stdout, "Дрейф установленного ядра") ||
		!strings.Contains(stdout, "demo") {
		t.Fatalf("ask = %q, want the named drift", stdout)
	}
	if _, ok := readFile(t, producer, "install-args.log"); ok {
		t.Fatal("install ran before the operator answered the drift ask")
	}
	journal, err := readJournal(consumer)
	if err != nil || journal == nil {
		t.Fatalf("journal = %#v, err = %v", journal, err)
	}
	if strings.Join(journal.DriftSkills, ",") != "demo" ||
		journal.SupplyChannel != "copy" {
		t.Fatalf("journal drift/channel = %#v/%q", journal.DriftSkills, journal.SupplyChannel)
	}

	code, stdout, stderr = applyConsumer(t, producer, consumer, "--resume", "--answer", "да")
	if code != exitBrief {
		t.Fatalf("resume exit = %d, want brief; stdout = %q, stderr = %s",
			code, stdout, stderr)
	}
	installed, ok := readFile(t, consumer, ".agents/skills/demo/SKILL.md")
	if !ok || installed != "# demo\n" {
		t.Fatalf("installed = %q, ok = %v", installed, ok)
	}
	install, ok := readFile(t, producer, "install-args.log")
	if !ok || !strings.Contains(install, "--copy") {
		t.Fatalf("install args = %q, ok = %v", install, ok)
	}
	code, _, stderr = applyConsumer(t, producer, consumer, "--resume")
	if code != exitOK {
		t.Fatalf("finish exit = %d, stderr = %s", code, stderr)
	}
	journal, err = readJournal(consumer)
	if err != nil || journal == nil || !journal.Finished {
		t.Fatalf("journal = %#v, err = %v", journal, err)
	}
}

// spec: docs/plans/upgrade-engine.md#Г9 — печать целевой версии не делает
// apply no-op, если установленное ядро разошлось с каноном.
func TestApplyOnTargetWithDriftIsNotNoOp(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", nil, "без переходов"))
	producer := buildProducer(t, ledger, map[string]string{})
	consumer := buildConsumer(t)
	if code, _, stderr := applyWithBriefs(t, producer, consumer); code != exitOK {
		t.Fatalf("first apply exit = %d, stderr = %s", code, stderr)
	}
	skill := filepath.Join(consumer, ".agents", "skills", "demo", "SKILL.md")
	if err := os.WriteFile(skill, []byte("# drifted after target\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "add", "-A"); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "commit", "-m", "drift after target"); err != nil {
		t.Fatal(err)
	}

	code, stdout, stderr := applyConsumer(t, producer, consumer)
	if code != exitAsk {
		t.Fatalf("exit = %d, want ask; stdout = %q, stderr = %s", code, stdout, stderr)
	}
	if !strings.Contains(stdout, "Дрейф установленного ядра") {
		t.Fatalf("stdout = %q, want drift ask", stdout)
	}
}

// spec: docs/plans/upgrade-engine.md#Г9 — driftedInstalled не зовёт ask за
// служебный байткод: install.sh сверяет деревья без __pycache__ и *.pyc.
func TestSupplyIgnoresBytecodeDrift(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", nil, "без переходов"))
	producer := buildProducer(t, ledger, map[string]string{})
	consumer := buildConsumer(t)
	source, err := os.ReadFile(filepath.Join(producer, "skills", "demo", "SKILL.md"))
	if err != nil {
		t.Fatal(err)
	}
	skill := filepath.Join(consumer, ".agents", "skills", "demo", "SKILL.md")
	if err := os.MkdirAll(filepath.Dir(skill), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(skill, source, 0o644); err != nil {
		t.Fatal(err)
	}
	cache := filepath.Join(consumer, ".agents", "skills", "demo", "__pycache__")
	if err := os.MkdirAll(cache, 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(cache, "x.pyc"), []byte("bytecode"), 0o644); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "add", "-A"); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "commit", "-m", "same core with bytecode"); err != nil {
		t.Fatal(err)
	}

	code, stdout, stderr := applyConsumer(t, producer, consumer)
	if code != exitBrief {
		t.Fatalf("exit = %d, want brief; stdout = %q, stderr = %s", code, stdout, stderr)
	}
	if strings.Contains(stdout, "Дрейф установленного ядра") {
		t.Fatalf("bytecode asked as drift: %s", stdout)
	}
}

// TestSupplyStopsWithoutTheLayoutPlugin closes the plugin half of К5.3: a
// producer that ships no layout plugin stops the delivery with a named reason
// before the first step, not silently.
func TestSupplyStopsWithoutTheLayoutPlugin(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	if err := os.RemoveAll(filepath.Join(producer, "plugins")); err != nil {
		t.Fatal(err)
	}
	consumer := buildConsumer(t)

	code, stdout, stderr := applyConsumer(t, producer, consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d, stdout = %q", code, exitStop, stdout)
	}
	if !strings.Contains(stderr, "плагин dsh-ontoship не поставляется") ||
		!strings.Contains(stderr, "plugins/dsh-ontoship/package.json") {
		t.Fatalf("stderr = %q, want the named plugin refusal", stderr)
	}
	if _, ok := readFile(t, producer, "install-args.log"); ok {
		t.Fatal("the delivery ran a step without the plugin")
	}
	if journal, err := readJournal(consumer); err != nil || journal != nil {
		t.Fatalf("journal = %#v, err = %v", journal, err)
	}
}

// spec: docs/plans/layouts-panel-creation.md#Г6 — продюсер с плагином и без
// шаблона раскладки проходит проверку поставки: движок проверяет
// scripts/install.sh и plugins/dsh-ontoship/package.json.
func TestSupplyPassesWithPluginAndWithoutTheTemplate(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	consumer := buildConsumer(t)

	code, _, stderr := applyConsumer(t, producer, consumer)
	if code != exitBrief {
		t.Fatalf("exit = %d, want %d (brief), stderr = %s", code, exitBrief, stderr)
	}
	if _, ok := readFile(t, producer, "install-args.log"); !ok {
		t.Fatal("поставка не дошла до шага install")
	}
}

// spec: docs/plans/layouts-panel-creation.md#Г6 — движок не читает
// посторонний файл рядом с пакетом плагина: даже каталог на его месте не
// мешает проверке поставки.
func TestSupplyIgnoresExtraPluginDirectory(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	decoy := filepath.Join(producer, "plugins", "dsh-ontoship", "decoy")
	if err := os.MkdirAll(decoy, 0o755); err != nil {
		t.Fatal(err)
	}
	consumer := buildConsumer(t)

	code, _, stderr := applyConsumer(t, producer, consumer)
	if code != exitBrief {
		t.Fatalf("exit = %d, want %d (brief), stderr = %s", code, exitBrief, stderr)
	}
}

// TestSupplyDryRunNamesStepsWithoutExecuting closes К5.4's first half: the dry
// run names the delivery and the package steps and writes nothing.
func TestSupplyDryRunNamesStepsWithoutExecuting(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil,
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
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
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

// К5.1: без scripts/install.sh в чекауте продюсера шаг поставки невозможен —
// стоп с названной причиной до первого шага.
func TestSupplyStopsWithoutTheInstallScript(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	if err := os.RemoveAll(filepath.Join(producer, "scripts")); err != nil {
		t.Fatal(err)
	}
	consumer := buildConsumer(t)

	code, _, stderr := applyConsumer(t, producer, consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "нет scripts/install.sh") {
		t.Fatalf("stderr = %q, want the named missing installer", stderr)
	}
	if journal, err := readJournal(consumer); err != nil || journal != nil {
		t.Fatalf("journal = %#v, err = %v", journal, err)
	}
}

// spec: skills/deliver/SKILL.md, шаг 4 — канал поставки не меняется молча:
// copy-потребитель обновляется копией, а не ссылкой; движок берёт канал из
// печати, потому что шаг run и есть поставка.
func TestSupplyKeepsTheStampChannel(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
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

// spec: skills/deliver/SKILL.md, шаг 4 — канал берётся из факта дерева, а не
// из отсутствия печати: copy-поставка без печати не переезжает молча в link.
func TestSupplyReadsTheChannelFromTheTree(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	consumer := buildConsumer(t)
	// A copy install without a stamp: the core is a real directory.
	copied := filepath.Join(consumer, ".agents", "skills", "demo")
	if err := os.MkdirAll(copied, 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(copied, "SKILL.md"), []byte("# demo\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "add", "-A"); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "commit", "-m", "copy install"); err != nil {
		t.Fatal(err)
	}

	code, _, stderr := applyConsumer(t, producer, consumer)
	if code != exitBrief {
		t.Fatalf("exit = %d, want %d (brief), stderr = %s", code, exitBrief, stderr)
	}
	install, ok := readFile(t, producer, "install-args.log")
	if !ok || !strings.Contains(install, "--copy") {
		t.Fatalf("install args = %q, ok = %v, want --copy for a copy tree", install, ok)
	}
}

// spec: skills/deliver/SKILL.md, шаг 4 — печать и дерево называют один канал;
// расхождение — стоп с названной причиной, а не молчаливая смена канала.
func TestSupplyStopsOnChannelMismatch(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	consumer := buildConsumer(t)
	// The stamp says copy, the tree is a link install.
	link := filepath.Join(consumer, ".agents", "skills", "demo")
	if err := os.MkdirAll(filepath.Dir(link), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.Symlink(filepath.Join(producer, "skills", "demo"), link); err != nil {
		t.Fatal(err)
	}
	if err := writeStamp(consumer, validStamp("v0.9.0")); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "add", "-A"); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "commit", "-m", "link install"); err != nil {
		t.Fatal(err)
	}

	code, _, stderr := applyConsumer(t, producer, consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "канал печати copy расходится с деревом (link)") {
		t.Fatalf("stderr = %q, want the named channel mismatch", stderr)
	}
}

// spec: docs/plans/upgrade-engine.md#Г6 — id supply занят шагами поставки:
// пакет перехода с этим именем и запись реестра с ним — отказ.
func TestSupplyIDIsReserved(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	dir := filepath.Join(producer, "upgrade", "packages", supplyPackage)
	if err := os.MkdirAll(dir, 0o755); err != nil {
		t.Fatal(err)
	}
	body := manifest(supplyPackage, "stop", nil, step("run", "true"))
	if err := os.WriteFile(filepath.Join(dir, "manifest.yaml"), []byte(body), 0o644); err != nil {
		t.Fatal(err)
	}
	code, _, stderr := runEngine(t, producer, "verify", "--package", supplyPackage)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "reserved for the delivery steps") {
		t.Fatalf("stderr = %q, want the reserved id", stderr)
	}

	bad := ledgerOf("v1.0.0", record("v1.0.0", []string{supplyPackage}, ""))
	producer = buildProducer(t, bad, nil)
	code, _, stderr = runEngine(t, producer, "plan", "--consumer", buildConsumer(t))
	if code != exitStop {
		t.Fatalf("plan exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "зарезервирован за поставкой ядра") {
		t.Fatalf("stderr = %q, want the reserved id in the ledger", stderr)
	}
}
