package main

import (
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"syscall"
	"time"
)

// registrySchema is the contract of the consumer registry bundle. The engine
// writes an act into the existing registry; the schema itself stays the
// bundle's, action is a free string (decision 13, Г8).
const registrySchema = "consumer-registry/1"

// registryMissingGap names the absent registry carrier without creating one:
// the registry is the producer's file, started by deliver by the bundle rules.
const registryMissingGap = "акт upgrade: реестр потребителей не найден — акт не записан"

// registryUnknownConsumerGap names a consumer absent from the producer registry:
// the engine does not invent a registry entry, so it reports the gap instead.
const registryUnknownConsumerGap = "акт upgrade: потребитель не найден в реестре — акт не записан"

// consumerRegistry is the subset of consumer-registry/1 the act writer reads
// and changes. The identity and contract fields are kept so the document is
// written back whole; acceptance and notes are preserved verbatim.
type consumerRegistry struct {
	Schema     string             `json:"schema"`
	Machine    map[string]any     `json:"machine"`
	Project    map[string]any     `json:"project"`
	UpdatedAt  string             `json:"updated_at"`
	Consumers  []registryConsumer `json:"consumers"`
	DeployLog  []registryAct      `json:"deploy_log"`
	Acceptance []map[string]any   `json:"acceptance,omitempty"`
	Notes      string             `json:"notes,omitempty"`
}

type registryConsumer struct {
	Name    string `json:"name"`
	Kind    string `json:"kind"`
	Machine string `json:"machine,omitempty"`
	Path    string `json:"path,omitempty"`
	Version string `json:"version"`
	Since   string `json:"since,omitempty"`
	State   string `json:"state"`
	Note    string `json:"note,omitempty"`
}

type registryAct struct {
	At        string             `json:"at"`
	Actor     string             `json:"actor"`
	Action    string             `json:"action"`
	Consumer  string             `json:"consumer,omitempty"`
	From      string             `json:"from,omitempty"`
	To        string             `json:"to,omitempty"`
	Result    string             `json:"result"`
	Followups []registryFollowup `json:"followups,omitempty"`
}

type registryFollowup struct {
	Kind  string `json:"kind"`
	Owner string `json:"owner"`
	Done  bool   `json:"done"`
	Note  string `json:"note,omitempty"`
}

// registryPath is the producer's machine-local consumer registry.
func registryPath(root string) string {
	return filepath.Join(root, ".agents", "registry.local.json")
}

// validateUpgradeAct checks the successful act before the run writes the
// stamp and commits: missing facts or an unfilled layout must stop the run
// while the journal is still open, not after the update is committed.
func validateUpgradeAct(root, consumer, profile, rolesCheck, layout string) error {
	path := registryPath(root)
	if _, err := os.Stat(path); err != nil {
		if errors.Is(err, os.ErrNotExist) {
			return nil
		}
		return fmt.Errorf("реестр потребителей: %w", err)
	}
	var registry consumerRegistry
	if err := readJSON(path, &registry); err != nil {
		return fmt.Errorf("реестр потребителей %s: %w", path, err)
	}
	if registry.Schema != registrySchema {
		return fmt.Errorf("реестр потребителей %s: схема %q, ожидалась %s",
			path, registry.Schema, registrySchema)
	}
	if _, err := findConsumer(&registry, consumer); err != nil {
		return nil
	}
	if strings.TrimSpace(profile) == "" || strings.TrimSpace(rolesCheck) == "" {
		return fmt.Errorf("акт upgrade: не передан профиль или результат roles_check; " +
			"повтори apply --resume --profile <профиль> --roles-check <результат>")
	}
	if strings.TrimSpace(layout) == "" || layout == "unknown" {
		return fmt.Errorf("акт upgrade: поле layout печати .agents/ontoship.json " +
			"не заполнено; проставь активную раскладку из roles_check и повтори --resume")
	}
	return nil
}

