package main

import (
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"testing"
)

// spec: docs/plans/upgrade-package-kinds.md#Г3 — гейт выпуска проверяет
// изменение поставляемой поверхности после последнего выпущенного тега:
// запись версии выше тега должна быть тем же или потомком каждого коммита
// изменения поверхности; порядок по графу коммитов, не по датам.

// surfaceFixture builds a producer with the alpha package and the v1.0.0
// record, commits it and tags v1.0.0.
func surfaceFixture(t *testing.T, ledger string) string {
	t.Helper()
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
	})
	tagProducer(t, producer, "v1.0.0")
	return producer
}

// commitProducerFile writes a file, commits the whole producer tree and
// returns the new commit.
func commitProducerFile(t *testing.T, root, relative, content, message string) string {
	t.Helper()
	path := filepath.Join(root, relative)
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(path, []byte(content), 0o644); err != nil {
		t.Fatal(err)
	}
	if _, err := git(root, "add", "-A"); err != nil {
		t.Fatal(err)
	}
	if _, err := git(root, "commit", "-m", message); err != nil {
		t.Fatal(err)
	}
	out, err := git(root, "rev-parse", "HEAD")
	if err != nil {
		t.Fatal(err)
	}
	return strings.TrimSpace(out)
}

// commitProducerFileAt is commitProducerFile with both git dates set, so a
// test can tell the commit graph order from the date order.
func commitProducerFileAt(t *testing.T, root, relative, content, message, date string) string {
	t.Helper()
	path := filepath.Join(root, relative)
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(path, []byte(content), 0o644); err != nil {
		t.Fatal(err)
	}
	if _, err := git(root, "add", "-A"); err != nil {
		t.Fatal(err)
	}
	cmd := exec.Command("git", "-C", root, "commit", "-m", message)
	cmd.Env = append(os.Environ(),
		"GIT_AUTHOR_DATE="+date, "GIT_COMMITTER_DATE="+date)
	if out, err := cmd.CombinedOutput(); err != nil {
		t.Fatalf("git commit: %v: %s", err, out)
	}
	out, err := git(root, "rev-parse", "HEAD")
	if err != nil {
		t.Fatal(err)
	}
	return strings.TrimSpace(out)
}

func tagProducerCommit(t *testing.T, root, tag string) {
	t.Helper()
	if _, err := git(root, "tag", tag); err != nil {
		t.Fatal(err)
	}
}

func currentProducerBranch(t *testing.T, root string) string {
	t.Helper()
	out, err := git(root, "rev-parse", "--abbrev-ref", "HEAD")
	if err != nil {
		t.Fatal(err)
	}
	return strings.TrimSpace(out)
}

// spec: docs/plans/upgrade-package-kinds.md#Г3 — каждый путь поставляемой
// поверхности после тега без записи версии — красный гейт с названной
// причиной поверхности.
func TestSurfaceGateRedOnSurfaceChangeWithoutRecord(t *testing.T) {
	paths := []string{
		"skills/demo/NEW.md",
		"skills/demo/скилл.md",
		"plugins/dsh-ontoship/new.ts",
		"scripts/install.sh",
		"upgrade/engine/new.go",
		"upgrade/packages/alpha/new.txt",
		"upgrade/stamp.schema.json",
		"tools/planformat/new.go",
	}
	for _, relative := range paths {
		t.Run(relative, func(t *testing.T) {
			ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
			producer := surfaceFixture(t, ledger)
			commitProducerFile(t, producer, relative, "changed\n", "surface")
			consumer := buildConsumer(t)

			code, _, stderr := runEngine(t, producer,
				"verify", "--release", "--consumer", consumer)
			if code != exitStop {
				t.Fatalf("exit = %d, want %d; stderr = %q", code, exitStop, stderr)
			}
			if !strings.Contains(stderr, "поставляемая поверхность") ||
				!strings.Contains(stderr, "записи версии выше") {
				t.Fatalf("stderr = %q, want the named surface reason", stderr)
			}
		})
	}
}

