package main

import (
	"reflect"
	"strings"
	"testing"
)

// spec: docs/plans/upgrade-package-kinds.md#Г1 — манифест пакета требует
// kind: reconcile | migrate; значение по умолчанию не подставляется.
func TestManifestKindRequired(t *testing.T) {
	kindless := `id: example
applies_when: []
on_inapplicable: skip
steps:
  - type: run
    run: true
    expect: шаг выполнен
    evidence: upgrade/evidence.txt
`
	if _, err := ParseManifest([]byte(kindless)); err == nil ||
		!strings.Contains(err.Error(), "missing kind") {
		t.Fatalf("манифест без kind: err = %v, want missing kind", err)
	}
	bad := strings.Replace(kindless, "id: example\n", "id: example\nkind: hybrid\n", 1)
	if _, err := ParseManifest([]byte(bad)); err == nil ||
		!strings.Contains(err.Error(), "neither reconcile nor migrate") {
		t.Fatalf("манифест с kind hybrid: err = %v, want refusal", err)
	}
	for _, kind := range []string{"reconcile", "migrate"} {
		if _, err := ParseManifest([]byte(kindManifest("example", kind, "stop", nil, step("run", "true")))); err != nil {
			t.Fatalf("kind %s: %v", kind, err)
		}
	}
}

// kindManifest writes a manifest of the named kind with the given predicates
// and steps; it stays local to the kind tests so the base tree can run them.
func kindManifest(id, kind, onInapplicable string, predicates []string, steps ...string) string {
	body := "id: " + id + "\nkind: " + kind + "\n"
	if len(predicates) == 0 {
		body += "applies_when: []\n"
	} else {
		body += "applies_when:\n"
		for _, predicate := range predicates {
			body += "  - " + predicate + "\n"
		}
	}
	body += "on_inapplicable: " + onInapplicable + "\nsteps:\n"
	for _, line := range steps {
		body += line
	}
	return body
}

