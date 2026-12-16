// Package main implements the producer-side upgrade engine.
//
// Package manifest schema (upgrade/packages/<id>/manifest.yaml):
//
//	id               package id, matches the directory name
//	kind             reconcile | migrate; required, no default
//	applies_when     list of state predicates; an empty list means always
//	on_inapplicable  skip | stop (default stop)
//	steps            non-empty list of steps
//
// A step has type run|check|ask|agent, the payload field named by its type,
// expect and evidence. A step without expect is an invalid manifest; both
// expect and evidence are required. evidence is a path relative to the
// producer checkout root.
package main

import (
	"bytes"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"regexp"
	"strings"

	"gopkg.in/yaml.v3"
)

var (
	semverRe = regexp.MustCompile(`^v(\d+)\.(\d+)\.(\d+)$`)
	idRe     = regexp.MustCompile(`^[a-z0-9][a-z0-9-]*$`)
)

// Manifest is a validated transition package manifest.
type Manifest struct {
	ID             string
	Kind           string
	AppliesWhen    []string
	OnInapplicable string
	Steps          []Step
}

// Step is one step of a transition package.
type Step struct {
	Type     string
	Payload  string
	Expect   string
	Evidence string
}

type rawManifest struct {
	ID             *string    `yaml:"id"`
	Kind           *string    `yaml:"kind"`
	AppliesWhen    *[]string  `yaml:"applies_when"`
	OnInapplicable *string    `yaml:"on_inapplicable"`
	Steps          *[]rawStep `yaml:"steps"`
}

type rawStep struct {
	Type     *string `yaml:"type"`
	Expect   *string `yaml:"expect"`
	Evidence *string `yaml:"evidence"`
	Run      *string `yaml:"run"`
	Check    *string `yaml:"check"`
	Ask      *string `yaml:"ask"`
	Agent    *string `yaml:"agent"`
}

func nonEmpty(value *string) bool {
	return value != nil && strings.TrimSpace(*value) != ""
}

// ParseManifest validates the manifest schema and returns the typed manifest.
func ParseManifest(data []byte) (*Manifest, error) {
	decoder := yaml.NewDecoder(bytes.NewReader(data))
	decoder.KnownFields(true)
	var raw rawManifest
	if err := decoder.Decode(&raw); err != nil {
		if errors.Is(err, io.EOF) {
			return nil, errors.New("manifest: empty manifest")
		}
		return nil, fmt.Errorf("manifest: %w", err)
	}
	var extra any
	if err := decoder.Decode(&extra); !errors.Is(err, io.EOF) {
		if err == nil {
			return nil, errors.New("manifest: expected a single YAML document")
		}
		return nil, fmt.Errorf("manifest: %w", err)
	}
	var problems []string
	if !nonEmpty(raw.ID) {
		problems = append(problems, "missing id")
	} else if !idRe.MatchString(*raw.ID) {
		problems = append(problems, fmt.Sprintf("id %q does not match [a-z0-9][a-z0-9-]*", *raw.ID))
	}
	kind := ""
	if !nonEmpty(raw.Kind) {
		problems = append(problems, "missing kind")
	} else {
		switch *raw.Kind {
		case "reconcile", "migrate":
			kind = *raw.Kind
		default:
			problems = append(problems, fmt.Sprintf(
				"kind %q is neither reconcile nor migrate", *raw.Kind))
		}
	}
	if raw.AppliesWhen == nil {
		problems = append(problems, "missing applies_when")
	} else {
		for _, predicate := range *raw.AppliesWhen {
			if strings.TrimSpace(predicate) == "" {
				problems = append(problems, "applies_when has an empty predicate")
			}
		}
	}
	onInapplicable := "stop"
	if raw.OnInapplicable != nil {
		switch *raw.OnInapplicable {
		case "skip", "stop":
			onInapplicable = *raw.OnInapplicable
		default:
			problems = append(problems, fmt.Sprintf(
				"on_inapplicable %q is neither skip nor stop", *raw.OnInapplicable))
		}
	}
	if raw.Steps == nil {
		problems = append(problems, "missing steps")
	} else if len(*raw.Steps) == 0 {
		problems = append(problems, "steps must not be empty")
	}
	var steps []Step
	if raw.Steps != nil {
		for index, rawStep := range *raw.Steps {
			step := index + 1
			if !nonEmpty(rawStep.Type) {
				problems = append(problems, fmt.Sprintf("step %d: missing type", step))
				continue
			}
			stepType := *rawStep.Type
			payloads := []struct {
				name  string
				value *string
			}{
				{"run", rawStep.Run},
				{"check", rawStep.Check},
				{"ask", rawStep.Ask},
				{"agent", rawStep.Agent},
			}
			var payload *string
			known := false
			for _, candidate := range payloads {
				if candidate.name == stepType {
					known = true
					payload = candidate.value
					continue
				}
				if candidate.value != nil {
					problems = append(problems, fmt.Sprintf(
						"step %d: %s payload on %s step", step, candidate.name, stepType))
				}
			}
			if !known {
				problems = append(problems, fmt.Sprintf(
					"step %d: unknown type %q (want run, check, ask or agent)", step, stepType))
				continue
			}
			before := len(problems)
			if !nonEmpty(payload) {
				problems = append(problems, fmt.Sprintf(
					"step %d: missing %s payload", step, stepType))
			}
			if !nonEmpty(rawStep.Expect) {
				problems = append(problems, fmt.Sprintf("step %d: missing expect", step))
			}
			if !nonEmpty(rawStep.Evidence) {
				problems = append(problems, fmt.Sprintf("step %d: missing evidence", step))
			}
			if len(problems) == before {
				steps = append(steps, Step{
					Type:     stepType,
					Payload:  *payload,
					Expect:   *rawStep.Expect,
					Evidence: *rawStep.Evidence,
				})
			}
		}
	}
	if len(problems) > 0 {
		return nil, fmt.Errorf("manifest: %s", strings.Join(problems, "; "))
	}
	manifest := &Manifest{
		ID:             *raw.ID,
		Kind:           kind,
		OnInapplicable: onInapplicable,
		Steps:          steps,
	}
	if raw.AppliesWhen != nil {
		manifest.AppliesWhen = append([]string{}, (*raw.AppliesWhen)...)
	}
	return manifest, nil
}

// ValidatePackage reads and validates the manifest of package id in the
// producer checkout rooted at root.
func ValidatePackage(root, id string) (*Manifest, error) {
	if !idRe.MatchString(id) {
		return nil, fmt.Errorf("package id %q does not match [a-z0-9][a-z0-9-]*", id)
	}
	if id == supplyPackage {
		return nil, fmt.Errorf("package id %q is reserved for the delivery steps", id)
	}
	manifestPath := filepath.Join(root, "upgrade", "packages", id, "manifest.yaml")
	data, err := os.ReadFile(manifestPath)
	if err != nil {
		return nil, fmt.Errorf("package %s: %w", id, err)
	}
	manifest, err := ParseManifest(data)
	if err != nil {
		return nil, fmt.Errorf("package %s: %w", id, err)
	}
	if manifest.ID != id {
		return nil, fmt.Errorf("package %s: manifest id is %q", id, manifest.ID)
	}
	return manifest, nil
}
