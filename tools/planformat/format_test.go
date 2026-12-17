package main

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

const validSpec = `---
node_type: plan
status: active
updated: 2026-12-15
---

# probe

## Цель

Цель пробы.

## Критерии готовности

- **Г1 — готово.** Доказательство.

## Рамки

- Рамка.

## Ограничения

- Ограничение.

## Контекст

- Контекст.

## Решения

| # | решение |
|---|---|
| 1 | проба |
`

// spec: docs/plans/plan-format.md#Г2 — каноническая спека не даёт нарушений.
func TestValidateAcceptsCanonicalSpec(t *testing.T) {
	if got := validate(validSpec); len(got) != 0 {
		t.Fatalf("validate(validSpec) = %v, want no violations", got)
	}
}

// spec: docs/plans/plan-format.md#Г2 — раздел, порядок, имя и ISO-даты,
// включая суффикс T, дают нарушения.
func TestValidateReportsSectionOrderNameAndDate(t *testing.T) {
	missing := strings.Replace(validSpec, "\n## Рамки\n\n- Рамка.\n", "", 1)
	if got := validate(missing); !hasViolation(got, "нет обязательного раздела «Рамки»") {
		t.Fatalf("missing section: got %v", got)
	}

	swapped := strings.Replace(validSpec,
		"## Рамки\n\n- Рамка.\n\n## Ограничения\n\n- Ограничение.",
		"## Ограничения\n\n- Ограничение.\n\n## Рамки\n\n- Рамка.", 1)
	if got := validate(swapped); !hasViolation(got, "нарушен порядок разделов") {
		t.Fatalf("order: got %v", got)
	}

	oldName := strings.Replace(validSpec, "## Критерии готовности",
		"## Готово", 1)
	if got := validate(oldName); !hasViolation(got, "неканоническое имя раздела") {
		t.Fatalf("name: got %v", got)
	}

	for _, date := range []string{"2026-12-15", "2026-12-15T10:00"} {
		dated := strings.Replace(validSpec, "Цель пробы.",
			"Цель пробы "+date+".", 1)
		if got := validate(dated); !hasViolation(got, "ISO-дата в теле") {
			t.Fatalf("date %q: got %v", date, got)
		}
	}
}

// spec: docs/plans/plan-format.md#Г2 — заголовок внутри ограждения не
// читается; смешанные ```/~~~ не закрывают чужое ограждение.
func TestParseHeadingsRespectsMixedFences(t *testing.T) {
	cases := []string{
		"~~~text\n```\n## Готово\n```\n~~~",
		"```text\n~~~\n## Готово\n~~~\n```",
	}
	for _, block := range cases {
		spec := strings.Replace(validSpec, "## Контекст\n\n- Контекст.\n",
			"## Контекст\n\n"+block+"\n\n- Контекст.\n", 1)
		if got := validate(spec); len(got) != 0 {
			t.Fatalf("fenced heading leaked for %q: %v", block, got)
		}
	}
}

func hasViolation(got []violation, needle string) bool {
	for _, v := range got {
		if strings.Contains(v.message, needle) {
			return true
		}
	}
	return false
}

// independentHeadings extracts level-2 headings with the test's own
// parsing, so the expected order is not computed by the code under test.
func independentHeadings(text string) []string {
	var names []string
	for _, line := range strings.Split(text, "\n") {
		if strings.HasPrefix(line, "## ") {
			names = append(names, strings.TrimSpace(strings.TrimPrefix(line, "## ")))
		}
	}
	return names
}

// spec: docs/plans/plan-format.md#Г3 — переименование, перенос и добавление
// «Решений» идемпотентны; порядок проверяется независимым извлечением.
func TestMigrateTextRenamesMovesAddsAndIsIdempotent(t *testing.T) {
	old := `---
node_type: plan
status: active
---

# probe

## Цель

Цель.

## Решения

| # | решение |
|---|---|
| 1 | проба |

## Готово

- **Г1 — готово.** Доказательство.

## Рамки

- Рамка.

## Ограничения

- Ограничение.

## Контекст

- Контекст.
`
	first := migrateText(old)
	if strings.Contains(first, "## Готово") {
		t.Fatalf("old heading survived: %s", first)
	}
	if !strings.Contains(first, "## Критерии готовности") {
		t.Fatalf("canonical heading missing: %s", first)
	}
	want := []string{
		"Цель", "Критерии готовности", "Рамки",
		"Ограничения", "Контекст", "Решения",
	}
	if got := independentHeadings(first); strings.Join(got, ",") != strings.Join(want, ",") {
		t.Fatalf("headings = %v, want %v", got, want)
	}
	if second := migrateText(first); second != first {
		t.Fatalf("migrateText is not idempotent:\n--- first ---\n%s\n--- second ---\n%s",
			first, second)
	}

	noDecisions := strings.Replace(validSpec, "## Решения\n\n| # | решение |\n|---|---|\n| 1 | проба |\n", "", 1)
	added := migrateText(noDecisions)
	if !strings.HasSuffix(added, "\n## Решения\n") {
		t.Fatalf("missing empty Решения at end: %q", added)
	}
	if second := migrateText(added); second != added {
		t.Fatalf("migrateText after adding Решения is not idempotent")
	}
}

