package main

import (
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"strings"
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
	if problems := stampProblems(stamp); len(problems) > 0 {
		return nil, fmt.Errorf("печать %s: %s", path, strings.Join(problems, "; "))
	}
	return &stamp, nil
}

// stampProblems validates the stamp against upgrade/stamp.schema.json: the
// schema id, the version form, the channel enum, a present layout, package
// ids and the date.
func stampProblems(stamp Stamp) []string {
	var problems []string
	if stamp.Schema != stampSchema {
		problems = append(problems, fmt.Sprintf("схема %q, ожидалась %s",
			stamp.Schema, stampSchema))
	}
	if parsed := parseStampVersion(stamp.Version); !parsed.known {
		problems = append(problems, fmt.Sprintf(
			"version %q не тег, не dev-описание, не sha и не unknown", stamp.Version))
	}
	switch stamp.Channel {
	case "copy", "link", "unknown":
	default:
		problems = append(problems, fmt.Sprintf("channel %q вне copy/link/unknown", stamp.Channel))
	}
	if strings.TrimSpace(stamp.Layout) == "" {
		problems = append(problems, "layout пуст")
	}
	for _, name := range stamp.Packages {
		if !packageIDRe.MatchString(name) {
			problems = append(problems, fmt.Sprintf("id пакета %q", name))
		}
	}
	if _, err := time.Parse("2006-01-02", stamp.Date); err != nil {
		problems = append(problems, fmt.Sprintf("date %q не YYYY-MM-DD", stamp.Date))
	}
	return problems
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
