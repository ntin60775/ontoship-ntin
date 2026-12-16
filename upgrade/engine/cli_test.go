package main

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// spec: docs/plans/upgrade-engine.md#Г3 — `upgrade verify --package <id>`
// validates the manifest of an example package and refuses a broken
// manifest or a step without expect with exit 2 and a named reason.

func producerRoot(t *testing.T, packages map[string]string) string {
	t.Helper()
	root := t.TempDir()
	if err := os.MkdirAll(filepath.Join(root, "upgrade"), 0o755); err != nil {
		t.Fatal(err)
	}
	ledger := "schema: ontoship-ledger/1\nbase: v1.0.0\nversions: []\n"
	if err := os.WriteFile(filepath.Join(root, "upgrade", "ledger.yaml"), []byte(ledger), 0o644); err != nil {
		t.Fatal(err)
	}
	if _, err := git(root, "init", "-q"); err != nil {
		t.Fatal(err)
	}
	for id, manifest := range packages {
		dir := filepath.Join(root, "upgrade", "packages", id)
		if err := os.MkdirAll(dir, 0o755); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(filepath.Join(dir, "manifest.yaml"), []byte(manifest), 0o644); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(filepath.Join(dir, "evidence.md"), []byte("evidence\n"), 0o644); err != nil {
			t.Fatal(err)
		}
	}
	return root
}

func runCLI(args []string, cwd string) (int, string, string) {
	var stdout, stderr bytes.Buffer
	code := run(args, cwd, &stdout, &stderr)
	return code, stdout.String(), stderr.String()
}

func TestVerifyPackageAcceptsExamplePackage(t *testing.T) {
	root := producerRoot(t, map[string]string{"example": validManifest})
	code, stdout, stderr := runCLI([]string{"verify", "--package", "example"}, root)
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %q", code, stderr)
	}
	if stderr != "" {
		t.Fatalf("stderr = %q, want empty", stderr)
	}
	if !strings.Contains(stdout, "verify: ok") {
		t.Fatalf("stdout = %q", stdout)
	}
}

func TestVerifyPackageAcceptsExampleFixture(t *testing.T) {
	manifest, err := os.ReadFile("testdata/example/manifest.yaml")
	if err != nil {
		t.Fatal(err)
	}
	evidence, err := os.ReadFile("testdata/example/evidence.txt")
	if err != nil {
		t.Fatal(err)
	}
	root := producerRoot(t, map[string]string{"example": string(manifest)})
	packageDir := filepath.Join(root, "upgrade", "packages", "example")
	if err := os.WriteFile(filepath.Join(packageDir, "evidence.txt"), evidence, 0o644); err != nil {
		t.Fatal(err)
	}
	code, stdout, stderr := runCLI([]string{"verify", "--package", "example"}, root)
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %q", code, stderr)
	}
	if !strings.Contains(stdout, "verify: ok") {
		t.Fatalf("stdout = %q", stdout)
	}
}

func TestVerifyPackageRejectsManifestWithTo(t *testing.T) {
	broken := strings.Replace(validManifest,
		"id: example\n", "id: example\nto: v1.0.0\n", 1)
	root := producerRoot(t, map[string]string{"example": broken})
	code, stdout, stderr := runCLI([]string{"verify", "--package", "example"}, root)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d (stdout %q, stderr %q)", code, exitStop, stdout, stderr)
	}
	if stdout != "" {
		t.Fatalf("stdout = %q, want empty", stdout)
	}
	if !strings.Contains(stderr, "upgrade:") || !strings.Contains(stderr, "field to not found") {
		t.Fatalf("stderr = %q, want a named reason", stderr)
	}
}

func TestVerifyPackageRejectsStepWithoutExpect(t *testing.T) {
	broken := strings.Replace(validManifest,
		"    expect: core installed\n", "", 1)
	root := producerRoot(t, map[string]string{"example": broken})
	code, _, stderr := runCLI([]string{"verify", "--package", "example"}, root)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d (stderr %q)", code, exitStop, stderr)
	}
	if !strings.Contains(stderr, "missing expect") {
		t.Fatalf("stderr = %q, want a named reason", stderr)
	}
}

func TestVerifyPackageRejectsMismatchedID(t *testing.T) {
	other := strings.Replace(validManifest, "id: example", "id: other", 1)
	root := producerRoot(t, map[string]string{"example": other})
	code, _, stderr := runCLI([]string{"verify", "--package", "example"}, root)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d (stderr %q)", code, exitStop, stderr)
	}
	if !strings.Contains(stderr, "manifest id") {
		t.Fatalf("stderr = %q, want manifest id mismatch", stderr)
	}
}

func TestVerifyPackageRejectsMissingPackage(t *testing.T) {
	root := producerRoot(t, nil)
	code, _, stderr := runCLI([]string{"verify", "--package", "absent"}, root)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d (stderr %q)", code, exitStop, stderr)
	}
	if !strings.Contains(stderr, "absent") {
		t.Fatalf("stderr = %q, want the package id", stderr)
	}
}

func TestFindProducerRootWalksUp(t *testing.T) {
	root := producerRoot(t, nil)
	nested := filepath.Join(root, "upgrade", "engine")
	if err := os.MkdirAll(nested, 0o755); err != nil {
		t.Fatal(err)
	}
	found, err := findProducerRoot(nested)
	if err != nil {
		t.Fatalf("findProducerRoot: %v", err)
	}
	if found != root {
		t.Fatalf("root = %q, want %q", found, root)
	}
}

func TestRunRejectsMissingCommand(t *testing.T) {
	code, stdout, stderr := runCLI(nil, t.TempDir())
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if stdout != "" || !strings.Contains(stderr, "usage:") {
		t.Fatalf("stdout = %q, stderr = %q", stdout, stderr)
	}
}

func TestVerifyPackageRejectsOutsideProducerCheckout(t *testing.T) {
	outside := t.TempDir()
	code, _, stderr := runCLI([]string{"verify", "--package", "example"}, outside)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "не внутри чекаута продюсера") {
		t.Fatalf("stderr = %q, want named root refusal", stderr)
	}
}
