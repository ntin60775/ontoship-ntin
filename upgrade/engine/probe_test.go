package main

import (
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

// repoRoot is the producer checkout this test package belongs to.
func repoRoot(t *testing.T) string {
	t.Helper()
	root, err := filepath.Abs(filepath.Join("..", ".."))
	if err != nil {
		t.Fatal(err)
	}
	return root
}

// buildProbe materializes the repository fixture upgrade/probe into a fresh
// consumer repository through its own build script.
func buildProbe(t *testing.T) string {
	t.Helper()
	consumer := filepath.Join(t.TempDir(), "probe-consumer")
	cmd := exec.Command("bash", filepath.Join(repoRoot(t), "upgrade", "probe", "build.sh"), consumer)
	if out, err := cmd.CombinedOutput(); err != nil {
		t.Fatalf("probe build: %v: %s", err, out)
	}
	return consumer
}

// probeProducer writes a producer whose ledger names the real transition
// packages: their directories link into this checkout, so the run executes the
// real manifests and scripts, not copies.
func probeProducer(t *testing.T, packages ...string) string {
	t.Helper()
	ledger := ledgerOf("v1.0.0", record("v1.0.0", packages, ""))
	producer := buildProducer(t, ledger, nil)
	// The carry brief is ported from deliver step 8 and names it as evidence.
	deliver := filepath.Join(producer, "skills", "deliver", "SKILL.md")
	if err := os.MkdirAll(filepath.Dir(deliver), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(deliver, []byte("# deliver\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	for _, id := range packages {
		link := filepath.Join(producer, "upgrade", "packages", id)
		if err := os.MkdirAll(filepath.Dir(link), 0o755); err != nil {
			t.Fatal(err)
		}
		if err := os.Symlink(filepath.Join(repoRoot(t), "upgrade", "packages", id), link); err != nil {
			t.Fatal(err)
		}
	}
	return producer
}

// archiveDirOn is the package's archive directory under DSH_HOME for a date;
// a taken name gets a numeric suffix, so nothing is overwritten.
func archiveDirOn(dshHome, consumer, date, suffix string) string {
	return filepath.Join(dshHome, "state", "ontoship", "legacy-archive", "continue",
		filepath.Base(consumer)+"-"+date+suffix)
}

// archiveGlob lists the archived copies under DSH_HOME: the run names its
// directory by date, and a test must not depend on the clock.
func archiveGlob(t *testing.T, dshHome string) []string {
	t.Helper()
	matches, err := filepath.Glob(filepath.Join(dshHome, "state", "ontoship",
		"legacy-archive", "continue", "*", "docs", "ops", "continue.md"))
	if err != nil {
		t.Fatal(err)
	}
	return matches
}

// spec: docs/plans/upgrade-engine.md#Г7 — пакет continue-state: архив файла
// состояния под DSH_HOME, снятие файла и мёртвых ссылок на снимке upgrade/probe.
func TestContinueStateRemovesTheStateFileOnTheProbe(t *testing.T) {
	producer := probeProducer(t, "continue-state")
	consumer := buildProbe(t)
	dshHome := t.TempDir()
	t.Setenv("DSH_HOME", dshHome)

	code, stdout, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s, stdout = %s", code, stderr, stdout)
	}
	if _, ok := readFile(t, consumer, "docs/ops/continue.md"); ok {
		t.Fatal("the state file stayed in the project")
	}
	archives := archiveGlob(t, dshHome)
	if len(archives) != 1 {
		t.Fatalf("archives = %#v, want one", archives)
	}
	archived, err := os.ReadFile(archives[0])
	if err != nil {
		t.Fatalf("archive: %v", err)
	}
	want, err := os.ReadFile(filepath.Join(repoRoot(t),
		"upgrade", "probe", "tree", "docs", "ops", "continue.md"))
	if err != nil {
		t.Fatal(err)
	}
	if string(archived) != string(want) {
		t.Fatalf("archive differs from the snapshot:\n%s", archived)
	}

	// Dead links are gone from body, block list and inline array; the bare
	// mention inside a phrase stays.
	legacy, _ := readFile(t, consumer, "docs/plans/legacy-unit.md")
	if strings.Contains(legacy, "../ops/continue.md") {
		t.Fatalf("legacy-unit still links the state file:\n%s", legacy)
	}
	if !strings.Contains(legacy, "`docs/ops/continue.md`") {
		t.Fatalf("legacy-unit lost the phrase mentioning the map:\n%s", legacy)
	}
	open, _ := readFile(t, consumer, "docs/plans/open-unit.md")
	if strings.Contains(open, "continue.md") {
		t.Fatalf("open-unit still names the state file:\n%s", open)
	}
	ops, _ := readFile(t, consumer, "docs/ops/README.md")
	if strings.Contains(ops, "continue.md") {
		t.Fatalf("the ops index still points at the removed file:\n%s", ops)
	}
	ticket, _ := readFile(t, consumer, "tickets/legacy-unit/01-legacy-step.md")
	if !strings.Contains(ticket, "Старт сессии — карта;") {
		t.Fatalf("the ticket link did not become a phrase:\n%s", ticket)
	}

	// The run committed its own edits and a repeat on the target state is a
	// no-op.
	if dirty := rawDirty(t, consumer); len(dirty) != 1 || dirty[0] != ".agents/upgrade/lock" {
		t.Fatalf("uncommitted paths after the run: %#v", dirty)
	}
	headBefore, err := head(consumer)
	if err != nil {
		t.Fatal(err)
	}
	code, stdout, stderr = applyConsumer(t, producer, consumer)
	if code != exitOK || !strings.Contains(stdout, "no-op") {
		t.Fatalf("repeat = %d, %q, stderr = %q", code, stdout, stderr)
	}
	headAfter, err := head(consumer)
	if err != nil {
		t.Fatal(err)
	}
	if headBefore != headAfter {
		t.Fatalf("no-op committed a change: %s -> %s", headBefore, headAfter)
	}

	// Г7: after the transition status names the target version and verify is
	// green.
	code, statusOut, stderr := runEngine(t, producer, "status", "--consumer", consumer)
	if code != exitOK {
		t.Fatalf("status exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(statusOut, "версия: v1.0.0") ||
		strings.Contains(statusOut, "незавершённый прогон") {
		t.Fatalf("status = %q", statusOut)
	}
	code, verifyOut, stderr := runEngine(t, producer, "verify", "--consumer", consumer)
	if code != exitOK {
		t.Fatalf("verify exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(verifyOut, "verify: ok") {
		t.Fatalf("verify = %q", verifyOut)
	}
}

// spec: docs/plans/upgrade-engine.md#Г7 — без файла состояния пакет виден
// как skip в плане и журнале, архив не пишется.
func TestContinueStateSkipsWithoutTheStateFile(t *testing.T) {
	producer := probeProducer(t, "continue-state")
	consumer := buildProbe(t)
	path := filepath.Join(consumer, "docs", "ops", "continue.md")
	if err := os.Remove(path); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "add", "-A"); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "commit", "-m", "probe without the state file"); err != nil {
		t.Fatal(err)
	}
	dshHome := t.TempDir()
	t.Setenv("DSH_HOME", dshHome)

	code, planOut, stderr := runEngine(t, producer, "plan", "--consumer", consumer)
	if code != exitOK {
		t.Fatalf("plan exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(planOut, "skip: continue-state") {
		t.Fatalf("plan = %q, want the skip line", planOut)
	}

	code, _, stderr = applyWithBriefs(t, producer, consumer)
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	if _, ok := readFile(t, consumer, "docs/ops/continue.md"); ok {
		t.Fatal("the state file reappeared")
	}
	journal, err := readJournal(consumer)
	if err != nil || journal == nil {
		t.Fatalf("journal = %#v, err = %v", journal, err)
	}
	var verdict string
	for _, pkg := range journal.Packages {
		if pkg.ID == "continue-state" {
			verdict = pkg.Verdict
		}
	}
	if verdict != "skip" {
		t.Fatalf("journal verdict = %q, want skip", verdict)
	}
	if _, err := os.Stat(filepath.Join(dshHome, "state")); !os.IsNotExist(err) {
		t.Fatalf("the skipped package wrote an archive: %v", err)
	}
}

// spec: docs/plans/upgrade-engine.md#Г7 — манифест объявляет применимость,
// skip и шаги с ожиданиями и evidence; verify --package зелёный.
func TestContinueStateVerifyPackageIsGreen(t *testing.T) {
	code, stdout, stderr := runEngine(t, repoRoot(t), "verify", "--package", "continue-state")
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, "verify: ok") {
		t.Fatalf("stdout = %q", stdout)
	}
	manifest, err := ValidatePackage(repoRoot(t), "continue-state")
	if err != nil {
		t.Fatal(err)
	}
	if manifest.OnInapplicable != "skip" || len(manifest.AppliesWhen) == 0 {
		t.Fatalf("manifest = %#v, want the skip policy and predicates", manifest)
	}
	if len(manifest.Steps) < 3 || manifest.Steps[0].Type != "agent" {
		t.Fatalf("steps = %#v, want the carry brief first", manifest.Steps)
	}
	var payloads []string
	for _, step := range manifest.Steps[1:] {
		if step.Type != "run" {
			t.Fatalf("step %#v, want the run actions", step)
		}
		payloads = append(payloads, step.Payload)
	}
	for _, want := range []string{" archive ", " links "} {
		if !strings.Contains(strings.Join(payloads, "\n"), want) {
			t.Fatalf("steps = %#v, want %q", payloads, want)
		}
	}
	for index, step := range manifest.Steps {
		if step.Expect == "" || step.Evidence == "" {
			t.Fatalf("step %d has no expect or evidence: %#v", index+1, step)
		}
	}
}

// spec: docs/plans/upgrade-engine.md#Г7 — снимок upgrade/probe собирается
// воспроизводимо и несёт три маркера переходов.
func TestProbeBuildIsReproducible(t *testing.T) {
	first := buildProbe(t)
	second := buildProbe(t)
	index := func(dir string) string {
		out, err := git(dir, "ls-files", "-s")
		if err != nil {
			t.Fatal(err)
		}
		return out
	}
	if index(first) != index(second) {
		t.Fatalf("probe builds differ: %s vs %s", first, second)
	}
	for _, dir := range []string{first, second} {
		if dirty := rawDirty(t, dir); len(dirty) != 0 {
			t.Fatalf("probe build is not committed: %#v", dirty)
		}
	}
	// The three markers are in the build.
	for _, marker := range []string{
		"docs/ops/continue.md", ".agents/config.toml", "docs/plans/legacy-unit.md",
	} {
		if _, ok := readFile(t, first, marker); !ok {
			t.Fatalf("probe marker missing: %s", marker)
		}
	}
}

// spec: docs/plans/upgrade-engine.md#Г7 — сканирование ссылок не идёт в
// установленное ядро: markdown под .agents не правится, шаг называет границу.
func TestContinueStateLeavesTheInstalledCoreAlone(t *testing.T) {
	producer := probeProducer(t, "continue-state")
	consumer := buildProbe(t)
	dshHome := t.TempDir()
	t.Setenv("DSH_HOME", dshHome)
	notes := filepath.Join(consumer, ".agents", "notes.md")
	if err := os.MkdirAll(filepath.Dir(notes), 0o755); err != nil {
		t.Fatal(err)
	}
	body := "См. [карту](docs/ops/continue.md).\n"
	if err := os.WriteFile(notes, []byte(body), 0o644); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "add", "-A"); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "commit", "-m", "notes under .agents"); err != nil {
		t.Fatal(err)
	}

	code, stdout, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	if got, _ := readFile(t, consumer, ".agents/notes.md"); got != body {
		t.Fatalf("the installed core was edited: %q", got)
	}
	if !strings.Contains(stdout, "вне .agents") {
		t.Fatalf("stdout = %q, want the named scan boundary", stdout)
	}
}

// spec: docs/plans/upgrade-engine.md#Г7 — архив файла состояния не
// затирается: занятое имя каталога получает суффикс.
func TestContinueStateArchiveDoesNotOverwrite(t *testing.T) {
	producer := probeProducer(t, "continue-state")
	consumer := buildProbe(t)
	dshHome := t.TempDir()
	t.Setenv("DSH_HOME", dshHome)
	// Both the run's day and the next one are taken, so the check does not
	// depend on a clock that may pass midnight between the test and the step.
	for _, date := range []string{
		time.Now().Format("2006-01-02"),
		time.Now().Add(24 * time.Hour).Format("2006-01-02"),
	} {
		taken := filepath.Join(archiveDirOn(dshHome, consumer, date, ""), "docs", "ops", "continue.md")
		if err := os.MkdirAll(filepath.Dir(taken), 0o755); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(taken, []byte("old map\n"), 0o644); err != nil {
			t.Fatal(err)
		}
	}

	if code, _, stderr := applyWithBriefs(t, producer, consumer); code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	archives := archiveGlob(t, dshHome)
	if len(archives) != 3 {
		t.Fatalf("archives = %#v, want two taken and one fresh", archives)
	}
	var fresh []string
	for _, path := range archives {
		body, err := os.ReadFile(path)
		if err != nil {
			t.Fatal(err)
		}
		if string(body) != "old map\n" {
			fresh = append(fresh, path)
		}
	}
	if len(fresh) != 1 {
		t.Fatalf("fresh archives = %#v, want one", fresh)
	}
	dir := filepath.Dir(filepath.Dir(filepath.Dir(fresh[0])))
	if !strings.HasSuffix(dir, "-2") {
		t.Fatalf("fresh archive dir = %q, want the -2 suffix", dir)
	}
	want, err := os.ReadFile(filepath.Join(repoRoot(t),
		"upgrade", "probe", "tree", "docs", "ops", "continue.md"))
	if err != nil {
		t.Fatal(err)
	}
	body, err := os.ReadFile(fresh[0])
	if err != nil || string(body) != string(want) {
		t.Fatalf("fresh archive does not hold the map: %v", err)
	}
}

// spec: docs/plans/upgrade-engine.md#Г7 — сбой архива останавливает шаг и
// оставляет файл состояния в проекте.
func TestContinueStateArchiveFailureKeepsTheFile(t *testing.T) {
	producer := probeProducer(t, "continue-state")
	consumer := buildProbe(t)
	blocked := filepath.Join(t.TempDir(), "blocked")
	if err := os.WriteFile(blocked, []byte("x"), 0o644); err != nil {
		t.Fatal(err)
	}
	t.Setenv("DSH_HOME", blocked)

	code, _, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "каталог архива не создан") {
		t.Fatalf("stderr = %q, want the named archive refusal", stderr)
	}
	if _, ok := readFile(t, consumer, "docs/ops/continue.md"); !ok {
		t.Fatal("the state file was removed without an archive")
	}
}