// spec: docs/plans/upgrade-package-kinds.md#Г3 — тесты, фикстуры,
// документация, тикеты и AGENTS.md записи не требуют.
func TestSurfaceGateIgnoresTestsFixturesAndDocs(t *testing.T) {
	paths := []string{
		"upgrade/engine/note_test.go",
		"upgrade/engine/testdata/note.txt",
		"tools/planformat/test/note.txt",
		"skills/demo/test/note.txt",
		"docs/plans/note.md",
		"tests/test_note.py",
		"tickets/note.md",
		"AGENTS.md",
	}
	for _, relative := range paths {
		t.Run(relative, func(t *testing.T) {
			ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
			producer := surfaceFixture(t, ledger)
			commitProducerFile(t, producer, relative, "changed\n", "not surface")
			consumer := buildConsumer(t)

			code, stdout, stderr := runEngine(t, producer,
				"verify", "--release", "--consumer", consumer)
			if code != exitOK {
				t.Fatalf("exit = %d, stderr = %q", code, stderr)
			}
			if !strings.Contains(stdout, "verify: ok") {
				t.Fatalf("stdout = %q", stdout)
			}
		})
	}
}

// spec: docs/plans/upgrade-package-kinds.md#Г3 — запись старше изменения
// поверхности: тег стоит на коммите записи, а поверхность изменена после
// него — красный гейт; запись, закоммиченная после изменения, — зелёный.
func TestSurfaceGateRecordOrder(t *testing.T) {
	baseLedger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	newLedger := ledgerOf("v1.0.0",
		record("v1.0.0", []string{"alpha"}, ""),
		record("v1.1.0", nil, "новая поверхность"))

	t.Run("запись раньше изменения — красный", func(t *testing.T) {
		producer := surfaceFixture(t, baseLedger)
		commitProducerFile(t, producer, "upgrade/ledger.yaml", newLedger, "запись v1.1.0")
		tagProducerCommit(t, producer, "v1.1.0")
		commitProducerFile(t, producer, "skills/demo/SKILL.md", "# changed\n", "surface")
		consumer := buildConsumer(t)

		code, _, stderr := runEngine(t, producer,
			"verify", "--release", "--consumer", consumer)
		if code != exitStop {
			t.Fatalf("exit = %d, want %d; stderr = %q", code, exitStop, stderr)
		}
		if !strings.Contains(stderr, "поставляемая поверхность изменена после тега v1.1.0") {
			t.Fatalf("stderr = %q, want the named surface reason", stderr)
		}
	})

	t.Run("запись старше изменения без тега — не потомок", func(t *testing.T) {
		producer := surfaceFixture(t, baseLedger)
		commitProducerFile(t, producer, "upgrade/ledger.yaml", newLedger, "запись v1.1.0")
		commitProducerFile(t, producer, "skills/demo/SKILL.md", "# changed\n", "surface")
		consumer := buildConsumer(t)

		code, _, stderr := runEngine(t, producer,
			"verify", "--release", "--consumer", consumer)
		if code != exitStop {
			t.Fatalf("exit = %d, want %d; stderr = %q", code, exitStop, stderr)
		}
		if !strings.Contains(stderr, "не потомок изменения поставляемой поверхности") {
			t.Fatalf("stderr = %q, want the graph reason", stderr)
		}
	})

	t.Run("запись после изменения — зелёный", func(t *testing.T) {
		producer := surfaceFixture(t, baseLedger)
		commitProducerFile(t, producer, "skills/demo/SKILL.md", "# changed\n", "surface")
		commitProducerFile(t, producer, "upgrade/ledger.yaml", newLedger, "запись v1.1.0")
		tagProducerCommit(t, producer, "v1.1.0")
		consumer := buildConsumer(t)

		code, stdout, stderr := runEngine(t, producer,
			"verify", "--release", "--consumer", consumer)
		if code != exitOK {
			t.Fatalf("exit = %d, stderr = %q", code, stderr)
		}
		if !strings.Contains(stdout, "verify: ok") {
			t.Fatalf("stdout = %q", stdout)
		}
	})

	t.Run("даты обратные графу — красный", func(t *testing.T) {
		producer := surfaceFixture(t, baseLedger)
		commitProducerFileAt(t, producer, "upgrade/ledger.yaml", newLedger,
			"запись v1.1.0", "2026-01-02T00:00:00+0000")
		tagProducerCommit(t, producer, "v1.1.0")
		commitProducerFileAt(t, producer, "skills/demo/SKILL.md", "# changed\n",
			"surface", "2025-01-01T00:00:00+0000")
		consumer := buildConsumer(t)

		code, _, stderr := runEngine(t, producer,
			"verify", "--release", "--consumer", consumer)
		if code != exitStop {
			t.Fatalf("exit = %d, want %d; stderr = %q", code, exitStop, stderr)
		}
		if !strings.Contains(stderr, "поставляемая поверхность изменена после тега v1.1.0") {
			t.Fatalf("stderr = %q, want the grap-based surface reason", stderr)
		}
	})

	t.Run("поздняя перезапись строки версии — запись та же", func(t *testing.T) {
		producer := surfaceFixture(t, baseLedger)
		commitProducerFile(t, producer, "upgrade/ledger.yaml", newLedger, "запись v1.1.0")
		commitProducerFile(t, producer, "skills/demo/SKILL.md", "# changed\n", "surface")
		quoted := strings.Replace(newLedger,
			"- version: v1.1.0", "- version: \"v1.1.0\"", 1)
		commitProducerFile(t, producer, "upgrade/ledger.yaml", quoted,
			"переписать строку версии")
		consumer := buildConsumer(t)

		code, _, stderr := runEngine(t, producer,
			"verify", "--release", "--consumer", consumer)
		if code != exitStop {
			t.Fatalf("exit = %d, want %d; stderr = %q", code, exitStop, stderr)
		}
		if !strings.Contains(stderr, "не потомок изменения поставляемой поверхности") {
			t.Fatalf("stderr = %q, want the original record commit", stderr)
		}
	})

	t.Run("запись-потомок при непустом диапазоне — зелёный", func(t *testing.T) {
		producer := surfaceFixture(t, baseLedger)
		commitProducerFile(t, producer, "skills/demo/SKILL.md", "# changed\n", "surface")
		commitProducerFile(t, producer, "upgrade/ledger.yaml", newLedger, "запись v1.1.0")
		mainBranch := currentProducerBranch(t, producer)
		if _, err := git(producer, "checkout", "-b", "tag-side"); err != nil {
			t.Fatal(err)
		}
		commitProducerFile(t, producer, "docs/note.md", "side\n", "side")
		tagProducerCommit(t, producer, "v1.1.0")
		if _, err := git(producer, "checkout", mainBranch); err != nil {
			t.Fatal(err)
		}
		consumer := buildConsumer(t)

		code, stdout, stderr := runEngine(t, producer,
			"verify", "--release", "--consumer", consumer)
		if code != exitOK {
			t.Fatalf("exit = %d, stderr = %q", code, stderr)
		}
		if !strings.Contains(stdout, "verify: ok") {
			t.Fatalf("stdout = %q", stdout)
		}
	})
}

