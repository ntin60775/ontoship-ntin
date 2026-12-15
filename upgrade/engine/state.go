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
// directory drifts as a whole.
func driftSkills(root, consumer string) ([]string, error) {
	producerSkills := filepath.Join(root, "skills")
	consumerSkills := filepath.Join(consumer, ".agents", "skills")
	entries, err := os.ReadDir(producerSkills)
	if err != nil {
		return nil, fmt.Errorf("канон целевой версии: %w", err)
	}
	var drifted []string
	for _, entry := range entries {
		if !entry.IsDir() {
			continue
		}
		name := entry.Name()
		if sameTree(filepath.Join(producerSkills, name),
			filepath.Join(consumerSkills, name)) {
			continue
		}
		drifted = append(drifted, name)
	}
	sort.Strings(drifted)
	return drifted, nil
}

// sameTree reports whether two trees hold the same regular files with the
// same bytes. Symlinks are followed, so the link channel compares content.
func sameTree(left, right string) bool {
	var mismatch bool
	err := filepath.Walk(left, func(path string, info os.FileInfo, err error) error {
		if err != nil || mismatch {
			if mismatch {
				return filepath.SkipAll
			}
			return err
		}
		if info.IsDir() {
			return nil
		}
		relative, err := filepath.Rel(left, path)
		if err != nil {
			return err
		}
		want, err := os.ReadFile(path)
		if err != nil {
			return err
		}
		got, err := os.ReadFile(filepath.Join(right, relative))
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
