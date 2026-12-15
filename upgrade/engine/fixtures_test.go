package main

import (
	"fmt"
	"os"
	"path/filepath"
	"testing"
)

// installStub stands in for scripts/install.sh: it proves the engine passes
// the consumer and the channel, and puts the producer's skills into the
// consumer the way the real installer puts the core (К5.1).
const installStub = `#!/usr/bin/env bash
set -euo pipefail
printf '%s\n' "$*" >> "$UPGRADE_PRODUCER/install-args.log"
mkdir -p "$UPGRADE_CONSUMER/.agents/skills"
cp -R "$UPGRADE_PRODUCER/skills/." "$UPGRADE_CONSUMER/.agents/skills/"
`

// pluginMatrix is the layout matrix the delivery checks read: two layouts with
// the same roles, every role on a declared route.
const pluginMatrix = `routes:
  - name: q38
  - name: cash
layouts:
  - name: fresh
    active: true
    roles:
      critic: q38
      reviewer-code: cash
  - name: crisis
    active: false
    roles:
      critic: q38
      reviewer-code: cash
`

// buildProducer writes a producer checkout with the ledger, one evidence
// file, the core to install, the layout plugin matrix and the named packages,
// then makes it a git repo (the ledger hole check reads git tags).
func buildProducer(t *testing.T, ledger string, packages map[string]string) string {
	t.Helper()
	root := t.TempDir()
	files := map[string]string{
		"upgrade/ledger.yaml":                       ledger,
		"upgrade/evidence.txt":                      "evidence\n",
		"skills/demo/SKILL.md":                      "# demo\n",
		"scripts/install.sh":                        installStub,
		"plugins/dsh-ontoship/layouts.example.yaml": pluginMatrix,
	}
	for id, manifest := range packages {
		files[filepath.Join("upgrade", "packages", id, "manifest.yaml")] = manifest
	}
	for relative, body := range files {
		path := filepath.Join(root, relative)
		if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(path, []byte(body), 0o644); err != nil {
			t.Fatal(err)
		}
	}
	if err := os.Chmod(filepath.Join(root, "scripts", "install.sh"), 0o755); err != nil {
		t.Fatal(err)
	}
	if _, err := git(root, "init", "-q"); err != nil {
		t.Fatal(err)
	}
	return root
}

// buildConsumer writes a clean git repository with one commit: the consumer
// project the engine updates.
func buildConsumer(t *testing.T) string {
	t.Helper()
	consumer := t.TempDir()
	if _, err := git(consumer, "init", "-q"); err != nil {
		t.Fatal(err)
	}
	for key, value := range map[string]string{
		"user.email": "test@example.com",
		"user.name":  "test",
	} {
		if _, err := git(consumer, "config", key, value); err != nil {
			t.Fatal(err)
		}
	}
	if err := os.WriteFile(filepath.Join(consumer, "README.md"), []byte("consumer\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "add", "-A"); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "commit", "-m", "init"); err != nil {
		t.Fatal(err)
	}
	return consumer
}

// step writes one manifest step of the named type.
func step(stepType, payload string) string {
	return fmt.Sprintf("  - type: %s\n    %s: %s\n    expect: шаг %s выполнен\n    evidence: upgrade/evidence.txt\n",
		stepType, stepType, payload, stepType)
}

// manifest writes a package manifest with the given predicates and steps.
func manifest(id, to, onInapplicable string, predicates []string, steps ...string) string {
	body := fmt.Sprintf("id: %s\nto: %s\n", id, to)
	if len(predicates) == 0 {
		body += "applies_when: []\n"
	} else {
		body += "applies_when:\n"
		for _, predicate := range predicates {
			body += fmt.Sprintf("  - %s\n", predicate)
		}
	}
	body += "on_inapplicable: " + onInapplicable + "\nsteps:\n"
	for _, line := range steps {
		body += line
	}
	return body
}

// ledgerOf writes a ledger record list.
func ledgerOf(base string, records ...string) string {
	body := "schema: ontoship-ledger/1\nbase: " + base + "\n"
	if len(records) == 0 {
		return body + "versions: []\n"
	}
	body += "versions:\n"
	for _, record := range records {
		body += record
	}
	return body
}

// record writes one ledger record.
func record(version string, packages []string, reason string) string {
	body := fmt.Sprintf("  - version: %s\n    tag: %s\n", version, version)
	if len(packages) == 0 {
		body += "    packages: []\n"
	} else {
		body += "    packages: [" + packages[0]
		for _, name := range packages[1:] {
			body += ", " + name
		}
		body += "]\n"
	}
	if reason != "" {
		body += "    reason: " + reason + "\n"
	}
	return body
}

// runEngine runs one engine invocation from the producer root.
func runEngine(t *testing.T, root string, args ...string) (int, string, string) {
	t.Helper()
	return runCLI(args, root)
}

// applyConsumer runs upgrade apply against the consumer.
func applyConsumer(t *testing.T, root, consumer string, args ...string) (int, string, string) {
	t.Helper()
	full := append([]string{"apply", "--consumer", consumer}, args...)
	return runEngine(t, root, full...)
}

// applyWithBriefs runs apply the way the calling session does: a fresh run
// stops at the init brief with exit 4, so every brief is answered by a resume.
// An ask, a stop or the finished run is returned as is.
func applyWithBriefs(t *testing.T, root, consumer string, args ...string) (int, string, string) {
	t.Helper()
	code, stdout, stderr := applyConsumer(t, root, consumer, args...)
	// The fixture run owes one delivery brief per package with an agent step
	// at most; a longer chain is a loop, not a pause.
	for resumes := 0; code == exitBrief; resumes++ {
		if resumes >= 9 {
			t.Fatalf("briefs do not end: %q", stdout)
		}
		code, stdout, stderr = applyConsumer(t, root, consumer,
			append(args, "--resume")...)
	}
	return code, stdout, stderr
}

// resumeUntilStop finishes a run that already stopped at a brief: every
// further brief is answered by a resume, an ask or a stop is returned.
func resumeUntilStop(t *testing.T, root, consumer string, args ...string) (int, string, string) {
	t.Helper()
	full := append([]string{"--resume"}, args...)
	code, stdout, stderr := applyConsumer(t, root, consumer, full...)
	for resumes := 0; code == exitBrief; resumes++ {
		if resumes >= 9 {
			t.Fatalf("briefs do not end: %q", stdout)
		}
		code, stdout, stderr = applyConsumer(t, root, consumer, full...)
	}
	return code, stdout, stderr
}

// rawDirty lists the consumer's uncommitted paths exactly as git sees them,
// including the engine's own lock and journal: the tests must not hide a
// leaked file behind the engine's exclusion list.
func rawDirty(t *testing.T, consumer string) []string {
	t.Helper()
	paths, err := dirtyPathsAll(consumer)
	if err != nil {
		t.Fatal(err)
	}
	return paths
}

// validStamp is a stamp that passes the schema checks: copy channel, a
// layout name and a date.
func validStamp(version string) Stamp {
	return Stamp{Schema: stampSchema, Version: version, Channel: "copy",
		Layout: "unknown", Date: "2026-12-15"}
}

// readFile reads a consumer file; a missing file is returned as an empty
// string with ok=false.
func readFile(t *testing.T, consumer, relative string) (string, bool) {
	t.Helper()
	data, err := os.ReadFile(filepath.Join(consumer, relative))
	if err != nil {
		return "", false
	}
	return string(data), true
}
