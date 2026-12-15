package main

import (
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

// spec: docs/plans/upgrade-engine.md#Г7 — пакет continue-state снимает файл
// состояния и мёртвые ссылки на снимке upgrade/probe; без файла пакет
// виден как skip; архив уходит под DSH_HOME, а не в настоящий дом хоста.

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

// archivePath is where the package puts the state file under DSH_HOME.
func archivePath(dshHome, consumer string) string {
	return filepath.Join(dshHome, "state", "ontoship", "legacy-archive", "continue",
		filepath.Base(consumer)+"-"+time.Now().Format("2006-01-02"), "docs", "ops", "continue.md")
}

// TestContinueStateRemovesTheStateFileOnTheProbe closes К6.2: the package
// archives the state file, removes it, and strips the dead links from the
// project markdown.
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
	archived, err := os.ReadFile(archivePath(dshHome, consumer))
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
}

// TestContinueStateSkipsWithoutTheStateFile closes the skip half of К6.2: a
// consumer without the file gets the package as a skip line, not a run.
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

	code, _, stderr := applyWithBriefs(t, producer, consumer)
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

	code, planOut, stderr := runEngine(t, producer, "plan", "--consumer", consumer)
	if code != exitOK {
		t.Fatalf("plan exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(planOut, "skip: continue-state") {
		t.Fatalf("plan = %q, want the skip line", planOut)
	}
}

// TestContinueStateVerifyPackageIsGreen closes К6.1: the manifest declares its
// applicability, the skip policy, steps with expectations and evidence, and
// verify --package accepts it.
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
	if len(manifest.Steps) != 2 {
		t.Fatalf("steps = %#v, want archive and links", manifest.Steps)
	}
	for index, step := range manifest.Steps {
		if step.Expect == "" || step.Evidence == "" {
			t.Fatalf("step %d has no expect or evidence: %#v", index+1, step)
		}
	}
}

// TestProbeBuildIsReproducible closes К6.3: the fixture builds into the same
// tree twice, so a probe run starts from the same state.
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

// TestContinueStateArchiveFailureKeepsTheFile closes the "не молчит" half of
// К6.2: a failed archive stops the step and the state file stays.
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
