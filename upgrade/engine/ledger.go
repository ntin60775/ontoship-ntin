package main

import (
	"bytes"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strings"

	"gopkg.in/yaml.v3"
)

// Ledger is the producer's version ledger upgrade/ledger.yaml, schema
// ontoship-ledger/1 (docs/reference/versioning.md).
type Ledger struct {
	Schema   string
	Base     string
	Versions []LedgerRecord
}

// LedgerRecord is one released version: a tag, the ordered packages of the
// transition and the reason (non-empty when the package list is empty).
type LedgerRecord struct {
	Version  string
	Tag      string
	Packages []string
	Reason   string
}

type rawLedger struct {
	Schema   *string      `yaml:"schema"`
	Base     *string      `yaml:"base"`
	Versions *[]rawRecord `yaml:"versions"`
}

type rawRecord struct {
	Version  *string   `yaml:"version"`
	Tag      *string   `yaml:"tag"`
	Packages *[]string `yaml:"packages"`
	Reason   *string   `yaml:"reason"`
}

// ReadLedger reads and validates the ledger of the producer checkout.
func ReadLedger(root string) (*Ledger, error) {
	path := filepath.Join(root, "upgrade", "ledger.yaml")
	data, err := os.ReadFile(path)
	if err != nil {
		return nil, fmt.Errorf("ledger: %w", err)
	}
	decoder := yaml.NewDecoder(bytes.NewReader(data))
	decoder.KnownFields(true)
	var raw rawLedger
	if err := decoder.Decode(&raw); err != nil {
		return nil, fmt.Errorf("ledger: %w", err)
	}
	var extra any
	if err := decoder.Decode(&extra); !errors.Is(err, io.EOF) {
		if err == nil {
			return nil, errors.New("ledger: expected a single YAML document")
		}
		return nil, fmt.Errorf("ledger: %w", err)
	}
	if raw.Schema == nil || raw.Base == nil || raw.Versions == nil {
		return nil, errors.New("ledger: schema, base and versions are required")
	}
	ledger := &Ledger{Schema: *raw.Schema, Base: *raw.Base}
	for _, rawEntry := range *raw.Versions {
		record := LedgerRecord{}
		if rawEntry.Version != nil {
			record.Version = *rawEntry.Version
		}
		if rawEntry.Tag != nil {
			record.Tag = *rawEntry.Tag
		}
		if rawEntry.Packages != nil {
			record.Packages = append([]string{}, (*rawEntry.Packages)...)
		}
		if rawEntry.Reason != nil {
			record.Reason = *rawEntry.Reason
		}
		ledger.Versions = append(ledger.Versions, record)
	}
	return ledger, nil
}

// Tags lists the producer's git tags; a ledger hole is a tag not below base
// without a record.
func Tags(root string) ([]string, error) {
	out, err := git(root, "tag", "-l")
	if err != nil {
		return nil, err
	}
	return strings.Fields(out), nil
}

func parseSemver(value string) ([3]int, bool) {
	var parsed [3]int
	if !semverRe.MatchString(value) {
		return parsed, false
	}
	_, err := fmt.Sscanf(value, "v%d.%d.%d", &parsed[0], &parsed[1], &parsed[2])
	return parsed, err == nil
}

func semverLess(a, b [3]int) bool {
	for i := range a {
		if a[i] != b[i] {
			return a[i] < b[i]
		}
	}
	return false
}

// duplicatePackageProblems enforces one id — one record: a package directory
// declared twice in one record or in two records is a structural violation.
func duplicatePackageProblems(ledger *Ledger) []string {
	var problems []string
	owner := map[string]string{}
	for _, record := range ledger.Versions {
		seen := map[string]bool{}
		reported := map[string]bool{}
		for _, name := range record.Packages {
			if strings.TrimSpace(name) == "" {
				continue
			}
			if seen[name] {
				if !reported[name] {
					problems = append(problems, fmt.Sprintf(
						"пакет %s объявлен дважды в записи %s",
						name, record.Version))
					reported[name] = true
				}
				continue
			}
			seen[name] = true
			if previous, ok := owner[name]; ok {
				if previous != record.Version {
					problems = append(problems, fmt.Sprintf(
						"пакет %s объявлен в двух записях: %s и %s",
						name, previous, record.Version))
				}
				continue
			}
			owner[name] = record.Version
		}
	}
	return problems
}