// spec: docs/plans/upgrade-package-kinds.md#Г1 — reconcile проверяется по
// applies_when на каждом обновлении, migrate — только из записей выше версии
// потребителя; status, plan и apply используют один отбор.
func TestReconcileAlwaysSelectedAndMigrateByVersion(t *testing.T) {
	ledger := ledgerOf("v1.0.0",
		record("v1.0.0", []string{"steady", "gated", "old"}, ""),
		record("v1.1.0", []string{"fresh"}, ""),
	)
	producer := buildProducer(t, ledger, map[string]string{
		"steady": kindManifest("steady", "reconcile", "stop", nil,
			step("run", "printf 'steady\\n' >> order.txt")),
		"gated": kindManifest("gated", "reconcile", "skip",
			[]string{"test -f absent.txt"},
			step("run", "printf 'gated\\n' >> order.txt")),
		"old": kindManifest("old", "migrate", "stop", nil,
			step("run", "printf 'old\\n' >> order.txt")),
		"fresh": kindManifest("fresh", "migrate", "stop", nil,
			step("run", "printf 'fresh\\n' >> order.txt")),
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

	want := map[string]string{
		"steady": "applicable", "gated": "skip", "old": "skip", "fresh": "applicable",
	}
	status, err := buildStatus(producer, consumer)
	if err != nil {
		t.Fatal(err)
	}
	if got := verdictsFromStatus(status); !reflect.DeepEqual(got, want) {
		t.Fatalf("status verdicts = %#v, want %#v", got, want)
	}
	plan, err := buildPlan(producer, consumer, mustLedger(t, producer))
	if err != nil {
		t.Fatal(err)
	}
	if got := verdictsFromPlan(plan); !reflect.DeepEqual(got, want) {
		t.Fatalf("plan verdicts = %#v, want %#v", got, want)
	}
	for _, pkg := range status.Packages {
		if pkg.ID == "old" && !strings.Contains(pkg.Reason, "пройден") {
			t.Fatalf("старый migrate не назван пройденным: %q", pkg.Reason)
		}
		if pkg.ID == "gated" && !strings.Contains(pkg.Reason, "предикат не выполнен") {
			t.Fatalf("reconcile с ложным предикатом не назван: %q", pkg.Reason)
		}
	}

	code, stdout, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitOK {
		t.Fatalf("exit = %d, stdout = %s, stderr = %s", code, stdout, stderr)
	}
	if _, ok := readFile(t, consumer, "old.txt"); ok {
		t.Fatal("пройденный migrate исполнил шаг повторно")
	}
	if _, ok := readFile(t, consumer, "gated.txt"); ok {
		t.Fatal("reconcile с ложным предикатом выполнил шаг")
	}
	if order, _ := readFile(t, consumer, "order.txt"); order != "steady\nfresh\n" {
		t.Fatalf("order = %q, want steady then fresh", order)
	}
	stamp, err := readStamp(consumer)
	if err != nil || stamp == nil {
		t.Fatalf("stamp = %#v, err = %v", stamp, err)
	}
	if strings.Join(stamp.Packages, ",") != "steady,fresh" {
		t.Fatalf("stamp packages = %#v, want steady,fresh", stamp.Packages)
	}

	// A consumer on the target version is a no-op: the reconcile check does
	// not repeat the supply without a new target version.
	headBefore, err := head(consumer)
	if err != nil {
		t.Fatal(err)
	}
	code, stdout, stderr = applyConsumer(t, producer, consumer)
	if code != exitOK || !strings.Contains(stdout, "no-op") {
		t.Fatalf("повтор на целевом состоянии: exit = %d, stdout = %s, stderr = %s",
			code, stdout, stderr)
	}
	if order, _ := readFile(t, consumer, "order.txt"); order != "steady\nfresh\n" {
		t.Fatalf("no-op повторил шаги: %q", order)
	}
	if headAfter, err := head(consumer); err != nil || headAfter != headBefore {
		t.Fatalf("no-op сделал коммит: %s -> %s, err = %v", headBefore, headAfter, err)
	}
}

// spec: docs/plans/upgrade-package-kinds.md#Г1 — dev-описание сравнивается по
// SemVer-части; unknown, sha, отсутствие печати и версия ниже base получают
// все migrate-пакеты, reconcile-пакет виден всегда.
func TestKindSelectionAcrossStampForms(t *testing.T) {
	ledger := ledgerOf("v1.0.0",
		record("v1.0.0", []string{"steady", "old"}, ""),
		record("v1.1.0", []string{"fresh"}, ""),
	)
	producer := buildProducer(t, ledger, map[string]string{
		"steady": kindManifest("steady", "reconcile", "stop", nil, step("run", "true")),
		"old":    kindManifest("old", "migrate", "stop", nil, step("run", "true")),
		"fresh":  kindManifest("fresh", "migrate", "stop", nil, step("run", "true")),
	})
	cases := []struct {
		name  string
		stamp string
		want  map[string]string
	}{
		{"печать v1.0.0", "v1.0.0", map[string]string{
			"steady": "applicable", "old": "skip", "fresh": "applicable"}},
		{"печать на целевой версии", "v1.1.0", map[string]string{
			"steady": "applicable", "old": "skip", "fresh": "skip"}},
		{"dev-описание", "v1.0.0-3-gabcdef0", map[string]string{
			"steady": "applicable", "old": "skip", "fresh": "applicable"}},
		{"unknown", "unknown", map[string]string{
			"steady": "applicable", "old": "applicable", "fresh": "applicable"}},
		{"sha", "abcdef1", map[string]string{
			"steady": "applicable", "old": "applicable", "fresh": "applicable"}},
		{"без печати", "", map[string]string{
			"steady": "applicable", "old": "applicable", "fresh": "applicable"}},
		{"ниже base", "v0.9.0", map[string]string{
			"steady": "applicable", "old": "applicable", "fresh": "applicable"}},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			consumer := buildConsumer(t)
			if tc.stamp != "" {
				if err := writeStamp(consumer, validStamp(tc.stamp)); err != nil {
					t.Fatal(err)
				}
			}
			status, err := buildStatus(producer, consumer)
			if err != nil {
				t.Fatal(err)
			}
			if got := verdictsFromStatus(status); !reflect.DeepEqual(got, tc.want) {
				t.Fatalf("status verdicts = %#v, want %#v", got, tc.want)
			}
			plan, err := buildPlan(producer, consumer, mustLedger(t, producer))
			if err != nil {
				t.Fatal(err)
			}
			if got := verdictsFromPlan(plan); !reflect.DeepEqual(got, tc.want) {
				t.Fatalf("plan verdicts = %#v, want %#v", got, tc.want)
			}
		})
	}
}
