package main

import (
	"path/filepath"
	"reflect"
	"strings"
	"testing"
)

// spec: docs/plans/plan-format.md#Г5 — отбор пакетов по версии потребителя:
// известная версия берёт записи новее неё, dev-описание сравнивается по
// SemVer-части; unknown, sha, отсутствие печати и версия ниже base — все
// пакеты; запись с packages: [] шагов не даёт.

func selectionFixture(t *testing.T) (string, *Ledger) {
	t.Helper()
	ledger := ledgerOf("v1.0.0",
		record("v1.0.0", []string{"alpha"}, ""),
		record("v1.1.0", []string{"beta"}, ""),
		record("v1.1.5", []string{}, "выпуск без перехода"),
		record("v1.2.0", []string{"gamma"}, ""),
	)
	producer := buildProducer(t, ledger, map[string]string{
		"alpha": manifest("alpha", "stop", nil, step("run", "true")),
		"beta":  manifest("beta", "stop", nil, step("run", "true")),
		"gamma": manifest("gamma", "stop", nil, step("run", "true")),
	})
	return producer, mustLedger(t, producer)
}

func verdictsFromPlan(plan planReport) map[string]string {
	verdicts := map[string]string{}
	for _, step := range plan.Steps {
		if step.Package == supplyPackage {
			continue
		}
		if step.Kind == "step" {
			verdicts[step.Package] = "applicable"
			continue
		}
		verdicts[step.Package] = step.Kind
	}
	return verdicts
}

func verdictsFromStatus(status statusReport) map[string]string {
	verdicts := map[string]string{}
	for _, pkg := range status.Packages {
		verdicts[pkg.ID] = pkg.Verdict
	}
	return verdicts
}

func TestPackageSelectionByConsumerVersion(t *testing.T) {
	producer, ledger := selectionFixture(t)
	if len(ledger.Versions) != 4 || len(ledger.Versions[2].Packages) != 0 {
		t.Fatalf("fixture lost the empty record: %#v", ledger.Versions)
	}
	cases := []struct {
		name  string
		stamp string
		want  map[string]string
	}{
		{
			name:  "v1.0.0",
			stamp: "v1.0.0",
			want: map[string]string{
				"alpha": "skip", "beta": "applicable", "gamma": "applicable",
			},
		},
		{
			name:  "v1.1.0",
			stamp: "v1.1.0",
			want: map[string]string{
				"alpha": "skip", "beta": "skip", "gamma": "applicable",
			},
		},
		{
			name:  "запись с пустым packages",
			stamp: "v1.1.5",
			want: map[string]string{
				"alpha": "skip", "beta": "skip", "gamma": "applicable",
			},
		},
		{
			name:  "dev-описание",
			stamp: "v1.1.0-3-gabcdef0",
			want: map[string]string{
				"alpha": "skip", "beta": "skip", "gamma": "applicable",
			},
		},
		{
			name:  "unknown",
			stamp: "unknown",
			want: map[string]string{
				"alpha": "applicable", "beta": "applicable", "gamma": "applicable",
			},
		},
		{
			name:  "sha",
			stamp: "abcdef1",
			want: map[string]string{
				"alpha": "applicable", "beta": "applicable", "gamma": "applicable",
			},
		},
		{
			name:  "без печати",
			stamp: "",
			want: map[string]string{
				"alpha": "applicable", "beta": "applicable", "gamma": "applicable",
			},
		},
		{
			name:  "ниже base",
			stamp: "v0.9.0",
			want: map[string]string{
				"alpha": "applicable", "beta": "applicable", "gamma": "applicable",
			},
		},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			consumer := buildConsumer(t)
			if tc.stamp != "" {
				if err := writeStamp(consumer, validStamp(tc.stamp)); err != nil {
					t.Fatal(err)
				}
			}
			plan, err := buildPlan(producer, consumer, ledger)
			if err != nil {
				t.Fatal(err)
			}
			if got := verdictsFromPlan(plan); !reflect.DeepEqual(got, tc.want) {
				t.Fatalf("plan verdicts = %#v, want %#v", got, tc.want)
			}
			status, err := buildStatus(producer, consumer)
			if err != nil {
				t.Fatal(err)
			}
			if got := verdictsFromStatus(status); !reflect.DeepEqual(got, tc.want) {
				t.Fatalf("status verdicts = %#v, want %#v", got, tc.want)
			}
			// A passed package is named by the plan and the status, not only
			// dropped: the caller must see why it does not run.
			for _, pkg := range status.Packages {
				if pkg.Verdict == "skip" && !strings.Contains(pkg.Reason, "пройден") {
					t.Fatalf("пакет %s: причина пропуска без «пройден»: %q", pkg.ID, pkg.Reason)
				}
			}
			for _, step := range plan.Steps {
				if step.Package != supplyPackage && step.Kind == "skip" &&
					!strings.Contains(step.Reason, "пройден") {
					t.Fatalf("план: пропуск %s без «пройден»: %q", step.Package, step.Reason)
				}
			}
		})
	}
}