func writeSpec(t *testing.T, root, name, body string) string {
	t.Helper()
	dir := filepath.Join(root, "docs", "plans")
	if err := os.MkdirAll(dir, 0o755); err != nil {
		t.Fatal(err)
	}
	path := filepath.Join(dir, name)
	if err := os.WriteFile(path, []byte(body), 0o644); err != nil {
		t.Fatal(err)
	}
	return path
}

// spec: docs/plans/plan-format.md#Г2 — исключения и счётчики check.
// spec: docs/plans/plan-format.md#Г3 — migrate не трогает исключённые и фикстуры.
func TestRunCheckAndMigrateHonorExclusionsAndCounts(t *testing.T) {
	root := t.TempDir()
	writeSpec(t, root, "README.md", "# Plans\n")
	writeSpec(t, root, "probe.md", validSpec)
	oldExcluded := `---
node_type: plan
status: active
---

# old

## Готово

Дата 2026-11-02.
`
	excludedPath := writeSpec(t, root, "entry-and-continuity.md", oldExcluded)
	fixtureDir := filepath.Join(root, "fixtures")
	if err := os.MkdirAll(fixtureDir, 0o755); err != nil {
		t.Fatal(err)
	}
	fixturePath := filepath.Join(fixtureDir, "spec.md")
	if err := os.WriteFile(fixturePath, []byte(oldExcluded), 0o644); err != nil {
		t.Fatal(err)
	}

	var out, errBuf bytes.Buffer
	if code := run([]string{"check", root}, &out, &errBuf); code != 0 {
		t.Fatalf("check clean: code %d, out %q, err %q", code, out.String(), errBuf.String())
	}
	if !strings.Contains(out.String(), "проверено 1, исключено 1") {
		t.Fatalf("check summary = %q", out.String())
	}

	if code := run([]string{"migrate", root}, &out, &errBuf); code != 0 {
		t.Fatalf("migrate: code %d, err %q", code, errBuf.String())
	}
	if !strings.Contains(out.String(), "изменено 0, оставлено ручных 0") {
		t.Fatalf("migrate summary = %q", out.String())
	}
	for _, path := range []string{excludedPath, fixturePath} {
		data, err := os.ReadFile(path)
		if err != nil {
			t.Fatal(err)
		}
		if string(data) != oldExcluded {
			t.Fatalf("excluded or fixture file changed: %s", path)
		}
	}
}

// spec: docs/plans/plan-format.md#Г2 — нулевая выборка даёт код 2.
func TestRunRefusesZeroCorpus(t *testing.T) {
	root := t.TempDir()
	writeSpec(t, root, "README.md", "# Plans\n")
	old := `---
node_type: plan
status: active
---

## Готово

- **Г1 — готово.** x
`
	writeSpec(t, root, "entry-and-continuity.md", old)

	var out, errBuf bytes.Buffer
	if code := run([]string{"check", root}, &out, &errBuf); code != 2 {
		t.Fatalf("check zero corpus: code %d, want 2", code)
	}
	if !strings.Contains(errBuf.String(), "нет проверяемых спек") {
		t.Fatalf("refusal message = %q", errBuf.String())
	}
}

// spec: docs/plans/plan-format.md#Г2 — существующий docs/plans без спек —
// успешный пустой прогон, а не отказ.
func TestRunEmptyPlansIsNoop(t *testing.T) {
	root := t.TempDir()
	writeSpec(t, root, "README.md", "# Plans\n")

	var out, errBuf bytes.Buffer
	if code := run([]string{"check", root}, &out, &errBuf); code != 0 {
		t.Fatalf("check empty plans: code %d, out %q, err %q",
			code, out.String(), errBuf.String())
	}
	if !strings.Contains(out.String(), "проверено 0, исключено 0") {
		t.Fatalf("check summary = %q", out.String())
	}

	out.Reset()
	errBuf.Reset()
	if code := run([]string{"migrate", root}, &out, &errBuf); code != 0 {
		t.Fatalf("migrate empty plans: code %d, out %q, err %q",
			code, out.String(), errBuf.String())
	}
	if !strings.Contains(out.String(), "изменено 0, оставлено ручных 0") {
		t.Fatalf("migrate summary = %q", out.String())
	}
}