// writeUpgradeAct records the engine update in the producer's consumer
// registry under flock, atomically. The registry is the producer's file; the
// engine reads it, updates the consumer on success and appends one act. A
// missing registry is a named gap, not a fallback carrier: no file is created.
// Result "failed" records a refused ask without moving the consumer version.
func writeUpgradeAct(root, consumer, target, profile, rolesCheck, layout, result string) (string, error) {
	path := registryPath(root)
	if _, err := os.Stat(path); err != nil {
		if errors.Is(err, os.ErrNotExist) {
			return registryMissingGap, nil
		}
		return "", fmt.Errorf("реестр потребителей: %w", err)
	}
	if result == "ok" {
		if err := validateUpgradeAct(root, consumer, profile, rolesCheck, layout); err != nil {
			return "", err
		}
	}
	lock, err := lockRegistry(path)
	if err != nil {
		return "", err
	}
	defer unlockRegistry(lock)
	var registry consumerRegistry
	if err := readJSON(path, &registry); err != nil {
		return "", fmt.Errorf("реестр потребителей %s: %w", path, err)
	}
	if registry.Schema != registrySchema {
		return "", fmt.Errorf("реестр потребителей %s: схема %q, ожидалась %s",
			path, registry.Schema, registrySchema)
	}
	index, err := findConsumer(&registry, consumer)
	if err != nil {
		return registryUnknownConsumerGap, nil
	}
	name := registry.Consumers[index].Name
	from := registry.Consumers[index].Version
	now := time.Now().Format(time.RFC3339)
	facts := fmt.Sprintf("профиль %s, раскладка %s, roles_check: %s",
		valueOr(profile, "не передан"), valueOr(layout, "не передана"), valueOr(rolesCheck, "не передан"))
	if result == "ok" {
		// A repeated resume after a successful act must not duplicate the act
		// or the note. The consumer version is already the target only when the
		// previous act was written but the run commit did not finish.
		if from == target && hasUpgradeAct(registry.DeployLog, name, target) {
			return "", nil
		}
		registry.UpdatedAt = now
		registry.Consumers[index].Version = target
		registry.Consumers[index].State = "active"
		registry.Consumers[index].Note = appendNote(registry.Consumers[index].Note,
			"Обновление движком upgrade: "+facts+".")
		registry.DeployLog = append(registry.DeployLog, registryAct{
			At:       now,
			Actor:    "upgrade",
			Action:   "upgrade",
			Consumer: name,
			From:     from,
			To:       target,
			Result:   "ok",
			Followups: []registryFollowup{{
				Kind:  "consumer-fresh-session",
				Owner: "consumer:" + name,
				Done:  false,
				Note:  fmt.Sprintf("Свежая сессия %s после %s: %s.", name, target, facts),
			}},
		})
	} else {
		registry.UpdatedAt = now
		registry.DeployLog = append(registry.DeployLog, registryAct{
			At:       now,
			Actor:    "upgrade",
			Action:   "upgrade",
			Consumer: name,
			From:     from,
			To:       target,
			Result:   result,
		})
	}
	if err := writeJSON(path, registry); err != nil {
		return "", fmt.Errorf("реестр потребителей %s: %w", path, err)
	}
	return "", nil
}

// findConsumer returns the index of the consumer entry by its path.
func findConsumer(registry *consumerRegistry, consumer string) (int, error) {
	for i := range registry.Consumers {
		if sameConsumerPath(registry.Consumers[i].Path, consumer) {
			return i, nil
		}
	}
	return -1, fmt.Errorf("потребитель %s не найден в реестре потребителей", consumer)
}

// sameConsumerPath compares a registry path with the resolved consumer path.
func sameConsumerPath(registered, consumer string) bool {
	if strings.TrimSpace(registered) == "" {
		return false
	}
	left, err := filepath.Abs(registered)
	if err != nil {
		return false
	}
	right, err := filepath.Abs(consumer)
	if err != nil {
		return false
	}
	return filepath.Clean(left) == filepath.Clean(right)
}

// hasUpgradeAct reports whether the history already records this successful
// update; a newer failed act does not hide it.
func hasUpgradeAct(acts []registryAct, consumer, target string) bool {
	for _, act := range acts {
		if act.Action == "upgrade" && act.Consumer == consumer &&
			act.To == target && act.Result == "ok" {
			return true
		}
	}
	return false
}

// appendNote keeps the previous note (history of acts in the registry) and
// adds one sentence.
func appendNote(note, sentence string) string {
	note = strings.TrimSpace(note)
	if note == "" {
		return sentence
	}
	return note + " " + sentence
}

// valueOr names an absent fact instead of hiding it as an empty string.
func valueOr(value, missing string) string {
	if strings.TrimSpace(value) == "" {
		return missing
	}
	return value
}

// lockRegistry takes the registry lock with the bundle's 10s wait. The lock
// file is the bundle's named sidecar; a lost lock is empty and ownerless.
func lockRegistry(path string) (*os.File, error) {
	lockPath := path + ".lock"
	file, err := os.OpenFile(lockPath, os.O_CREATE|os.O_RDWR, 0o644)
	if err != nil {
		return nil, fmt.Errorf("замок реестра %s: %w", lockPath, err)
	}
	deadline := time.Now().Add(10 * time.Second)
	for {
		err := syscall.Flock(int(file.Fd()), syscall.LOCK_EX|syscall.LOCK_NB)
		if err == nil {
			return file, nil
		}
		if !errors.Is(err, syscall.EWOULDBLOCK) {
			file.Close()
			return nil, fmt.Errorf("замок реестра %s: %w", lockPath, err)
		}
		if time.Now().After(deadline) {
			file.Close()
			return nil, fmt.Errorf("замок реестра занят: %s", lockPath)
		}
		time.Sleep(50 * time.Millisecond)
	}
}

func unlockRegistry(file *os.File) {
	if file == nil {
		return
	}
	syscall.Flock(int(file.Fd()), syscall.LOCK_UN)
	file.Close()
}
