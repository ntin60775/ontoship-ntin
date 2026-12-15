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

// writeUpgradeAct records the successful engine update in the producer's
// consumer registry under flock, atomically. The registry is the producer's
// file; the engine reads it, updates the consumer and appends one act. A
// missing registry is a named gap, not a fallback carrier: no file is created.
func writeUpgradeAct(root, consumer, target, profile, rolesCheck, layout string) error {
	path := registryPath(root)
	if _, err := os.Stat(path); err != nil {
		if errors.Is(err, os.ErrNotExist) {
			return nil
		}
		return fmt.Errorf("реестр потребителей: %w", err)
	}
	if strings.TrimSpace(profile) == "" || strings.TrimSpace(rolesCheck) == "" {
		return fmt.Errorf("акт upgrade: не передан профиль или результат roles_check; " +
			"повтори apply --resume --profile <профиль> --roles-check <результат>")
	}
	lock, err := lockRegistry(path)
	if err != nil {
		return err
	}
	defer unlockRegistry(lock)
	var registry consumerRegistry
	if err := readJSON(path, &registry); err != nil {
		return fmt.Errorf("реестр потребителей %s: %w", path, err)
	}
	if registry.Schema != registrySchema {
		return fmt.Errorf("реестр потребителей %s: схема %q, ожидалась %s",
			path, registry.Schema, registrySchema)
	}
	index := -1
	for i := range registry.Consumers {
		if sameConsumerPath(registry.Consumers[i].Path, consumer) {
			index = i
			break
		}
	}
	if index < 0 {
		return fmt.Errorf("реестр потребителей %s: потребитель %s не найден", path, consumer)
	}
	name := registry.Consumers[index].Name
	from := registry.Consumers[index].Version
	now := time.Now().Format(time.RFC3339)
	facts := fmt.Sprintf("профиль %s, раскладка %s, roles_check: %s", profile, layout, rolesCheck)
	registry.UpdatedAt = now
	registry.Consumers[index].Version = target
	registry.Consumers[index].State = "active"
	registry.Consumers[index].Note = appendNote(registry.Consumers[index].Note,
		"Обновление движком upgrade: "+facts+".")
	// A repeated resume after a successful act must not duplicate the act.
	if len(registry.DeployLog) == 0 || !sameUpgradeAct(registry.DeployLog[len(registry.DeployLog)-1],
		name, target) {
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
	}
	if err := writeJSON(path, registry); err != nil {
		return fmt.Errorf("реестр потребителей %s: %w", path, err)
	}
	return nil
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

// sameUpgradeAct reports whether the last act already records this update.
func sameUpgradeAct(act registryAct, consumer, target string) bool {
	return act.Action == "upgrade" && act.Consumer == consumer && act.To == target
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
