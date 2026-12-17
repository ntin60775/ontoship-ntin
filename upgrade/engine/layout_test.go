package main

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// layoutsProducer builds a probe producer carrying the roles-layout package,
// the layout plugin package and the machine source of the core roles the
// package checks against. The producer ships no layout document: the package
// reads only the live host file (layouts-panel-creation Г5).
func layoutsProducer(t *testing.T, packages ...string) string {
	t.Helper()
	producer := probeProducer(t, packages...)
	roles, err := os.ReadFile(filepath.Join(repoRoot(t), "skills", "init", "roles.py"))
	if err != nil {
		t.Fatal(err)
	}
	path := filepath.Join(producer, "skills", "init", "roles.py")
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(path, roles, 0o644); err != nil {
		t.Fatal(err)
	}
	return producer
}

// seedHostLayout puts the current live-shape layout into an isolated DSH home:
// fresh, fresh-night, night routes and all ten core roles.
func seedHostLayout(t *testing.T, dshHome string) string {
	t.Helper()
	return writeHostLayout(t, dshHome, "layouts.live.yaml")
}

// seedOldHostLayout puts the old eight-role snapshot into an isolated DSH
// home; under the new package it is a named stop case, not a green fixture.
func seedOldHostLayout(t *testing.T, dshHome string) string {
	t.Helper()
	return writeHostLayout(t, dshHome, "layouts.old.yaml")
}

func writeHostLayout(t *testing.T, dshHome, fixture string) string {
	t.Helper()
	body, err := os.ReadFile(filepath.Join(repoRoot(t),
		"upgrade", "probe", fixture))
	if err != nil {
		t.Fatal(err)
	}
	path := filepath.Join(dshHome, "ontoship", "layouts.yaml")
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(path, body, 0o644); err != nil {
		t.Fatal(err)
	}
	return path
}

func overwriteHostLayout(t *testing.T, path, body string) {
	t.Helper()
	if err := os.WriteFile(path, []byte(body), 0o644); err != nil {
		t.Fatal(err)
	}
}

// spec: docs/plans/layouts-panel-creation.md#Г5 — живой файл хоста не
// переписывается и до и после прогона байтово равен, лишние раскладки и
// маршруты сохраняются; реестр ролей снят.
func TestRolesLayoutKeepsLiveFileAndRemovesRegistry(t *testing.T) {
	producer := layoutsProducer(t, "roles-layout")
	consumer := buildProbe(t)
	dshHome := t.TempDir()
	t.Setenv("DSH_HOME", dshHome)
	hostLayout := seedHostLayout(t, dshHome)
	before, err := os.ReadFile(hostLayout)
	if err != nil {
		t.Fatal(err)
	}

	code, stdout, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s, stdout = %s", code, stderr, stdout)
	}
	after, err := os.ReadFile(hostLayout)
	if err != nil {
		t.Fatal(err)
	}
	if !bytes.Equal(before, after) {
		t.Fatal("живой файл раскладки изменился")
	}
	if _, ok := readFile(t, consumer, ".agents/config.toml"); ok {
		t.Fatal("реестр ролей остался в проекте")
	}
	if dirty := rawDirty(t, consumer); len(dirty) != 1 || dirty[0] != ".agents/upgrade/lock" {
		t.Fatalf("незакоммиченные пути после прогона: %#v", dirty)
	}

	journal, err := readJournal(consumer)
	if err != nil || journal == nil {
		t.Fatalf("journal = %#v, err = %v", journal, err)
	}
	var verdict string
	for _, pkg := range journal.Packages {
		if pkg.ID == "roles-layout" {
			verdict = pkg.Verdict
		}
	}
	if verdict != "applicable" {
		t.Fatalf("verdict = %q, want applicable", verdict)
	}

	code, planOut, stderr := runEngine(t, producer, "plan", "--consumer", consumer)
	if code != exitOK {
		t.Fatalf("plan exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(planOut, "skip: roles-layout") {
		t.Fatalf("plan = %q, want skip: roles-layout", planOut)
	}
}

// spec: docs/plans/layouts-panel-creation.md#Г5 — без реестра ролей пакет
// не применяется и живой файл не трогается.
func TestRolesLayoutSkipsWithoutRegistry(t *testing.T) {
	producer := layoutsProducer(t, "roles-layout")
	consumer := buildProbe(t)
	dshHome := t.TempDir()
	t.Setenv("DSH_HOME", dshHome)
	hostLayout := seedHostLayout(t, dshHome)
	before, err := os.ReadFile(hostLayout)
	if err != nil {
		t.Fatal(err)
	}
	if err := os.Remove(filepath.Join(consumer, ".agents", "config.toml")); err != nil {
		t.Fatal(err)
	}
	for _, args := range [][]string{{"add", "-A"}, {"commit", "-m", "без реестра ролей"}} {
		if _, err := git(consumer, args...); err != nil {
			t.Fatal(err)
		}
	}

	code, planOut, stderr := runEngine(t, producer, "plan", "--consumer", consumer)
	if code != exitOK {
		t.Fatalf("plan exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(planOut, "skip: roles-layout") {
		t.Fatalf("plan = %q, want skip: roles-layout", planOut)
	}
	code, stdout, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s, stdout = %s", code, stderr, stdout)
	}
	after, err := os.ReadFile(hostLayout)
	if err != nil || !bytes.Equal(before, after) {
		t.Fatalf("живой файл изменился на skip: %v", err)
	}
}

