package main

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// spec: docs/plans/unit-worktree.md#Г7 — манифест пакета unit-worktree
// валиден движком обновлений: kind migrate, один шаг check с expect и
// evidence, файл evidence существует; шаг check печатает строку expect.
func TestUnitWorktreePackageManifestValid(t *testing.T) {
	producer, err := filepath.Abs(filepath.Join("..", ".."))
	if err != nil {
		t.Fatal(err)
	}
	manifest, err := ValidatePackage(producer, "unit-worktree")
	if err != nil {
		t.Fatalf("package unit-worktree: %v", err)
	}
	if manifest.Kind != "migrate" {
		t.Fatalf("kind = %q, want migrate", manifest.Kind)
	}
	if len(manifest.AppliesWhen) != 0 {
		t.Fatalf("applies_when = %#v, want empty", manifest.AppliesWhen)
	}
	if manifest.OnInapplicable != "stop" {
		t.Fatalf("on_inapplicable = %q, want stop", manifest.OnInapplicable)
	}
	if len(manifest.Steps) != 1 {
		t.Fatalf("steps = %#v, want one check step", manifest.Steps)
	}
	step := manifest.Steps[0]
	if step.Type != "check" {
		t.Fatalf("step type = %q, want check", step.Type)
	}
	if strings.TrimSpace(step.Expect) == "" {
		t.Fatal("step check has no expect")
	}
	if strings.TrimSpace(step.Evidence) == "" {
		t.Fatal("step check has no evidence")
	}
	evidence := filepath.Join(producer, filepath.FromSlash(step.Evidence))
	if _, err := os.Stat(evidence); err != nil {
		t.Fatalf("evidence: %v", err)
	}

	consumer := t.TempDir()
	plans := filepath.Join(consumer, "docs", "plans")
	if err := os.MkdirAll(plans, 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(plans, "done.md"),
		[]byte("---\nnode_type: plan\nunit: done\n---\n\n# done\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	var stdout, stderr bytes.Buffer
	if err := runShell(consumer, producer, step.Payload, &stdout, &stderr); err != nil {
		t.Fatalf("check step: %v; stderr = %s", err, stderr.String())
	}
	if !strings.Contains(stdout.String(), step.Expect) {
		t.Fatalf("check output %q does not contain expect %q", stdout.String(), step.Expect)
	}
}
