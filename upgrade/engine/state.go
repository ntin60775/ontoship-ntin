package main

import (
	"bytes"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"sort"
	"strings"
)

// Verdict is the result of a package's applicability predicates and of the
// version selection: applicable, skip (a false predicate or a passed record)
// or stop.
type Verdict struct {
	ID       string
	Verdict  string // applicable, skip or stop
	Reason   string
	Manifest *Manifest
}

// runShell runs a payload in the consumer directory; a non-zero exit is the
// error. The producer checkout and the consumer are exported to the payload.
func runShell(consumer, producer, payload string, stdout, stderr *bytes.Buffer) error {
	cmd := exec.Command("sh", "-c", payload)
	cmd.Dir = consumer
	cmd.Env = append(os.Environ(),
		"UPGRADE_CONSUMER="+consumer,
		"UPGRADE_PRODUCER="+producer)
	if stdout != nil {
		cmd.Stdout = stdout
	}
	if stderr != nil {
		cmd.Stderr = stderr
	}
	return cmd.Run()
}

// evaluate runs the manifest's applies_when predicates in the consumer: every
// predicate must hold. A false verdict is a skip or a stop, as the package
// declares in on_inapplicable.
func evaluate(root, consumer string, manifest *Manifest) Verdict {
	verdict := Verdict{ID: manifest.ID, Manifest: manifest, Verdict: "applicable"}
	for _, predicate := range manifest.AppliesWhen {
		var stdout, stderr bytes.Buffer
		err := runShell(consumer, root, predicate, &stdout, &stderr)
		if err == nil {
			continue
		}
		verdict.Reason = fmt.Sprintf("предикат не выполнен: %s", predicate)
		if manifest.OnInapplicable == "skip" {
			verdict.Verdict = "skip"
		} else {
			verdict.Verdict = "stop"
		}
		return verdict
	}
	return verdict
}

// packageVerdicts selects the packages of the ledger in record order. A
// reconcile package is evaluated by its predicates on every update, whatever
// the consumer version. A migrate package is evaluated only from records
// newer than a comparable consumer version; a record not newer than it is
// passed, and its migrate packages are skipped with a named reason. No stamp,
// unknown, a bare sha and a version below base select every record, so the
// migrate predicates decide.
func packageVerdicts(root, consumer string, ledger *Ledger) ([]Verdict, error) {
	stamp, err := readStamp(consumer)
	if err != nil {
		return nil, err
	}
	consumerVersion, filter := selectionVersion(ledger, stamp)
	var verdicts []Verdict
	for _, record := range ledger.Versions {
		recordVersion, versionOK := parseSemver(record.Version)
		passed := filter && versionOK &&
			!semverLess(consumerVersion, recordVersion)
		for _, name := range record.Packages {
			manifest, err := ValidatePackage(root, name)
			if err != nil {
				return nil, err
			}
			if manifest.Kind == "migrate" && passed {
				verdicts = append(verdicts, Verdict{
					ID:      name,
					Verdict: "skip",
					Reason: fmt.Sprintf(
						"пакет пройден: запись %s не новее версии потребителя %s",
						record.Version, stamp.Version),
				})
				continue
			}
			verdicts = append(verdicts, evaluate(root, consumer, manifest))
		}
	}
	return verdicts, nil
}

// selectionVersion returns the consumer's SemVer part when records can be
// filtered by it: a known release or dev description not below base. Other
// stamp forms return filter=false, so every record is selected.
func selectionVersion(ledger *Ledger, stamp *Stamp) ([3]int, bool) {
	var zero [3]int
	if stamp == nil {
		return zero, false
	}
	parsed := parseStampVersion(stamp.Version)
	if !parsed.known || !parsed.comparable {
		return zero, false
	}
	base, baseOK := parseSemver(ledger.Base)
	if !baseOK || semverLess(parsed.semver, base) {
		return zero, false
	}
	return parsed.semver, true
}

// driftSkills compares the installed core (.agents/skills) with the producer
// canon: the byte difference of every installed skill plus target skills the
// consumer lacks. A missing install directory drifts as a whole. A
// link-channel entry is compared by the bytes it resolves to: drift is a
// content difference, not a channel difference.
func driftSkills(root, consumer string) ([]string, error) {
	return driftNames(root, consumer, true)
}

// driftedInstalled lists the installed skill entries whose bytes differ from
// the producer canon, plus installed entries the target does not ship. A
// missing target skill is not listed: the install step adds it, so there is
// nothing to remove and asking would be noise.
func driftedInstalled(root, consumer string) ([]string, error) {
	return driftNames(root, consumer, false)
}

