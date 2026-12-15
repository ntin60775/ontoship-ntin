package main

import (
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"syscall"
	"testing"
)

// spec: docs/plans/upgrade-engine.md#Г8 — движок пишет акт upgrade в
// реестр потребителей под flock, акт несёт профиль, активную раскладку и
// результат roles_check; схема consumer-registry/1 не меняется.

func writeRegistryFixture(t *testing.T, producer, consumer string) {
	t.Helper()
	body := fmt.Sprintf(`{
  "schema": "consumer-registry/1",
  "machine": {"hostname": "test"},
  "project": {"name": "ontoship"},
  "updated_at": "2026-12-14T00:00:00Z",
  "consumers": [
    {"name": "demo", "kind": "project", "path": %q, "version": "v0.9.0", "state": "active", "note": "прежняя запись"}
  ],
  "deploy_log": []
}
`, consumer)
	path := filepath.Join(producer, ".agents", "registry.local.json")
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(path, []byte(body), 0o644); err != nil {
		t.Fatal(err)
	}
}

func seedConsumerStamp(t *testing.T, consumer string) {
	t.Helper()
	seedConsumerStampWithLayout(t, consumer, "crisis")
}

func seedConsumerStampWithLayout(t *testing.T, consumer, layout string) {
	t.Helper()
	stamp := validStamp("v0.9.0")
	stamp.Layout = layout
	if err := writeStamp(consumer, stamp); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "add", ".agents/ontoship.json"); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "commit", "-m", "stamp v0.9.0"); err != nil {
		t.Fatal(err)
	}
}

func TestApplyWritesUpgradeActWithLayoutAndRolesCheck(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("run", "printf 'done\\n' >> order.txt")),
	})
	consumer := buildConsumer(t)
	seedConsumerStamp(t, consumer)
	writeRegistryFixture(t, producer, consumer)

	code, stdout, stderr := applyWithBriefs(t, producer, consumer,
		"--profile", "web", "--roles-check", "gaps: none")
	if code != exitOK {
		t.Fatalf("exit = %d, stdout = %s, stderr = %s", code, stdout, stderr)
	}
	var registry consumerRegistry
	if err := readJSON(filepath.Join(producer, ".agents", "registry.local.json"), &registry); err != nil {
		t.Fatal(err)
	}
	if registry.Schema != "consumer-registry/1" {
		t.Fatalf("schema = %q, want consumer-registry/1", registry.Schema)
	}
	if len(registry.DeployLog) != 1 {
		t.Fatalf("deploy_log = %d entries, want one act", len(registry.DeployLog))
	}
	act := registry.DeployLog[0]
	if act.Action != "upgrade" {
		t.Fatalf("action = %q, want upgrade", act.Action)
	}
	if act.Consumer != "demo" || act.From != "v0.9.0" || act.To != "v1.0.0" {
		t.Fatalf("act consumer/from/to = %q/%q/%q", act.Consumer, act.From, act.To)
	}
	if act.Result != "ok" {
		t.Fatalf("result = %q, want ok", act.Result)
	}
	if len(act.Followups) != 1 || act.Followups[0].Kind != "consumer-fresh-session" ||
		act.Followups[0].Owner != "consumer:demo" || act.Followups[0].Done {
		t.Fatalf("followups = %#v", act.Followups)
	}
	if !strings.Contains(act.Followups[0].Note, "профиль web") ||
		!strings.Contains(act.Followups[0].Note, "раскладка crisis") ||
		!strings.Contains(act.Followups[0].Note, "roles_check: gaps: none") {
		t.Fatalf("followup note = %q, want profile, layout and roles_check facts", act.Followups[0].Note)
	}
	if len(registry.Consumers) != 1 || registry.Consumers[0].Version != "v1.0.0" ||
		registry.Consumers[0].State != "active" {
		t.Fatalf("consumer = %#v", registry.Consumers)
	}
	if !strings.Contains(registry.Consumers[0].Note, "профиль web") ||
		!strings.Contains(registry.Consumers[0].Note, "roles_check: gaps: none") {
		t.Fatalf("consumer note = %q", registry.Consumers[0].Note)
	}
	// The lock sidecar is the bundle's named artifact; the act is written under it.
	if _, err := os.Stat(filepath.Join(producer, ".agents", "registry.local.json.lock")); err != nil {
		t.Fatalf("registry lock was not taken: %v", err)
	}
	// Repeating a finished update is a no-op and does not add a second act.
	code, _, stderr = applyConsumer(t, producer, consumer)
	if code != exitOK {
		t.Fatalf("repeat exit = %d, stderr = %s", code, stderr)
	}
	if err := readJSON(filepath.Join(producer, ".agents", "registry.local.json"), &registry); err != nil {
		t.Fatal(err)
	}
	if len(registry.DeployLog) != 1 {
		t.Fatalf("repeat appended acts: %d", len(registry.DeployLog))
	}
}

func TestApplyNamesTheMissingRegistryGap(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("run", `printf 'done\n' >> order.txt`)),
	})
	consumer := buildConsumer(t)
	code, stdout, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, registryMissingGap) {
		t.Fatalf("stdout = %q, want the named registry gap", stdout)
	}
}

func TestApplyNamesTheUnknownConsumerGap(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("run", `printf 'done\n' >> order.txt`)),
	})
	consumer := buildConsumer(t)
	seedConsumerStamp(t, consumer)
	writeRegistryFixture(t, producer, filepath.Join(t.TempDir(), "other"))

	code, stdout, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, registryUnknownConsumerGap) {
		t.Fatalf("stdout = %q, want the named unknown-consumer gap", stdout)
	}
	var registry consumerRegistry
	if err := readJSON(filepath.Join(producer, ".agents", "registry.local.json"), &registry); err != nil {
		t.Fatal(err)
	}
	if len(registry.DeployLog) != 0 {
		t.Fatalf("act written for an unregistered consumer: %#v", registry.DeployLog)
	}
	if registry.Consumers[0].Version != "v0.9.0" {
		t.Fatalf("unregistered consumer moved: %q", registry.Consumers[0].Version)
	}
}

