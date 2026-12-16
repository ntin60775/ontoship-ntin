package main

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// spec: docs/plans/upgrade-engine.md#Г4 — verify сверяет печать, реестр и
// дерево, проверяет evidence-пути, а verify --release красный на записи без
// пакетов, на теге без записи и на записи без тега.

// tagProducer commits the producer tree and puts the named tags on it.
func tagProducer(t *testing.T, root string, tags ...string) {
	t.Helper()
	for key, value := range map[string]string{
		"user.email": "test@example.com",
		"user.name":  "test",
	} {
		if _, err := git(root, "config", key, value); err != nil {
			t.Fatal(err)
		}
	}
	if _, err := git(root, "add", "-A"); err != nil {
		t.Fatal(err)
	}
	if _, err := git(root, "commit", "-m", "producer"); err != nil {
		t.Fatal(err)
	}
	for _, tag := range tags {
		if _, err := git(root, "tag", tag); err != nil {
			t.Fatal(err)
		}
	}
}

func TestVerifyReleaseGreenOnRecordWithPackages(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	tagProducer(t, producer, "v1.0.0")
	consumer := buildConsumer(t)

	code, stdout, stderr := runEngine(t, producer,
		"verify", "--release", "--consumer", consumer)
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, "verify: ok") {
		t.Fatalf("stdout = %q", stdout)
	}
}

func TestVerifyReleaseRedOnRecordWithoutPackages(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", nil, ""))
	producer := buildProducer(t, ledger, map[string]string{})
	tagProducer(t, producer, "v1.0.0")
	consumer := buildConsumer(t)

	code, _, stderr := runEngine(t, producer,
		"verify", "--release", "--consumer", consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "reason обязателен при пустом packages") {
		t.Fatalf("stderr = %q", stderr)
	}
}

func TestVerifyReleaseRedOnRecordWithoutTag(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	consumer := buildConsumer(t)

	code, _, stderr := runEngine(t, producer,
		"verify", "--release", "--consumer", consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "запись v1.0.0: тега v1.0.0 нет в git") {
		t.Fatalf("stderr = %q, want the named missing tag", stderr)
	}
}

func TestVerifyReleaseRedOnTagWithoutRecord(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	tagProducer(t, producer, "v1.0.0", "v1.1.0")
	consumer := buildConsumer(t)

	code, _, stderr := runEngine(t, producer,
		"verify", "--release", "--consumer", consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "дыра: тег v1.1.0") {
		t.Fatalf("stderr = %q, want the named hole", stderr)
	}
}

// spec: docs/plans/plan-format.md#Г4 — один id — одна запись: каталог
// пакета в двух записях — красный verify --release с названным повтором id.
func TestVerifyReleaseRedOnDuplicatePackage(t *testing.T) {
	ledger := ledgerOf("v1.0.0",
		record("v1.0.0", []string{"alpha"}, ""),
		record("v1.1.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	tagProducer(t, producer, "v1.0.0", "v1.1.0")
	consumer := buildConsumer(t)

	code, stdout, stderr := runEngine(t, producer,
		"verify", "--release", "--consumer", consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d (stdout %q, stderr %q)",
			code, exitStop, stdout, stderr)
	}
	if !strings.Contains(stderr, "пакет alpha объявлен в двух записях") {
		t.Fatalf("stderr = %q, want the repeated package id", stderr)
	}
}

// spec: docs/plans/plan-format.md#Г4 — один id — одна запись: повтор id
// внутри одной записи реестра — красный verify --release с названным id.
func TestVerifyReleaseRedOnDuplicatePackageInOneRecord(t *testing.T) {
	ledger := ledgerOf("v1.0.0",
		record("v1.0.0", []string{"alpha", "alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	tagProducer(t, producer, "v1.0.0")
	consumer := buildConsumer(t)

	code, stdout, stderr := runEngine(t, producer,
		"verify", "--release", "--consumer", consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d (stdout %q, stderr %q)",
			code, exitStop, stdout, stderr)
	}
	if !strings.Contains(stderr, "пакет alpha объявлен дважды в записи v1.0.0") {
		t.Fatalf("stderr = %q, want the repeated package id in one record", stderr)
	}
}

func TestVerifyReleaseRedOnOrphanPackage(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
		"beta":  manifest("beta", "stop", nil, step("run", "true")),
	})
	tagProducer(t, producer, "v1.0.0")
	consumer := buildConsumer(t)

	code, _, stderr := runEngine(t, producer,
		"verify", "--release", "--consumer", consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "пакет-сирота: beta") {
		t.Fatalf("stderr = %q", stderr)
	}
}

func TestVerifyPackageChecksEvidencePath(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	if err := os.Remove(filepath.Join(producer, "upgrade", "evidence.txt")); err != nil {
		t.Fatal(err)
	}
	consumer := buildConsumer(t)
	code, _, stderr := runEngine(t, producer,
		"verify", "--package", "alpha", "--consumer", consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "evidence не найден") {
		t.Fatalf("stderr = %q", stderr)
	}
}

func TestVerifyWithoutStampIsNotAStop(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	consumer := buildConsumer(t)
	code, stdout, stderr := runEngine(t, producer,
		"verify", "--consumer", consumer)
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, "печати нет") {
		t.Fatalf("stdout = %q", stdout)
	}
}

func TestVerifyStopsOnStampOutsideLedger(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	consumer := buildConsumer(t)
	if err := writeStamp(consumer, validStamp("v1.5.0")); err != nil {
		t.Fatal(err)
	}
	code, _, stderr := runEngine(t, producer, "verify", "--consumer", consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "расхождение печати и реестра версий") {
		t.Fatalf("stderr = %q", stderr)
	}
}

// spec: docs/plans/upgrade-engine.md#Г5 — версия печати ниже base — «старше
// базы», состояние по предикатам, не стоп.
func TestVerifyNamesAStampOlderThanBase(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	consumer := buildConsumer(t)
	if err := writeStamp(consumer, validStamp("v0.9.0")); err != nil {
		t.Fatal(err)
	}
	code, stdout, stderr := runEngine(t, producer, "verify", "--consumer", consumer)
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, "старше базы") {
		t.Fatalf("stdout = %q", stdout)
	}
}

// spec: docs/plans/upgrade-engine.md#Г5 — dev-описание нетегированного
// чекаута (vX.Y.Z-N-gsha) ниже base — «старше базы», состояние по
// предикатам, не стоп: печать dev-пина не ломает потребителя.
func TestVerifyTreatsDevDescriptionAsOlderThanBase(t *testing.T) {
	ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	consumer := buildConsumer(t)
	if err := writeStamp(consumer, validStamp("v0.8.0-131-g46d4b7c")); err != nil {
		t.Fatal(err)
	}
	code, stdout, stderr := runEngine(t, producer, "verify", "--consumer", consumer)
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, "v0.8.0-131-g46d4b7c старше базы") {
		t.Fatalf("stdout = %q", stdout)
	}
}