// spec: docs/plans/upgrade-package-kinds.md#Г3 — слияние с боковой веткой:
// поверхность, пришедшая с боковой ветки после тега записи, остаётся
// изменением поверхности; запись после слияния — зелёный.
func TestSurfaceGateMergeWithSideBranch(t *testing.T) {
	baseLedger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
	newLedger := ledgerOf("v1.0.0",
		record("v1.0.0", []string{"alpha"}, ""),
		record("v1.1.0", nil, "новая поверхность"))

	t.Run("запись до слияния — красный", func(t *testing.T) {
		producer := surfaceFixture(t, baseLedger)
		mainBranch := currentProducerBranch(t, producer)
		commitProducerFile(t, producer, "upgrade/ledger.yaml", newLedger, "запись v1.1.0")
		tagProducerCommit(t, producer, "v1.1.0")
		if _, err := git(producer, "checkout", "-b", "side"); err != nil {
			t.Fatal(err)
		}
		commitProducerFile(t, producer, "skills/demo/SIDE.md", "# side\n", "surface")
		if _, err := git(producer, "checkout", mainBranch); err != nil {
			t.Fatal(err)
		}
		if _, err := git(producer, "merge", "--no-ff", "side", "-m", "merge side"); err != nil {
			t.Fatal(err)
		}
		consumer := buildConsumer(t)

		code, _, stderr := runEngine(t, producer,
			"verify", "--release", "--consumer", consumer)
		if code != exitStop {
			t.Fatalf("exit = %d, want %d; stderr = %q", code, exitStop, stderr)
		}
		if !strings.Contains(stderr, "поставляемая поверхность изменена после тега v1.1.0") {
			t.Fatalf("stderr = %q, want the named surface reason", stderr)
		}
	})

	t.Run("правка поверхности в merge-коммите — красный", func(t *testing.T) {
		producer := surfaceFixture(t, baseLedger)
		mainBranch := currentProducerBranch(t, producer)
		if _, err := git(producer, "checkout", "-b", "side"); err != nil {
			t.Fatal(err)
		}
		commitProducerFile(t, producer, "docs/side.md", "side\n", "docs side")
		if _, err := git(producer, "checkout", mainBranch); err != nil {
			t.Fatal(err)
		}
		commitProducerFile(t, producer, "upgrade/ledger.yaml", newLedger, "запись v1.1.0")
		tagProducerCommit(t, producer, "v1.1.0")
		if _, err := git(producer, "merge", "--no-commit", "--no-ff", "side"); err != nil {
			t.Fatal(err)
		}
		commitProducerFile(t, producer, "skills/demo/MERGE.md", "# merge edit\n",
			"merge with surface edit")
		consumer := buildConsumer(t)

		code, _, stderr := runEngine(t, producer,
			"verify", "--release", "--consumer", consumer)
		if code != exitStop {
			t.Fatalf("exit = %d, want %d; stderr = %q", code, exitStop, stderr)
		}
		if !strings.Contains(stderr, "поставляемая поверхность изменена после тега v1.1.0") {
			t.Fatalf("stderr = %q, want the merge surface change", stderr)
		}
	})

	t.Run("запись в merge-коммите — найдена", func(t *testing.T) {
		producer := surfaceFixture(t, baseLedger)
		mainBranch := currentProducerBranch(t, producer)
		if _, err := git(producer, "checkout", "-b", "side"); err != nil {
			t.Fatal(err)
		}
		commitProducerFile(t, producer, "skills/demo/SIDE.md", "# side\n", "surface")
		if _, err := git(producer, "checkout", mainBranch); err != nil {
			t.Fatal(err)
		}
		if _, err := git(producer, "merge", "--no-commit", "--no-ff", "side"); err != nil {
			t.Fatal(err)
		}
		commitProducerFile(t, producer, "upgrade/ledger.yaml", newLedger,
			"запись v1.1.0 в merge")
		consumer := buildConsumer(t)

		code, _, stderr := runEngine(t, producer,
			"verify", "--release", "--consumer", consumer)
		if code != exitStop {
			t.Fatalf("exit = %d, want %d; stderr = %q", code, exitStop, stderr)
		}
		if !strings.Contains(stderr, "запись v1.1.0: тега v1.1.0 нет в git") {
			t.Fatalf("stderr = %q, want only the missing tag problem", stderr)
		}
		if strings.Contains(stderr, "не найден в истории HEAD") ||
			strings.Contains(stderr, "не потомок изменения поставляемой поверхности") {
			t.Fatalf("stderr = %q, the record of the merge commit was not found", stderr)
		}
	})

	t.Run("запись после слияния — зелёный", func(t *testing.T) {
		producer := surfaceFixture(t, baseLedger)
		mainBranch := currentProducerBranch(t, producer)
		if _, err := git(producer, "checkout", "-b", "side"); err != nil {
			t.Fatal(err)
		}
		commitProducerFile(t, producer, "skills/demo/SIDE.md", "# side\n", "surface")
		if _, err := git(producer, "checkout", mainBranch); err != nil {
			t.Fatal(err)
		}
		if _, err := git(producer, "merge", "--no-ff", "side", "-m", "merge side"); err != nil {
			t.Fatal(err)
		}
		commitProducerFile(t, producer, "upgrade/ledger.yaml", newLedger, "запись v1.1.0")
		tagProducerCommit(t, producer, "v1.1.0")
		consumer := buildConsumer(t)

		code, stdout, stderr := runEngine(t, producer,
			"verify", "--release", "--consumer", consumer)
		if code != exitOK {
			t.Fatalf("exit = %d, stderr = %q", code, stderr)
		}
		if !strings.Contains(stdout, "verify: ok") {
			t.Fatalf("stdout = %q", stdout)
		}
	})
}