func TestApplyStopsOnUnknownLayoutBeforeCommitAndAct(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("run", `printf 'done\n' >> order.txt`)),
	})
	consumer := buildConsumer(t)
	seedConsumerStampWithLayout(t, consumer, "unknown")
	writeRegistryFixture(t, producer, consumer)

	code, _, stderr := applyWithBriefs(t, producer, consumer,
		"--profile", "web", "--roles-check", "gaps: none")
	if code != exitStop {
		t.Fatalf("exit = %d, want stop; stderr = %s", code, stderr)
	}
	if !strings.Contains(stderr, "layout") {
		t.Fatalf("stderr = %q, want a named layout reason", stderr)
	}
	journal, err := readJournal(consumer)
	if err != nil || journal == nil || journal.Finished {
		t.Fatalf("journal = %#v, err = %v; the run must stay unfinished", journal, err)
	}
	var registry consumerRegistry
	if err := readJSON(filepath.Join(producer, ".agents", "registry.local.json"), &registry); err != nil {
		t.Fatal(err)
	}
	if len(registry.DeployLog) != 0 {
		t.Fatalf("act written with an unknown layout: %#v", registry.DeployLog)
	}
}

func TestAskRefusalWritesFailedAct(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("ask", "Удалить дрейф?")),
	})
	consumer := buildConsumer(t)
	seedConsumerStamp(t, consumer)
	writeRegistryFixture(t, producer, consumer)

	code, _, _ := applyWithBriefs(t, producer, consumer,
		"--profile", "web", "--roles-check", "gaps: none")
	if code != exitAsk {
		t.Fatalf("exit = %d, want ask", code)
	}
	code, _, stderr := applyConsumer(t, producer, consumer, "--resume",
		"--answer", "нет", "--profile", "web", "--roles-check", "gaps: none")
	if code != exitStop {
		t.Fatalf("refusal exit = %d, want stop; stderr = %s", code, stderr)
	}
	var registry consumerRegistry
	if err := readJSON(filepath.Join(producer, ".agents", "registry.local.json"), &registry); err != nil {
		t.Fatal(err)
	}
	if len(registry.DeployLog) != 1 || registry.DeployLog[0].Result != "failed" ||
		registry.DeployLog[0].Action != "upgrade" {
		t.Fatalf("deploy_log = %#v, want one failed upgrade act", registry.DeployLog)
	}
	if registry.Consumers[0].Version != "v0.9.0" {
		t.Fatalf("refusal moved the consumer version: %q", registry.Consumers[0].Version)
	}
}

func TestRegistryLockHoldsExclusiveFlock(t *testing.T) {
	path := filepath.Join(t.TempDir(), ".agents", "registry.local.json")
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		t.Fatal(err)
	}
	lock, err := lockRegistry(path)
	if err != nil {
		t.Fatal(err)
	}
	other, err := os.OpenFile(path+".lock", os.O_RDWR, 0o644)
	if err != nil {
		t.Fatal(err)
	}
	defer other.Close()
	if err := syscall.Flock(int(other.Fd()), syscall.LOCK_EX|syscall.LOCK_NB); err == nil {
		t.Fatal("the registry lock is not exclusive")
	} else if !errors.Is(err, syscall.EWOULDBLOCK) {
		t.Fatalf("second flock = %v, want EWOULDBLOCK", err)
	}
	unlockRegistry(lock)
	if err := syscall.Flock(int(other.Fd()), syscall.LOCK_EX|syscall.LOCK_NB); err != nil {
		t.Fatalf("the registry lock stayed held after unlock: %v", err)
	}
	syscall.Flock(int(other.Fd()), syscall.LOCK_UN)
}

func TestApplyStopsWithoutActFactsAndKeepsTheRunUnfinished(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "v1.0.0", "stop", nil,
			step("run", "printf 'done\\n' >> order.txt")),
	})
	consumer := buildConsumer(t)
	seedConsumerStamp(t, consumer)
	writeRegistryFixture(t, producer, consumer)

	code, _, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want stop; stderr = %s", code, stderr)
	}
	if !strings.Contains(stderr, "не передан профиль") ||
		!strings.Contains(stderr, "roles-check") {
		t.Fatalf("stderr = %q, want a named missing act fact", stderr)
	}
	journal, err := readJournal(consumer)
	if err != nil || journal == nil || journal.Finished {
		t.Fatalf("journal = %#v, err = %v; the run must stay unfinished", journal, err)
	}
	var registry consumerRegistry
	if err := readJSON(filepath.Join(producer, ".agents", "registry.local.json"), &registry); err != nil {
		t.Fatal(err)
	}
	if len(registry.DeployLog) != 0 {
		t.Fatalf("act written without facts: %#v", registry.DeployLog)
	}
	code, _, stderr = applyConsumer(t, producer, consumer, "--resume",
		"--profile", "web", "--roles-check", "gaps: none")
	if code != exitOK {
		t.Fatalf("resume with facts exit = %d, stderr = %s", code, stderr)
	}
	if err := readJSON(filepath.Join(producer, ".agents", "registry.local.json"), &registry); err != nil {
		t.Fatal(err)
	}
	if len(registry.DeployLog) != 1 {
		t.Fatalf("act after resume = %d, want one", len(registry.DeployLog))
	}
}
