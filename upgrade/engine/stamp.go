package main

import (
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"time"
)

// Stamp is the consumer's version stamp .agents/ontoship.json, schema
// ontoship-stamp/1 (upgrade/stamp.schema.json). The same form is written by
// scripts/install.sh and by a successful upgrade apply.
type Stamp struct {
	Schema   string   `json:"schema"`
	Version  string   `json:"version"`
	Channel  string   `json:"channel"`
	Layout   string   `json:"layout"`
	Packages []string `json:"packages"`
	Date     string   `json:"date"`
}

const stampSchema = "ontoship-stamp/1"

// stampPath is the stamp location inside a consumer project.
func stampPath(consumer string) string {
	return filepath.Join(consumer, ".agents", "ontoship.json")
}

// readStamp returns the consumer's stamp; nil when the consumer has none.
func readStamp(consumer string) (*Stamp, error) {
	path := stampPath(consumer)
	var stamp Stamp
	err := readJSON(path, &stamp)
	if errors.Is(err, os.ErrNotExist) {
		return nil, nil
	}
	if err != nil {
		return nil, fmt.Errorf("печать %s: %w", path, err)
	}
	if stamp.Schema != stampSchema {
		return nil, fmt.Errorf("печать %s: схема %q, ожидалась %s",
			path, stamp.Schema, stampSchema)
	}
	return &stamp, nil
}

// newStamp builds the stamp of a finished run: the target version, the
// channel of the previous stamp (unknown on the first run), the packages
// applied and today's date.
func newStamp(previous *Stamp, version string, packages []string) Stamp {
	channel := "unknown"
	layout := "unknown"
	if previous != nil {
		if previous.Channel != "" {
			channel = previous.Channel
		}
		if previous.Layout != "" {
			layout = previous.Layout
		}
	}
	return Stamp{
		Schema:   stampSchema,
		Version:  version,
		Channel:  channel,
		Layout:   layout,
		Packages: append([]string{}, packages...),
		Date:     time.Now().Format("2006-01-02"),
	}
}

// writeStamp writes the consumer's stamp in one atomic write.
func writeStamp(consumer string, stamp Stamp) error {
	path := stampPath(consumer)
	if err := writeJSON(path, stamp); err != nil {
		return err
	}
	return nil
}