// spec: docs/plans/layouts-panel-creation.md#Г5 — разный набор ролей в
// раскладках — стоп с названной причиной, реестр не снимается.
func TestRolesLayoutStopsOnMixedRoleSet(t *testing.T) {
	producer := layoutsProducer(t, "roles-layout")
	consumer := buildProbe(t)
	dshHome := t.TempDir()
	t.Setenv("DSH_HOME", dshHome)
	hostLayout := seedHostLayout(t, dshHome)
	body, err := os.ReadFile(hostLayout)
	if err != nil {
		t.Fatal(err)
	}
	const marker = "      scout: cash-off\n"
	if !strings.Contains(string(body), marker) {
		t.Fatal("фикстура не несёт scout в fresh")
	}
	mixed := strings.Replace(string(body), marker, marker+"      reviewer-extra: cash-off\n", 1)
	overwriteHostLayout(t, hostLayout, mixed)

	code, _, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "набор ролей раскладок разный") {
		t.Fatalf("stderr = %q, want the named role-set refusal", stderr)
	}
	if _, ok := readFile(t, consumer, ".agents/config.toml"); !ok {
		t.Fatal("реестр ролей снят, хотя переход остановлен")
	}
}

// spec: docs/plans/layouts-panel-creation.md#Г5 — роль на необъявленном
// маршруте — стоп с названной причиной, реестр не снимается.
func TestRolesLayoutStopsOnUndeclaredRoute(t *testing.T) {
	producer := layoutsProducer(t, "roles-layout")
	consumer := buildProbe(t)
	dshHome := t.TempDir()
	t.Setenv("DSH_HOME", dshHome)
	hostLayout := seedHostLayout(t, dshHome)
	body, err := os.ReadFile(hostLayout)
	if err != nil {
		t.Fatal(err)
	}
	const marker = "      reviewer-spec: cash-latest-high\n"
	if !strings.Contains(string(body), marker) {
		t.Fatal("фикстура не несёт reviewer-spec на cash-latest-high")
	}
	broken := strings.Replace(string(body), marker,
		"      reviewer-spec: cash-enterprise\n", 1)
	overwriteHostLayout(t, hostLayout, broken)

	code, _, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "незаявленный маршрут") {
		t.Fatalf("stderr = %q, want the named route refusal", stderr)
	}
	if _, ok := readFile(t, consumer, ".agents/config.toml"); !ok {
		t.Fatal("реестр ролей снят, хотя переход остановлен")
	}
}

// spec: docs/plans/layouts-panel-creation.md#Г5 — старый снимок без трёх
// ролей ядра — стоп по покрытию, а не тихий пропуск.
func TestRolesLayoutStopsOnMissingCoreRole(t *testing.T) {
	producer := layoutsProducer(t, "roles-layout")
	consumer := buildProbe(t)
	dshHome := t.TempDir()
	t.Setenv("DSH_HOME", dshHome)
	seedOldHostLayout(t, dshHome)

	code, _, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "роль ядра") {
		t.Fatalf("stderr = %q, want the named core-role refusal", stderr)
	}
	if _, ok := readFile(t, consumer, ".agents/config.toml"); !ok {
		t.Fatal("реестр ролей снят, хотя переход остановлен")
	}
}

// spec: docs/plans/layouts-panel-creation.md#Г5 — живого файла нет при
// наличии реестра ролей: check и drop останавливаются с причиной «раскладка
// не настроена» и путём к файлу, файл не создаётся, реестр на месте.
func TestRolesLayoutStopsWithoutLiveFileAndKeepsRegistry(t *testing.T) {
	producer := layoutsProducer(t, "roles-layout")
	consumer := buildProbe(t)
	dshHome := t.TempDir()
	t.Setenv("DSH_HOME", dshHome)
	live := filepath.Join(dshHome, "ontoship", "layouts.yaml")

	code, stdout, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d, stdout = %s, stderr = %s",
			code, exitStop, stdout, stderr)
	}
	if !strings.Contains(stderr, "раскладка не настроена") ||
		!strings.Contains(stderr, live) {
		t.Fatalf("stderr = %q, want the named refusal with the live path", stderr)
	}
	if _, err := os.Stat(live); !os.IsNotExist(err) {
		t.Fatalf("живой файл создан без раскладки: %v", err)
	}
	if _, ok := readFile(t, consumer, ".agents/config.toml"); !ok {
		t.Fatal("реестр ролей снят, хотя пакет остановлен")
	}
}

