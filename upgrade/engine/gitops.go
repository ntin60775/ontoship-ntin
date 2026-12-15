package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
)

// git runs a git command in dir.
func git(dir string, args ...string) (string, error) {
	cmd := exec.Command("git", append([]string{"-C", dir}, args...)...)
	var stdout, stderr bytes.Buffer
	cmd.Stdout = &stdout
	cmd.Stderr = &stderr
	if err := cmd.Run(); err != nil {
		return stdout.String(), fmt.Errorf("git %s: %v: %s",
			strings.Join(args, " "), err, strings.TrimSpace(stderr.String()))
	}
	return stdout.String(), nil
}

// dirtyPaths lists the consumer's uncommitted changes; empty means clean.
func dirtyPaths(consumer string) ([]string, error) {
	out, err := git(consumer, "status", "--porcelain")
	if err != nil {
		return nil, err
	}
	var paths []string
	for _, line := range strings.Split(strings.TrimRight(out, "\n"), "\n") {
		if strings.TrimSpace(line) == "" {
			continue
		}
		path := strings.TrimSpace(line[3:])
		if index := strings.LastIndex(path, " -> "); index >= 0 {
			path = path[index+4:]
		}
		// The run lock lives in the consumer tree and is never committed:
		// it is not part of the state the engine compares.
		if path == filepath.Join(".agents", "upgrade", "lock") {
			continue
		}
		paths = append(paths, path)
	}
	return paths, nil
}

// requireCleanTree stops before the first step on a dirty consumer tree:
// the engine commits only its own paths, so unknown changes would be
// indistinguishable from its own.
func requireCleanTree(consumer string) error {
	paths, err := dirtyPaths(consumer)
	if err != nil {
		return err
	}
	if len(paths) > 0 {
		return fmt.Errorf("грязное дерево потребителя: %s", strings.Join(paths, ", "))
	}
	return nil
}

// requireWorkBranch stops on a consumer without git or on detached HEAD: the
// journal, the per-package commit and --abort need a working branch.
func requireWorkBranch(consumer string) (string, error) {
	if _, err := os.Stat(filepath.Join(consumer, ".git")); err != nil {
		return "", fmt.Errorf("потребитель без git: %s", consumer)
	}
	branch, err := git(consumer, "rev-parse", "--abbrev-ref", "HEAD")
	if err != nil {
		return "", err
	}
	branch = strings.TrimSpace(branch)
	if branch == "HEAD" {
		return "", fmt.Errorf("detached HEAD потребителя: нужна рабочая ветка")
	}
	return branch, nil
}

// head returns the consumer's current commit.
func head(consumer string) (string, error) {
	out, err := git(consumer, "rev-parse", "HEAD")
	if err != nil {
		return "", err
	}
	return strings.TrimSpace(out), nil
}

// commitPaths commits exactly the named paths, if any; nothing to commit is
// not an error.
func commitPaths(consumer, message string, paths []string) error {
	if len(paths) == 0 {
		return nil
	}
	args := append([]string{"add", "--"}, paths...)
	if _, err := git(consumer, args...); err != nil {
		return err
	}
	staged, err := git(consumer, "diff", "--cached", "--name-only")
	if err != nil {
		return err
	}
	if strings.TrimSpace(staged) == "" {
		return nil
	}
	_, err = git(consumer, "commit", "-m", message)
	return err
}

// writeJSON writes an indented JSON document.
func writeJSON(path string, value any) error {
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		return err
	}
	data, err := json.MarshalIndent(value, "", "  ")
	if err != nil {
		return err
	}
	data = append(data, '\n')
	return os.WriteFile(path, data, 0o644)
}

// readJSON decodes a JSON document; a missing file returns fs.ErrNotExist.
func readJSON(path string, value any) error {
	data, err := os.ReadFile(path)
	if err != nil {
		return err
	}
	return json.Unmarshal(data, value)
}