// driftNames is the single traversal behind both drift views: canon skills
// are the target directory names; an installed entry not in the canon is an
// extra drift, and includeMissing adds target skills the consumer lacks.
func driftNames(root, consumer string, includeMissing bool) ([]string, error) {
	producerSkills := filepath.Join(root, "skills")
	canon, err := os.ReadDir(producerSkills)
	if err != nil {
		return nil, fmt.Errorf("канон целевой версии: %w", err)
	}
	canonSkills := map[string]bool{}
	for _, entry := range canon {
		if entry.IsDir() && !globalSkillNames[entry.Name()] {
			canonSkills[entry.Name()] = true
		}
	}
	ownedSkills := make(map[string]bool, len(canonSkills)+len(retiredSkillNames))
	for name := range canonSkills {
		ownedSkills[name] = true
	}
	for name := range retiredSkillNames {
		ownedSkills[name] = true
	}
	consumerSkills := filepath.Join(consumer, ".agents", "skills")
	installed, err := os.ReadDir(consumerSkills)
	if err != nil && !os.IsNotExist(err) {
		return nil, fmt.Errorf("установленное ядро: %w", err)
	}
	drifted := map[string]bool{}
	seen := map[string]bool{}
	for _, entry := range installed {
		name := entry.Name()
		if !ownedSkills[name] {
			continue
		}
		seen[name] = true
		if !canonSkills[name] ||
			!sameTree(filepath.Join(producerSkills, name),
				resolvePath(filepath.Join(consumerSkills, name))) {
			drifted[name] = true
		}
	}
	if includeMissing {
		for name := range canonSkills {
			if !seen[name] {
				drifted[name] = true
			}
		}
	}
	names := make([]string, 0, len(drifted))
	for name := range drifted {
		names = append(names, name)
	}
	sort.Strings(names)
	return names, nil
}

// retiredSkillNames are names OntoShip used to ship and keeps under control:
// install.sh reports them for manual removal. Every other name in
// .agents/skills belongs to the project and is not an OntoShip skill.
var retiredSkillNames = map[string]bool{
	"chain":   true,
	"migrate": true,
}

// ownedSkillNames is the set of skill names OntoShip controls: the current
// core and the retired names above. Project-owned skills are excluded from
// both drift and channel detection.
func ownedSkillNames(root string) (map[string]bool, error) {
	producerSkills := filepath.Join(root, "skills")
	canon, err := os.ReadDir(producerSkills)
	if err != nil {
		return nil, fmt.Errorf("канон целевой версии: %w", err)
	}
	owned := make(map[string]bool, len(canon)+len(retiredSkillNames))
	for _, entry := range canon {
		if entry.IsDir() && !globalSkillNames[entry.Name()] {
			owned[entry.Name()] = true
		}
	}
	for name := range retiredSkillNames {
		owned[name] = true
	}
	return owned, nil
}

// globalSkillNames are skills shipped in this repository as one machine-wide
// install (~/.agents/skills), not as a project skill. install.sh removes old
// project copies; the upgrade engine ignores them in drift and channel
// detection, because the project tree is not their carrier.
var globalSkillNames = map[string]bool{
	"simplified-technical-russian": true,
}

// resolvePath follows a symlinked install entry to the bytes it carries. A
// path that does not resolve stays as it is: a broken link is drift.
func resolvePath(path string) string {
	resolved, err := filepath.EvalSymlinks(path)
	if err != nil {
		return path
	}
	return resolved
}

// skillsCount names a skill count in Russian: 1 скилл, 2 скилла, 5 скиллов.
func skillsCount(count int) string {
	word := "скиллов"
	if count%10 == 1 && count%100 != 11 {
		word = "скилл"
	} else if count%10 >= 2 && count%10 <= 4 && (count%100 < 12 || count%100 > 14) {
		word = "скилла"
	}
	return fmt.Sprintf("%d %s", count, word)
}

// sameTree reports whether two trees hold the same regular files with the
// same bytes, in both directions: a file the canon does not ship is drift too.
// Symlinks are followed, so the link channel compares content.
func sameTree(left, right string) bool {
	if !sameSubtree(left, right) {
		return false
	}
	return sameSubtree(right, left)
}

// sameSubtree reports whether every regular file under source exists under
// mirror with the same bytes.
func sameSubtree(source, mirror string) bool {
	var mismatch bool
	err := filepath.Walk(source, func(path string, info os.FileInfo, err error) error {
		if err != nil || mismatch {
			if mismatch {
				return filepath.SkipAll
			}
			return err
		}
		if info.IsDir() {
			if info.Name() == "__pycache__" || info.Name() == ".git" {
				return filepath.SkipDir
			}
			return nil
		}
		if strings.HasSuffix(info.Name(), ".pyc") {
			return nil
		}
		relative, err := filepath.Rel(source, path)
		if err != nil {
			return err
		}
		want, err := os.ReadFile(path)
		if err != nil {
			return err
		}
		got, err := os.ReadFile(filepath.Join(mirror, relative))
		if err != nil || !bytes.Equal(want, got) {
			mismatch = true
			return filepath.SkipAll
		}
		return nil
	})
	if err != nil && !mismatch {
		return false
	}
	return !mismatch
}
