package main

import (
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"syscall"
)

// Journal is the run journal .agents/upgrade/journal.json: BASE0, the applied
// steps, the pauses and the answers. It carries --resume and --abort.
type Journal struct {
	Schema   string           `json:"schema"`
	Base0    string           `json:"base0"`
	Head     string           `json:"head,omitempty"`
	Target   string           `json:"target"`
	Packages []JournalPackage `json:"packages"`
	Steps    []JournalStep    `json:"steps"`
	// DriftSkills are the installed drift entries the supply ask/removal
	// steps were built for; a resume rebuilds the same steps after removal.
	// SupplyChannel is the channel the supply was built with, kept because
	// after removing all drifted entries the tree alone cannot name it.
	DriftSkills   []string `json:"drift_skills,omitempty"`
	SupplyChannel string   `json:"supply_channel,omitempty"`
	Pause         *Pause   `json:"pause,omitempty"`
	// Touched are the paths the run changed since its last package commit;
	// --abort resets only when the dirty tree is exactly this set.
	Touched  []string `json:"touched,omitempty"`
	Failed   string   `json:"failed,omitempty"`
	Finished bool     `json:"finished"`
}

// JournalPackage is a package of the run with its applicability verdict.
type JournalPackage struct {
	ID      string `json:"id"`
	Verdict string `json:"verdict"`
	Reason  string `json:"reason,omitempty"`
}

// JournalStep is one step of the run.
type JournalStep struct {
	Package string `json:"package"`
	Index   int    `json:"index"`
	Type    string `json:"type"`
	Status  string `json:"status"`
	Answer  string `json:"answer,omitempty"`
	// Artifacts are the files the step named as kept outside the consumer
	// tree (named copies of the layout host file): the run journal carries
	// them, and the act of the delivery reads its paths from here.
	Artifacts []string `json:"artifacts,omitempty"`
}

// Pause is an ask or an agent brief the run stopped on.
type Pause struct {
	Kind    string `json:"kind"`
	Package string `json:"package"`
	Index   int    `json:"index"`
	Text    string `json:"text"`
}

const journalSchema = "ontoship-upgrade-journal/1"

// journalPath is the journal location inside a consumer project.
func journalPath(consumer string) string {
	return filepath.Join(consumer, ".agents", "upgrade", "journal.json")
}

// readJournal returns the consumer's journal; nil when there is none.
func readJournal(consumer string) (*Journal, error) {
	path := journalPath(consumer)
	var journal Journal
	err := readJSON(path, &journal)
	if errors.Is(err, os.ErrNotExist) {
		return nil, nil
	}
	if err != nil {
		return nil, fmt.Errorf("журнал %s: %w", path, err)
	}
	if journal.Schema != journalSchema {
		return nil, fmt.Errorf("журнал %s: схема %q, ожидалась %s",
			path, journal.Schema, journalSchema)
	}
	return &journal, nil
}

// writeJournal saves the journal; a lost journal is a stop, so the write is
// atomic and its failure is returned.
func writeJournal(consumer string, journal *Journal) error {
	return writeJSON(journalPath(consumer), journal)
}

// removeJournal deletes the journal after a finished run or an abort.
func removeJournal(consumer string) error {
	err := os.Remove(journalPath(consumer))
	if errors.Is(err, os.ErrNotExist) {
		return nil
	}
	return err
}

// lockRun takes the run lock .agents/upgrade/lock for the whole run.
func lockRun(consumer string) (*os.File, error) {
	path := filepath.Join(consumer, ".agents", "upgrade", "lock")
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		return nil, err
	}
	file, err := os.OpenFile(path, os.O_CREATE|os.O_RDWR, 0o644)
	if err != nil {
		return nil, err
	}
	if err := syscall.Flock(int(file.Fd()), syscall.LOCK_EX|syscall.LOCK_NB); err != nil {
		file.Close()
		return nil, fmt.Errorf("замок прогона занят: %s", path)
	}
	return file, nil
}

// unlockRun releases the run lock.
func unlockRun(file *os.File) {
	if file == nil {
		return
	}
	syscall.Flock(int(file.Fd()), syscall.LOCK_UN)
	file.Close()
}