// spec: docs/plans/plan-format.md#Г5 — пройденный пакет не повторяется:
// plan и status называют его пройденным, apply его шагов не исполняет.
func TestPassedPackageIsNamedAndNotRepeated(t *testing.T) {
	ledger := ledgerOf("v1.0.0",
		record("v1.0.0", []string{"kb-dry-contract"}, ""),
		record("v1.1.0", []string{"fresh"}, ""),
	)
	producer := buildProducer(t, ledger, map[string]string{
		"kb-dry-contract": manifest("kb-dry-contract", "stop", nil,
			step("run", "printf 'old\\n' > old.txt")),
		"fresh": manifest("fresh", "stop", nil,
			step("run", "printf 'fresh\\n' > fresh.txt")),
	})
	consumer := buildConsumer(t)
	if err := writeStamp(consumer, validStamp("v1.0.0")); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "add", "-A"); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "commit", "-m", "печать v1.0.0"); err != nil {
		t.Fatal(err)
	}

	status, err := buildStatus(producer, consumer)
	if err != nil {
		t.Fatal(err)
	}
	for _, pkg := range status.Packages {
		switch pkg.ID {
		case "kb-dry-contract":
			if pkg.Verdict != "skip" || !strings.Contains(pkg.Reason, "пройден") {
				t.Fatalf("status: %s = %q, %q", pkg.ID, pkg.Verdict, pkg.Reason)
			}
		case "fresh":
			if pkg.Verdict != "applicable" {
				t.Fatalf("status: %s = %q", pkg.ID, pkg.Verdict)
			}
		}
	}
	plan, err := buildPlan(producer, consumer, mustLedger(t, producer))
	if err != nil {
		t.Fatal(err)
	}
	passedLine, freshStep := false, false
	for _, step := range plan.Steps {
		if step.Package == "kb-dry-contract" {
			if step.Kind == "step" {
				t.Fatalf("plan несёт шаг пройденного пакета: %#v", step)
			}
			if step.Kind == "skip" && strings.Contains(step.Reason, "пройден") {
				passedLine = true
			}
		}
		if step.Package == "fresh" && step.Kind == "step" {
			freshStep = true
		}
	}
	if !passedLine || !freshStep {
		t.Fatalf("plan = %#v, want the passed line and the fresh step", plan.Steps)
	}

	code, stdout, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitOK {
		t.Fatalf("exit = %d, stdout = %s, stderr = %s", code, stdout, stderr)
	}
	if _, ok := readFile(t, consumer, "old.txt"); ok {
		t.Fatal("пройденный пакет исполнил шаг повторно")
	}
	if _, ok := readFile(t, consumer, "fresh.txt"); !ok {
		t.Fatal("новый пакет не исполнился")
	}
	stamp, err := readStamp(consumer)
	if err != nil || stamp == nil {
		t.Fatalf("stamp = %#v, err = %v", stamp, err)
	}
	if strings.Join(stamp.Packages, ",") != "fresh" {
		t.Fatalf("stamp packages = %#v, want only fresh", stamp.Packages)
	}
}

// spec: docs/plans/plan-format.md#Г5 — ветка неизвестной версии получает все
// пакеты: старый kb-dry-contract на новом формате останавливает прогон
// названной причиной шага check, тихого skip нет; --abort возвращает к BASE0.
func TestUnknownVersionOldPackageStopsOnNewFormat(t *testing.T) {
	producer := probeProducer(t, "kb-dry-contract")
	consumer := buildProbe(t)
	replaceInFile(t, filepath.Join(consumer, "docs", "plans", "legacy-unit.md"),
		"## Готово", "## Критерии готовности")
	if err := writeStamp(consumer, validStamp("unknown")); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "add", "-A"); err != nil {
		t.Fatal(err)
	}
	if _, err := git(consumer, "commit", "-m", "новый жанр и печать unknown"); err != nil {
		t.Fatal(err)
	}
	base0, err := head(consumer)
	if err != nil {
		t.Fatal(err)
	}

	plan, err := buildPlan(producer, consumer, mustLedger(t, producer))
	if err != nil {
		t.Fatal(err)
	}
	oldPackageStep := false
	for _, step := range plan.Steps {
		if step.Package != "kb-dry-contract" {
			continue
		}
		if step.Kind == "skip" {
			t.Fatalf("старый пакет тихо пропущен при unknown: %#v", step)
		}
		if step.Kind == "step" {
			oldPackageStep = true
		}
	}
	if !oldPackageStep {
		t.Fatalf("plan не строит шаги старого пакета при unknown: %#v", plan.Steps)
	}

	code, stdout, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d; stdout = %s, stderr = %s",
			code, exitStop, stdout, stderr)
	}
	if !strings.Contains(stderr, "шаг kb-dry-contract:3 (check) не выполнен") {
		t.Fatalf("стоп не назвал шаг check старого пакета: %s", stderr)
	}
	if !strings.Contains(stderr, "kb-dry-contract:") {
		t.Fatalf("стоп не назвал причину скана старого пакета: %s", stderr)
	}
	journal, err := readJournal(consumer)
	if err != nil || journal == nil {
		t.Fatalf("journal = %#v, err = %v", journal, err)
	}
	if journal.Finished || journal.Failed == "" {
		t.Fatalf("падающий прогон закрыт молча: %#v", journal)
	}
	verdict := ""
	for _, pkg := range journal.Packages {
		if pkg.ID == "kb-dry-contract" {
			verdict = pkg.Verdict
		}
	}
	if verdict != "applicable" {
		t.Fatalf("журнал: вердикт старого пакета %q, want applicable", verdict)
	}

	code, stdout, stderr = applyConsumer(t, producer, consumer, "--abort")
	if code != exitOK {
		t.Fatalf("abort exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, "откат к BASE0") {
		t.Fatalf("abort stdout = %q", stdout)
	}
	after, err := head(consumer)
	if err != nil {
		t.Fatal(err)
	}
	if after != base0 {
		t.Fatalf("head after abort = %s, want BASE0 %s", after, base0)
	}
	if journal, err := readJournal(consumer); err != nil || journal != nil {
		t.Fatalf("journal after abort = %#v, err = %v", journal, err)
	}
}