// spec: docs/plans/upgrade-package-kinds.md#Г3 — если записи реестра или
// теги есть, но ни один тег не достижим из HEAD, гейт останавливается с
// названной причиной; пустой реестр без тегов проверку пропускает.
func TestSurfaceGateTagOutsideHeadAndEmptyLedger(t *testing.T) {
	t.Run("тег вне истории HEAD — стоп", func(t *testing.T) {
		ledger := ledgerOf("v1.0.0", record("v1.0.0", []string{"alpha"}, ""))
		producer := buildProducer(t, ledger, map[string]string{
			"alpha": manifest("alpha", "stop", nil, step("run", "true")),
		})
		tagProducer(t, producer)
		mainBranch := currentProducerBranch(t, producer)
		if _, err := git(producer, "checkout", "-b", "other"); err != nil {
			t.Fatal(err)
		}
		commitProducerFile(t, producer, "skills/demo/OTHER.md", "# other\n", "other")
		tagProducerCommit(t, producer, "v1.0.0")
		if _, err := git(producer, "checkout", mainBranch); err != nil {
			t.Fatal(err)
		}
		consumer := buildConsumer(t)

		code, _, stderr := runEngine(t, producer,
			"verify", "--release", "--consumer", consumer)
		if code != exitStop {
			t.Fatalf("exit = %d, want %d; stderr = %q", code, exitStop, stderr)
		}
		if !strings.Contains(stderr, "ни один выпущенный тег не достижим из HEAD") {
			t.Fatalf("stderr = %q, want the named unreachable tag", stderr)
		}
	})

	t.Run("пустой реестр с тегом вне HEAD — стоп", func(t *testing.T) {
		producer := buildProducer(t, ledgerOf("v1.0.0"), nil)
		tagProducer(t, producer)
		mainBranch := currentProducerBranch(t, producer)
		if _, err := git(producer, "checkout", "-b", "other"); err != nil {
			t.Fatal(err)
		}
		commitProducerFile(t, producer, "skills/demo/OTHER.md", "# other\n", "other")
		tagProducerCommit(t, producer, "v1.0.0")
		if _, err := git(producer, "checkout", mainBranch); err != nil {
			t.Fatal(err)
		}
		consumer := buildConsumer(t)

		code, _, stderr := runEngine(t, producer,
			"verify", "--release", "--consumer", consumer)
		if code != exitStop {
			t.Fatalf("exit = %d, want %d; stderr = %q", code, exitStop, stderr)
		}
		if !strings.Contains(stderr, "ни один выпущенный тег не достижим из HEAD") {
			t.Fatalf("stderr = %q, want the named unreachable tag", stderr)
		}
	})

	t.Run("пустой реестр без тегов — зелёный", func(t *testing.T) {
		producer := buildProducer(t, ledgerOf("v1.0.0"), nil)
		tagProducer(t, producer)
		consumer := buildConsumer(t)

		code, stdout, stderr := runEngine(t, producer,
			"verify", "--release", "--consumer", consumer)
		if code != exitOK {
			t.Fatalf("exit = %d, stderr = %q", code, stderr)
		}
		if !strings.Contains(stdout, "verify: ok") {
			t.Fatalf("stdout = %q", stdout)
		}
	})
}
