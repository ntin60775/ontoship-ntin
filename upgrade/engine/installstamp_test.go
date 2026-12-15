package main

import (
	"encoding/json"
	"os"
	"os/exec"
	"path/filepath"
	"reflect"
	"sort"
	"testing"
)

// spec: docs/plans/upgrade-engine.md#Г5 — `scripts/install.sh` и `upgrade
// apply` пишут печать одной формы: тест сравнивает форму двух писателей, а
// не только каждый с самим собой.

// installStamp runs scripts/install.sh of this checkout into a temp project
// and returns the stamp it wrote.
func installStamp(t *testing.T, mode string) map[string]any {
	t.Helper()
	repo, err := filepath.Abs(filepath.Join("..", ".."))
	if err != nil {
		t.Fatal(err)
	}
	script := filepath.Join(repo, "scripts", "install.sh")
	if _, err := os.Stat(script); err != nil {
		t.Fatalf("install.sh: %v", err)
	}
	if _, err := exec.LookPath("bash"); err != nil {
		t.Skip("bash отсутствует: install.sh не запустить")
	}
	project := t.TempDir()
	home := t.TempDir()
	args := []string{script}
	if mode != "" {
		args = append(args, mode)
	}
	args = append(args, project)
	cmd := exec.Command("bash", args...)
	cmd.Env = append(os.Environ(), "HOME="+home)
	if out, err := cmd.CombinedOutput(); err != nil {
		t.Fatalf("install.sh: %v\n%s", err, out)
	}
	data, err := os.ReadFile(filepath.Join(project, ".agents", "ontoship.json"))
	if err != nil {
		t.Fatalf("install stamp: %v", err)
	}
	var stamp map[string]any
	if err := json.Unmarshal(data, &stamp); err != nil {
		t.Fatalf("install stamp is not JSON: %v", err)
	}
	return stamp
}

// schemaRequired names the required fields of upgrade/stamp.schema.json: the
// independent source both writers are compared against.
func schemaRequired(t *testing.T) []string {
	t.Helper()
	data, err := os.ReadFile("../stamp.schema.json")
	if err != nil {
		t.Fatalf("stamp.schema.json: %v", err)
	}
	var schema struct {
		Required []string `json:"required"`
	}
	if err := json.Unmarshal(data, &schema); err != nil {
		t.Fatalf("stamp.schema.json: %v", err)
	}
	required := append([]string{}, schema.Required...)
	sort.Strings(required)
	return required
}

func TestInstallStampHasTheEngineForm(t *testing.T) {
	stamp := installStamp(t, "")
	var keys []string
	for key := range stamp {
		keys = append(keys, key)
	}
	sort.Strings(keys)
	if want := schemaRequired(t); !reflect.DeepEqual(keys, want) {
		t.Fatalf("install stamp keys %v, engine stamp %v", keys, want)
	}
	if stamp["schema"] != stampSchema {
		t.Fatalf("install stamp schema = %v, want %s", stamp["schema"], stampSchema)
	}
	if stamp["channel"] != "link" {
		t.Fatalf("install stamp channel = %v, want link", stamp["channel"])
	}
	if stamp["layout"] != "unknown" {
		t.Fatalf("install stamp layout = %v, want unknown", stamp["layout"])
	}
	if packages, ok := stamp["packages"].([]any); !ok || len(packages) != 0 {
		t.Fatalf("install stamp packages = %v, want []", stamp["packages"])
	}
}

func TestInstallStampSurvivesTheEngineReader(t *testing.T) {
	stamp := installStamp(t, "--copy")
	project := t.TempDir()
	data, err := json.Marshal(stamp)
	if err != nil {
		t.Fatal(err)
	}
	if err := os.MkdirAll(filepath.Join(project, ".agents"), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(stampPath(project), data, 0o644); err != nil {
		t.Fatal(err)
	}
	read, err := readStamp(project)
	if err != nil {
		t.Fatalf("the engine rejects the install stamp: %v", err)
	}
	if read.Channel != "copy" {
		t.Fatalf("channel = %q, want copy", read.Channel)
	}
}

func TestEngineStampPassesTheSchemaRules(t *testing.T) {
	stamp := newStamp(nil, "v1.0.0", []string{"alpha"})
	if problems := stampProblems(stamp); len(problems) > 0 {
		t.Fatalf("newStamp violates its own schema: %v", problems)
	}
	dev := newStamp(nil, "v0.8.0-131-g46d4b7c", nil)
	if problems := stampProblems(dev); len(problems) > 0 {
		t.Fatalf("a dev description is rejected: %v", problems)
	}
	sha := newStamp(nil, "46d4b7c", nil)
	if problems := stampProblems(sha); len(problems) > 0 {
		t.Fatalf("a bare sha is rejected: %v", problems)
	}
	broken := newStamp(nil, "1.0.0", nil)
	if problems := stampProblems(broken); len(problems) == 0 {
		t.Fatal("a non-version was accepted")
	}
}

func TestStampUnknownAndBareShaAreAccepted(t *testing.T) {
	for _, version := range []string{"unknown", "46d4b7c"} {
		stamp := newStamp(nil, version, nil)
		if problems := stampProblems(stamp); len(problems) > 0 {
			t.Fatalf("stamp version %q rejected: %v", version, problems)
		}
	}
	if problems := stampProblems(newStamp(nil, "v1.2.3-rc1", nil)); len(problems) == 0 {
		t.Fatal("a pre-release tag was accepted: the schema allows only tag, dev, sha, unknown")
	}
}