// ValidateLedger returns the structural violations of the ledger; empty means
// valid. The release-gate rules (hole, orphan) live in ReleaseProblems.
func ValidateLedger(ledger *Ledger, root string) []string {
	var problems []string
	if ledger.Schema != "ontoship-ledger/1" {
		problems = append(problems, fmt.Sprintf(
			"схема: ожидалась ontoship-ledger/1, пришла %q", ledger.Schema))
	}
	if _, baseOK := parseSemver(ledger.Base); !baseOK {
		problems = append(problems, fmt.Sprintf("base: не SemVer: %q", ledger.Base))
	}
	declared := map[string]bool{}
	var previous [3]int
	previousVersion := ""
	for _, record := range ledger.Versions {
		version, ok := parseSemver(record.Version)
		if !ok {
			problems = append(problems, fmt.Sprintf(
				"version: не SemVer: %q", record.Version))
		} else {
			if previousVersion != "" && !semverLess(previous, version) {
				problems = append(problems, fmt.Sprintf(
					"порядок записей: %s не выше предыдущей %s",
					record.Version, previousVersion))
			}
			previous, previousVersion = version, record.Version
		}
		if strings.TrimSpace(record.Tag) == "" {
			problems = append(problems, fmt.Sprintf(
				"запись %s: tag пуст", record.Version))
		}
		for _, name := range record.Packages {
			if strings.TrimSpace(name) == "" {
				problems = append(problems, fmt.Sprintf(
					"запись %s: пустой id пакета", record.Version))
			}
			if name == supplyPackage {
				problems = append(problems, fmt.Sprintf(
					"запись %s: id пакета %q зарезервирован за поставкой ядра",
					record.Version, name))
			}
			declared[name] = true
		}
		if len(record.Packages) == 0 && strings.TrimSpace(record.Reason) == "" {
			problems = append(problems, fmt.Sprintf(
				"запись %s: reason обязателен при пустом packages", record.Version))
		}
	}
	for name := range declared {
		if _, err := os.Stat(filepath.Join(root, "upgrade", "packages", name)); err != nil {
			problems = append(problems, fmt.Sprintf("пакет не найден: %s", name))
		}
	}
	problems = append(problems, duplicatePackageProblems(ledger)...)
	return problems
}

// ReleaseProblems are the release-gate rules on top of the structural ones
// (the caller adds ValidateLedger): a recorded version has a git tag, a hole
// (a tag not below base without a record) and an orphan package (a package
// directory no record declares).
func ReleaseProblems(ledger *Ledger, root string, tags []string) []string {
	var problems []string
	problems = append(problems, duplicatePackageProblems(ledger)...)
	declared := map[string]bool{}
	recorded := map[string]bool{}
	tagged := map[string]bool{}
	for _, tag := range tags {
		tagged[tag] = true
	}
	for _, record := range ledger.Versions {
		for _, name := range record.Packages {
			declared[name] = true
		}
		recorded[record.Tag] = true
		if strings.TrimSpace(record.Tag) != "" && !tagged[record.Tag] {
			problems = append(problems, fmt.Sprintf(
				"запись %s: тега %s нет в git", record.Version, record.Tag))
		}
	}
	available := map[string]bool{}
	entries, err := os.ReadDir(filepath.Join(root, "upgrade", "packages"))
	if err != nil && !errors.Is(err, os.ErrNotExist) {
		problems = append(problems, fmt.Sprintf("каталог пакетов: %v", err))
	}
	for _, entry := range entries {
		if entry.IsDir() {
			available[entry.Name()] = true
		}
	}
	var orphans []string
	for name := range available {
		if !declared[name] {
			orphans = append(orphans, name)
		}
	}
	sort.Strings(orphans)
	for _, name := range orphans {
		problems = append(problems, fmt.Sprintf("пакет-сирота: %s", name))
	}
	base, baseOK := parseSemver(ledger.Base)
	if !baseOK {
		return problems
	}
	var holes []string
	for _, tag := range tags {
		parsed, ok := parseSemver(tag)
		if !ok || semverLess(parsed, base) || recorded[tag] {
			continue
		}
		holes = append(holes, tag)
	}
	sort.Strings(holes)
	for _, tag := range holes {
		problems = append(problems, fmt.Sprintf(
			"дыра: тег %s не ниже base %s без записи", tag, ledger.Base))
	}
	return problems
}

// Target returns the version of the last ledger record.
func (l *Ledger) Target() (string, error) {
	if len(l.Versions) == 0 {
		return "", errors.New("реестр версий без записей: цель обновления не названа")
	}
	return l.Versions[len(l.Versions)-1].Version, nil
}

// PackagesInOrder returns the package ids in ledger record order.
func (l *Ledger) PackagesInOrder() []string {
	var names []string
	for _, record := range l.Versions {
		names = append(names, record.Packages...)
	}
	return names
}

var packageIDRe = regexp.MustCompile(`^[a-z0-9][a-z0-9-]*$`)

// CheckReferencedPackages validates every package named by the ledger.
func CheckReferencedPackages(ledger *Ledger, root string) []string {
	var problems []string
	for _, name := range ledger.PackagesInOrder() {
		if !packageIDRe.MatchString(name) {
			problems = append(problems, fmt.Sprintf("id пакета: %q", name))
			continue
		}
		if _, err := ValidatePackage(root, name); err != nil {
			problems = append(problems, err.Error())
		}
	}
	return problems
}