// spec: docs/plans/layouts-panel-creation.md#Г5 — манифест объявляет
// применимость по реестру ролей, skip и три шага check, copy, drop с типом
// run в прежнем порядке, ожидания и evidence; verify --package зелёный.
func TestRolesLayoutPackageVerifies(t *testing.T) {
	code, stdout, stderr := runEngine(t, repoRoot(t), "verify", "--package", "roles-layout")
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, "verify: ok") {
		t.Fatalf("stdout = %q", stdout)
	}
	manifest, err := ValidatePackage(repoRoot(t), "roles-layout")
	if err != nil {
		t.Fatal(err)
	}
	if manifest.OnInapplicable != "skip" || len(manifest.AppliesWhen) != 1 {
		t.Fatalf("manifest = %#v, want the skip policy and one predicate", manifest)
	}
	if predicate := manifest.AppliesWhen[0]; !strings.Contains(predicate, "test -f .agents/config.toml") ||
		strings.Contains(predicate, "equal") {
		t.Fatalf("предикат = %q, want реестр ролей без equal", predicate)
	}
	if len(manifest.Steps) != 3 {
		t.Fatalf("steps = %#v, want ровно три", manifest.Steps)
	}
	for index, want := range []string{" check ", " copy ", " drop "} {
		step := manifest.Steps[index]
		if step.Type != "run" || step.Expect == "" || step.Evidence == "" {
			t.Fatalf("step %d = %#v, want run с ожиданием и evidence", index+1, step)
		}
		if !strings.Contains(step.Payload, want) {
			t.Fatalf("шаг %d = %q, want %q", index+1, step.Payload, want)
		}
		if strings.Contains(step.Expect, "засев") || strings.Contains(step.Expect, "шаблон") {
			t.Fatalf("ожидание шага %d говорит о засеве: %q", index+1, step.Expect)
		}
	}
}

// spec: docs/plans/layouts-panel-creation.md#Г5 — открытый журнал с тремя
// шагами пакета и незакрытым третьим шагом исполняет drop: без живого файла
// встаёт с причиной «раскладка не настроена», реестр остаётся; после
// создания файла --resume продолжает и снимает реестр.
func TestRolesLayoutResumesOpenJournalIntoDrop(t *testing.T) {
	producer := layoutsProducer(t, "roles-layout")
	consumer := buildProbe(t)
	dshHome := t.TempDir()
	t.Setenv("DSH_HOME", dshHome)
	base, err := head(consumer)
	if err != nil {
		t.Fatal(err)
	}
	journal := &Journal{
		Schema: journalSchema,
		Base0:  base,
		Head:   base,
		Target: "v1.0.0",
		Packages: []JournalPackage{
			{ID: "roles-layout", Verdict: "applicable"},
		},
		Steps: []JournalStep{
			{Package: supplyPackage, Index: 1, Type: "run", Status: "done"},
			{Package: supplyPackage, Index: 2, Type: "agent", Status: "done"},
			{Package: "roles-layout", Index: 1, Type: "run", Status: "done"},
			{Package: "roles-layout", Index: 2, Type: "run", Status: "done"},
			{Package: "roles-layout", Index: 3, Type: "run", Status: "pending"},
		},
	}
	if err := writeJournal(consumer, journal); err != nil {
		t.Fatal(err)
	}
	live := filepath.Join(dshHome, "ontoship", "layouts.yaml")

	code, _, stderr := applyConsumer(t, producer, consumer, "--resume")
	if code != exitStop {
		t.Fatalf("exit = %d, want %d, stderr = %s", code, exitStop, stderr)
	}
	if !strings.Contains(stderr, "раскладка не настроена") ||
		!strings.Contains(stderr, live) {
		t.Fatalf("stderr = %q, want the named refusal with the live path", stderr)
	}
	if _, err := os.Stat(live); !os.IsNotExist(err) {
		t.Fatalf("живой файл создан до раскладки: %v", err)
	}
	if _, ok := readFile(t, consumer, ".agents/config.toml"); !ok {
		t.Fatal("реестр ролей снят, хотя drop остановлен")
	}

	seedHostLayout(t, dshHome)
	code, stdout, stderr := applyConsumer(t, producer, consumer, "--resume")
	if code != exitOK {
		t.Fatalf("resume exit = %d, stderr = %s, stdout = %s", code, stderr, stdout)
	}
	if _, ok := readFile(t, consumer, ".agents/config.toml"); ok {
		t.Fatal("реестр ролей не снят после возобновления")
	}
	if !strings.Contains(stdout, "roles_check") {
		t.Fatalf("stdout = %q, want roles_check after drop", stdout)
	}
}
