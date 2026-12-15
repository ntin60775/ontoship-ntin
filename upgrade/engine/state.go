package main

import (
	"bytes"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"sort"
)

// Verdict is the result of a package's applicability predicates.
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

// packageVerdicts evaluates the packages of the ledger in record order.
func packageVerdicts(root, consumer string, ledger *Ledger) ([]Verdict, error) {
	var verdicts []Verdict
	for _, name := range ledger.PackagesInOrder() {
		manifest, err := ValidatePackage(root, name)
		if err != nil {
			return nil, err
		}
		verdicts = append(verdicts, evaluate(root, consumer, manifest))
	}
	return verdicts, nil
}

// driftSkills compares the installed core (.agents/skills) with the producer
// canon: the byte difference of every installed skill. A missing install
// directory drifts as a whole. A link-channel entry is compared by the bytes
// it resolves to: drift is a content difference, not a channel difference.
func driftSkills(root, consumer string) ([]string, error) {
	producerSkills := filepath.Join(root, "skills")
	consumerSkills := filepath.Join(consumer, ".agents", "skills")
	entries, err := os.ReadDir(producerSkills)
	if err != nil {
		return nil, fmt.Errorf("канон целевой версии: %w", err)
	}
	drifted := map[string]bool{}
	for _, entry := range entries {
		if !entry.IsDir() {
			continue
		}
		name := entry.Name()
		if !sameTree(filepath.Join(producerSkills, name),
			resolvePath(filepath.Join(consumerSkills, name))) {
			drifted[name] = true
		}
	}
	// An installed skill the target version does not ship is drift too.
	installed, err := os.ReadDir(consumerSkills)
	if err != nil && !os.IsNotExist(err) {
		return nil, fmt.Errorf("установленное ядро: %w", err)
	}
	for _, entry := range installed {
		if _, err := os.Stat(filepath.Join(producerSkills, entry.Name())); err != nil {
			drifted[entry.Name()] = true
		}
	}
	names := make([]string, 0, len(drifted))
	for name := range drifted {
		names = append(names, name)
	}
	sort.Strings(names)
	return names, nil
}

// driftedInstalled lists the installed skill entries whose bytes differ from
// the producer canon, plus installed entries the target does not ship. A
// missing target skill is not listed: the install step adds it, so there is
// nothing to remove and asking would be noise.
func driftedInstalled(root, consumer string) ([]string, error) {
	producerSkills := filepath.Join(root, "skills")
	consumerSkills := filepath.Join(consumer, ".agents", "skills")
	entries, err := os.ReadDir(consumerSkills)
	if err != nil {
		if os.IsNotExist(err) {
			return nil, nil
		}
		return nil, fmt.Errorf("установленное ядро: %w", err)
	}
	var drifted []string
	for _, entry := range entries {
		name := entry.Name()
		target := filepath.Join(producerSkills, name)
		info, statErr := os.Stat(target)
		if statErr != nil || !info.IsDir() {
			drifted = append(drifted, name)
			continue
		}
		if !sameTree(target, resolvePath(filepath.Join(consumerSkills, name))) {
			drifted = append(drifted, name)
		}
	}
	sort.Strings(drifted)
	return drifted, nil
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
