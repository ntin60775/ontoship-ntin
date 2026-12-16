package main

import (
	"os"
	"strings"
	"testing"
)

// spec: docs/plans/upgrade-engine.md#Г3 — манифест пакета: id,
// applies_when, on_inapplicable, steps с expect и evidence; шаг без expect —
// невалидный манифест; поля to нет, манифест с to отвергается парсером.
// spec: docs/plans/upgrade-package-kinds.md#Г1 — kind обязателен:
// reconcile | migrate, значение по умолчанию не подставляется.

const validManifest = `id: example
kind: migrate
applies_when: []
on_inapplicable: skip
steps:
  - type: run
    run: scripts/install.sh
    expect: core installed
    evidence: upgrade/packages/example/evidence.md
  - type: check
    check: upgrade/ledger.yaml
    expect: ledger readable
    evidence: upgrade/packages/example/evidence.md
  - type: ask
    ask: continue?
    expect: operator answered
    evidence: upgrade/packages/example/evidence.md
  - type: agent
    agent: run the brief
    expect: brief executed
    evidence: upgrade/packages/example/evidence.md
`

func TestParseManifestValid(t *testing.T) {
	manifest, err := ParseManifest([]byte(validManifest))
	if err != nil {
		t.Fatalf("ParseManifest: %v", err)
	}
	if manifest.ID != "example" {
		t.Fatalf("manifest = %+v", manifest)
	}
	if manifest.Kind != "migrate" {
		t.Fatalf("kind = %q, want migrate", manifest.Kind)
	}
	if manifest.OnInapplicable != "skip" {
		t.Fatalf("on_inapplicable = %q, want skip", manifest.OnInapplicable)
	}
	if len(manifest.AppliesWhen) != 0 {
		t.Fatalf("applies_when = %#v, want empty list", manifest.AppliesWhen)
	}
	if len(manifest.Steps) != 4 {
		t.Fatalf("steps = %d, want 4", len(manifest.Steps))
	}
	for index, want := range []string{"run", "check", "ask", "agent"} {
		step := manifest.Steps[index]
		if step.Type != want {
			t.Fatalf("step %d type = %q, want %q", index, step.Type, want)
		}
		if step.Expect == "" || step.Evidence == "" || step.Payload == "" {
			t.Fatalf("step %d = %+v", index, step)
		}
	}
}

func TestParseManifestDefaultsOnInapplicableToStop(t *testing.T) {
	withDefault := strings.Replace(validManifest,
		"on_inapplicable: skip\n", "", 1)
	manifest, err := ParseManifest([]byte(withDefault))
	if err != nil {
		t.Fatalf("ParseManifest: %v", err)
	}
	if manifest.OnInapplicable != "stop" {
		t.Fatalf("on_inapplicable = %q, want stop", manifest.OnInapplicable)
	}
}

func TestParseManifestRejectsBrokenManifest(t *testing.T) {
	cases := []struct {
		name     string
		manifest string
		want     string
	}{
		{"missing id", strings.Replace(validManifest, "id: example\n", "", 1), "missing id"},
		{"bad id", strings.Replace(validManifest, "id: example", "id: Example", 1), "does not match"},
		{"missing kind", strings.Replace(validManifest, "kind: migrate\n", "", 1), "missing kind"},
		{"bad kind", strings.Replace(validManifest, "kind: migrate", "kind: hybrid", 1), "neither reconcile nor migrate"},
		{"to field", strings.Replace(validManifest, "id: example\n", "id: example\nto: v1.0.0\n", 1), "field to not found"},
		{"missing applies_when", strings.Replace(validManifest, "applies_when: []\n", "", 1), "missing applies_when"},
		{"bad on_inapplicable", strings.Replace(validManifest, "on_inapplicable: skip", "on_inapplicable: maybe", 1), "neither skip nor stop"},
		{"unknown field", strings.Replace(validManifest, "id: example\n", "id: example\nextra: 1\n", 1), "extra"},
		{"missing steps", validManifest[:strings.Index(validManifest, "steps:")], "missing steps"},
		{"empty steps", strings.Replace(validManifest, validManifest[strings.Index(validManifest, "steps:"):], "steps: []\n", 1), "must not be empty"},
		{"missing step type", strings.Replace(validManifest,
			"  - type: run\n    run: scripts/install.sh",
			"  - run: scripts/install.sh", 1), "missing type"},
		{"unknown step type", strings.Replace(validManifest, "  - type: run", "  - type: explode", 1), "unknown type"},
		{"wrong payload", strings.Replace(validManifest, "    run: scripts/install.sh", "    check: scripts/install.sh", 1), "check payload on run step"},
		{"missing payload", strings.Replace(validManifest, "    run: scripts/install.sh\n", "", 1), "missing run payload"},
		{"missing expect", strings.Replace(validManifest, "    expect: core installed\n", "", 1), "missing expect"},
		{"missing evidence", strings.Replace(validManifest, "    evidence: upgrade/packages/example/evidence.md\n", "", 1), "missing evidence"},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			_, err := ParseManifest([]byte(tc.manifest))
			if err == nil {
				t.Fatalf("manifest accepted, want refusal %q", tc.want)
			}
			if !strings.Contains(err.Error(), tc.want) {
				t.Fatalf("error %q does not name %q", err, tc.want)
			}
		})
	}
}

func TestParseManifestRejectsStepWithoutExpect(t *testing.T) {
	broken := strings.Replace(validManifest,
		"    expect: core installed\n", "", 1)
	_, err := ParseManifest([]byte(broken))
	if err == nil {
		t.Fatal("step without expect accepted")
	}
	if !strings.Contains(err.Error(), "missing expect") {
		t.Fatalf("error does not name expect: %v", err)
	}
}

func TestExampleManifestFixture(t *testing.T) {
	data, err := os.ReadFile("testdata/example/manifest.yaml")
	if err != nil {
		t.Fatalf("example manifest: %v", err)
	}
	manifest, err := ParseManifest(data)
	if err != nil {
		t.Fatalf("ParseManifest: %v", err)
	}
	if manifest.ID != "example" {
		t.Fatalf("id = %q, want example", manifest.ID)
	}
	types := map[string]bool{}
	for _, step := range manifest.Steps {
		types[step.Type] = true
		if step.Expect == "" || step.Evidence == "" {
			t.Fatalf("step %+v misses expect or evidence", step)
		}
	}
	for _, want := range []string{"run", "check", "ask", "agent"} {
		if !types[want] {
			t.Fatalf("example manifest misses a %s step", want)
		}
	}
}
