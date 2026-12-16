package main

import (
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// spec: docs/plans/roles-layout-live-source.md#Г5 — чужие правки на resume
// останавливают прогон, а свои проходят.
func TestResumeStopsOnForeignChanges(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("ask", "Продолжить?")),
	})
	consumer := buildConsumer(t)
	if code, _, stderr := applyWithBriefs(t, producer, consumer); code != exitAsk {
		t.Fatalf("exit = %d, want ask: %s", code, stderr)
	}
	if err := os.WriteFile(filepath.Join(consumer, "foreign.txt"), []byte("x"), 0o644); err != nil {
		t.Fatal(err)
	}
	code, _, stderr := applyConsumer(t, producer, consumer, "--resume", "--answer", "да")
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "чужие правки") || !strings.Contains(stderr, "foreign.txt") {
		t.Fatalf("stderr = %q, want the named foreign path", stderr)
	}
}

func TestResumeAllowsOwnChanges(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil,
			step("run", "printf 'own\\n' > own.txt"),
			step("ask", "Продолжить?")),
	})
	consumer := buildConsumer(t)
	if code, _, stderr := applyWithBriefs(t, producer, consumer); code != exitAsk {
		t.Fatalf("exit = %d, want ask: %s", code, stderr)
	}
	code, _, stderr := applyConsumer(t, producer, consumer, "--resume", "--answer", "да")
	if code != exitOK {
		t.Fatalf("resume exit = %d, stderr = %s", code, stderr)
	}
	if _, ok := readFile(t, consumer, "own.txt"); !ok {
		t.Fatal("own work lost on resume")
	}
}

// spec: docs/plans/roles-layout-live-source.md#Г5 — упавший шаг оставляет
// свои правки в Touched, поэтому abort их снимает.
func TestFailedStepRecordsTouched(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil,
			step("run", "printf 'partial\\n' > partial.txt; exit 7")),
	})
	consumer := buildConsumer(t)
	if code, _, stderr := applyWithBriefs(t, producer, consumer); code != exitStop {
		t.Fatalf("exit = %d, want stop: %s", code, stderr)
	}
	journal, err := readJournal(consumer)
	if err != nil || journal == nil {
		t.Fatalf("journal = %#v, err = %v", journal, err)
	}
	found := false
	for _, path := range journal.Touched {
		if path == "partial.txt" {
			found = true
		}
	}
	if !found {
		t.Fatalf("Touched = %#v, want partial.txt", journal.Touched)
	}
	if code, _, stderr := applyConsumer(t, producer, consumer, "--abort"); code != exitOK {
		t.Fatalf("abort exit = %d, stderr = %s", code, stderr)
	}
	if _, ok := readFile(t, consumer, "partial.txt"); ok {
		t.Fatal("abort left the failed step's file behind")
	}
}

// spec: docs/plans/roles-layout-live-source.md#Г5 — вывод агентского брифа
// попадает в Touched, abort его снимает.
func TestAgentBriefRecordsTouched(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil,
			step("agent", "Исполнить бриф"),
			step("ask", "Продолжить?")),
	})
	consumer := buildConsumer(t)
	if code, _, stderr := applyConsumer(t, producer, consumer); code != exitBrief {
		t.Fatalf("exit = %d, want supply brief: %s", code, stderr)
	}
	if code, _, stderr := applyConsumer(t, producer, consumer, "--resume"); code != exitBrief {
		t.Fatalf("exit = %d, want package brief: %s", code, stderr)
	}
	if err := os.WriteFile(filepath.Join(consumer, "brief.txt"), []byte("x"), 0o644); err != nil {
		t.Fatal(err)
	}
	if code, _, stderr := applyConsumer(t, producer, consumer, "--resume"); code != exitAsk {
		t.Fatalf("exit = %d, want ask after brief: %s", code, stderr)
	}
	journal, err := readJournal(consumer)
	if err != nil || journal == nil {
		t.Fatalf("journal = %#v, err = %v", journal, err)
	}
	found := false
	for _, path := range journal.Touched {
		if path == "brief.txt" {
			found = true
		}
	}
	if !found {
		t.Fatalf("Touched = %#v, want brief.txt", journal.Touched)
	}
	if code, _, stderr := applyConsumer(t, producer, consumer, "--abort"); code != exitOK {
		t.Fatalf("abort exit = %d, stderr = %s", code, stderr)
	}
	if _, ok := readFile(t, consumer, "brief.txt"); ok {
		t.Fatal("abort left the brief's file behind")
	}
}

// spec: docs/plans/roles-layout-live-source.md#Г5 — голова ушла от
// записанной: abort отказывает и не сносит чужие коммиты.
func TestAbortRefusesMovedHead(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("ask", "Продолжить?")),
	})
	consumer := buildConsumer(t)
	if code, _, stderr := applyWithBriefs(t, producer, consumer); code != exitAsk {
		t.Fatalf("exit = %d, want ask: %s", code, stderr)
	}
	if err := os.WriteFile(filepath.Join(consumer, "late.txt"), []byte("x"), 0o644); err != nil {
		t.Fatal(err)
	}
	for _, args := range [][]string{{"add", "-A"}, {"commit", "-m", "оператор"}} {
		if _, err := git(consumer, args...); err != nil {
			t.Fatal(err)
		}
	}
	code, _, stderr := applyConsumer(t, producer, consumer, "--abort")
	if code != exitStop {
		t.Fatalf("exit = %d, want stop", code)
	}
	if !strings.Contains(stderr, "голова потребителя") {
		t.Fatalf("stderr = %q, want the moved-head refusal", stderr)
	}
	if _, ok := readFile(t, consumer, "late.txt"); !ok {
		t.Fatal("abort removed the operator's later commit")
	}
}

