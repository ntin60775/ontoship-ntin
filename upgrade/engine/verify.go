package main

import (
	"encoding/json"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"strings"
)

// verifyOptions are the flags of upgrade verify.
type verifyOptions struct {
	packageID string
	release   bool
	json      bool
}

// verifyReport is the machine answer of upgrade verify --json.
type verifyReport struct {
	OK       bool     `json:"ok"`
	Problems []string `json:"problems,omitempty"`
	Note     string   `json:"note,omitempty"`
}

// verifyRun checks the package, the release gate or the convergence of the
// stamp, the ledger and the tree; the release gate also checks that a change
// of the shipped surface after the last released tag has its version record.
func verifyRun(root, consumer string, opts verifyOptions, stdout, stderr io.Writer) int {
	ledger, err := ReadLedger(root)
	if err != nil {
		return stop(stderr, err.Error())
	}
	tags, err := Tags(root)
	if err != nil {
		return stop(stderr, err.Error())
	}
	report := verifyReport{OK: true}
	report.Problems = append(report.Problems, ValidateLedger(ledger, root)...)
	switch {
	case opts.packageID != "":
		if _, err := ValidatePackage(root, opts.packageID); err != nil {
			report.Problems = append(report.Problems, err.Error())
		}
		report.Problems = append(report.Problems,
			evidenceProblems(root, opts.packageID)...)
	case opts.release:
		report.Problems = append(report.Problems, ReleaseProblems(ledger, root, tags)...)
		report.Problems = append(report.Problems,
			CheckReferencedPackages(ledger, root)...)
		for _, name := range ledger.PackagesInOrder() {
			report.Problems = append(report.Problems, evidenceProblems(root, name)...)
		}
		report.Problems = append(report.Problems,
			SurfaceProblems(ledger, root, tags)...)
	default:
		problems, note := convergenceProblems(root, consumer, ledger)
		report.Problems = append(report.Problems, problems...)
		report.Note = note
	}
	report.Problems = uniqueProblems(report.Problems)
	report.OK = len(report.Problems) == 0
	if opts.json {
		data, err := json.MarshalIndent(report, "", "  ")
		if err != nil {
			return stop(stderr, err.Error())
		}
		fmt.Fprintf(stdout, "%s\n", data)
	} else if report.OK {
		fmt.Fprintln(stdout, "verify: ok")
		if report.Note != "" {
			fmt.Fprintf(stdout, "verify: %s\n", report.Note)
		}
	} else {
		for _, problem := range report.Problems {
			fmt.Fprintf(stderr, "upgrade: verify: %s\n", problem)
		}
	}
	if !report.OK {
		return exitStop
	}
	return exitOK
}

// evidenceProblems checks that every evidence path of the package exists in
// the producer checkout.
func evidenceProblems(root, packageID string) []string {
	manifest, err := ValidatePackage(root, packageID)
	if err != nil {
		return []string{err.Error()}
	}
	var problems []string
	for index, step := range manifest.Steps {
		path := filepath.Join(root, filepath.FromSlash(step.Evidence))
		if _, err := os.Stat(path); err != nil {
			problems = append(problems, fmt.Sprintf(
				"пакет %s, шаг %d: evidence не найден: %s",
				packageID, index+1, step.Evidence))
		}
	}
	return problems
}

// convergenceProblems checks that the stamp, the ledger and the tree agree:
// a stamp version inside the ledger's base needs a record, a version below
// base is named «старше базы», and every evidence path of the ledger's
// packages exists.
func convergenceProblems(root, consumer string, ledger *Ledger) ([]string, string) {
	var problems []string
	note := ""
	for _, name := range ledger.PackagesInOrder() {
		problems = append(problems, evidenceProblems(root, name)...)
	}
	stamp, err := readStamp(consumer)
	if err != nil {
		return append(problems, err.Error()), ""
	}
	if stamp == nil {
		return problems, "печати нет: версия неизвестна, дрейф не вычислим"
	}
	recorded := map[string]bool{}
	for _, record := range ledger.Versions {
		recorded[record.Version] = true
	}
	if recorded[stamp.Version] {
		return problems, ""
	}
	base, baseOK := parseSemver(ledger.Base)
	version := parseStampVersion(stamp.Version)
	if !baseOK || !version.comparable {
		note = fmt.Sprintf("печать %s не сравнима с base %s: состояние по предикатам",
			stamp.Version, ledger.Base)
		return problems, note
	}
	if semverLess(version.semver, base) {
		note = fmt.Sprintf("печать %s старше базы %s", stamp.Version, ledger.Base)
		return problems, note
	}
	problems = append(problems, fmt.Sprintf(
		"расхождение печати и реестра версий: %s не ниже base %s без записи",
		stamp.Version, ledger.Base))
	return problems, ""
}

// summaryLine joins problems for a one-line report.
func summaryLine(problems []string) string {
	return strings.Join(problems, "; ")
}

// uniqueProblems keeps each named violation once: structural and release
// rules may name the same duplicate package id.
func uniqueProblems(problems []string) []string {
	seen := map[string]bool{}
	unique := make([]string, 0, len(problems))
	for _, problem := range problems {
		if seen[problem] {
			continue
		}
		seen[problem] = true
		unique = append(unique, problem)
	}
	return unique
}