// spec: docs/plans/roles-layout-live-source.md#Г5 — старый журнал без
// записанной головы abort не откатывает.
func TestAbortRefusesOldJournalWithoutHead(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("ask", "Продолжить?")),
	})
	consumer := buildConsumer(t)
	if code, _, stderr := applyWithBriefs(t, producer, consumer); code != exitAsk {
		t.Fatalf("exit = %d, want ask: %s", code, stderr)
	}
	path := filepath.Join(consumer, ".agents", "upgrade", "journal.json")
	data, err := os.ReadFile(path)
	if err != nil {
		t.Fatal(err)
	}
	var raw map[string]any
	if err := json.Unmarshal(data, &raw); err != nil {
		t.Fatal(err)
	}
	delete(raw, "head")
	data, err = json.MarshalIndent(raw, "", "  ")
	if err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(path, data, 0o644); err != nil {
		t.Fatal(err)
	}
	code, _, stderr := applyConsumer(t, producer, consumer, "--abort")
	if code != exitStop {
		t.Fatalf("exit = %d, want stop", code)
	}
	if !strings.Contains(stderr, "без записанной головы") {
		t.Fatalf("stderr = %q, want the old-journal refusal", stderr)
	}
}

// spec: docs/plans/roles-layout-live-source.md#Г4 — журнал трёх шагов и
// манифест с четвёртым шагом: resume отказывает, а не пропускает шаг.
func TestResumeRefusesManifestWithFourthStep(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil,
			step("ask", "Первый?"),
			step("ask", "Второй?"),
			step("run", "true")),
	})
	consumer := buildConsumer(t)
	if code, _, stderr := applyWithBriefs(t, producer, consumer); code != exitAsk {
		t.Fatalf("exit = %d, want ask: %s", code, stderr)
	}
	changed := manifest("alpha", "stop", nil,
		step("ask", "Первый?"),
		step("ask", "Второй?"),
		step("run", "true"),
		step("run", "true"))
	path := filepath.Join(producer, "upgrade", "packages", "alpha", "manifest.yaml")
	if err := os.WriteFile(path, []byte(changed), 0o644); err != nil {
		t.Fatal(err)
	}
	code, _, stderr := applyConsumer(t, producer, consumer, "--resume", "--answer", "да")
	if code != exitStop {
		t.Fatalf("exit = %d, want stop", code)
	}
	if !strings.Contains(stderr, "манифест несёт 4 шагов, журнал 3") {
		t.Fatalf("stderr = %q, want the fourth-step refusal", stderr)
	}
}

// spec: docs/plans/roles-layout-live-source.md#Г4 — тип шага манифеста
// сверяется с типом шага журнала, а не только число шагов.
func TestResumeRefusesChangedManifestStepType(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("ask", "Продолжить?")),
	})
	consumer := buildConsumer(t)
	if code, _, stderr := applyWithBriefs(t, producer, consumer); code != exitAsk {
		t.Fatalf("exit = %d, want ask: %s", code, stderr)
	}
	changed := manifest("alpha", "stop", nil, step("run", "true"))
	path := filepath.Join(producer, "upgrade", "packages", "alpha", "manifest.yaml")
	if err := os.WriteFile(path, []byte(changed), 0o644); err != nil {
		t.Fatal(err)
	}
	code, _, stderr := applyConsumer(t, producer, consumer, "--resume", "--answer", "да")
	if code != exitStop {
		t.Fatalf("exit = %d, want stop", code)
	}
	if !strings.Contains(stderr, "в журнале типа ask, манифест run") {
		t.Fatalf("stderr = %q, want the step-type refusal", stderr)
	}
}

// spec: docs/plans/roles-layout-live-source.md#Г5 — успех очищает Failed.
func TestSuccessClearsFailed(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil,
			step("run", "if [ -f retry.marker ]; then exit 0; else touch retry.marker; exit 7; fi")),
	})
	consumer := buildConsumer(t)
	if code, _, stderr := applyWithBriefs(t, producer, consumer); code != exitStop {
		t.Fatalf("exit = %d, want stop: %s", code, stderr)
	}
	if code, _, stderr := resumeUntilStop(t, producer, consumer); code != exitOK {
		t.Fatalf("resume exit = %d, stderr = %s", code, stderr)
	}
	journal, err := readJournal(consumer)
	if err != nil || journal == nil {
		t.Fatalf("journal = %#v, err = %v", journal, err)
	}
	if !journal.Finished || journal.Failed != "" {
		t.Fatalf("journal = %#v, want finished without Failed", journal)
	}
}

// spec: docs/plans/roles-layout-live-source.md#Г4 — манифест, не совпавший
// числом шагов с журналом, останавливает resume.
func TestResumeRefusesChangedManifestStepCount(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("ask", "Продолжить?")),
	})
	consumer := buildConsumer(t)
	if code, _, stderr := applyWithBriefs(t, producer, consumer); code != exitAsk {
		t.Fatalf("exit = %d, want ask: %s", code, stderr)
	}
	changed := manifest("alpha", "stop", nil,
		step("ask", "Продолжить?"),
		step("run", "true"))
	path := filepath.Join(producer, "upgrade", "packages", "alpha", "manifest.yaml")
	if err := os.WriteFile(path, []byte(changed), 0o644); err != nil {
		t.Fatal(err)
	}
	code, _, stderr := applyConsumer(t, producer, consumer, "--resume", "--answer", "да")
	if code != exitStop {
		t.Fatalf("exit = %d, want stop", code)
	}
	if !strings.Contains(stderr, "манифест несёт 2 шагов, журнал 1") {
		t.Fatalf("stderr = %q, want the step-count refusal", stderr)
	}
}
