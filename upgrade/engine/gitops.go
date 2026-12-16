package main

import (
	"bytes"
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
)

// gitResult is the outcome of a git command: the exit code is data, not an
// execution failure.
type gitResult struct {
	Stdout string
	Stderr string
	Code   int
}

// runGit runs a git command in dir without turning a non-zero exit into an
// execution failure; callers that only need success use git.
func runGit(dir string, args ...string) (gitResult, error) {
	cmd := exec.Command("git", append([]string{"-C", dir}, args...)...)
	var stdout, stderr bytes.Buffer
	cmd.Stdout = &stdout
	cmd.Stderr = &stderr
	err := cmd.Run()
	result := gitResult{
		Stdout: stdout.String(),
		Stderr: strings.TrimSpace(stderr.String()),
	}
	if err == nil {
		return result, nil
	}
	var exitErr *exec.ExitError
	if errors.As(err, &exitErr) {
		result.Code = exitErr.ExitCode()
		return result, nil
	}
	return result, fmt.Errorf("git %s: %v: %s",
		strings.Join(args, " "), err, result.Stderr)
}

// git runs a git command in dir.
func git(dir string, args ...string) (string, error) {
	result, err := runGit(dir, args...)
	if err != nil {
		return result.Stdout, err
	}
	if result.Code != 0 {
		return result.Stdout, fmt.Errorf("git %s: exit status %d: %s",
			strings.Join(args, " "), result.Code, result.Stderr)
	}
	return result.Stdout, nil
}

// dirtyPaths lists the consumer's uncommitted changes without the engine's own
// files; empty means the state the engine compares is clean.
func dirtyPaths(consumer string) ([]string, error) {
	paths, err := dirtyPathsAll(consumer)
	if err != nil {
		return nil, err
	}
	var kept []string
	for _, path := range paths {
		if !engineOwned(path) {
			kept = append(kept, path)
		}
	}
	return kept, nil
}

// engineOwned are the paths the engine keeps in the consumer tree: the lock
// stays by design, the journal is committed with its package.
func engineOwned(path string) bool {
	return path == ".agents/upgrade/lock" || path == ".agents/upgrade/journal.json"
}

// dirtyPathsAll lists every uncommitted path exactly as git sees it.
func dirtyPathsAll(consumer string) ([]string, error) {
	// -uall lists untracked files one by one: a collapsed .agents/ entry would
	// hide the engine's files behind one directory line.
	out, err := git(consumer, "status", "--porcelain", "-uall")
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

// requireOwnChangesOnly allows --abort on the run's own changes and stops on
// anyone else's: BASE0 reset must not destroy a path the engine never wrote.
func requireOwnChangesOnly(consumer string, journal *Journal) error {
	paths, err := dirtyPaths(consumer)
	if err != nil {
		return err
	}
	own := map[string]bool{}
	for _, path := range journal.Touched {
		own[path] = true
	}
	var foreign []string
	for _, path := range paths {
		if !own[path] {
			foreign = append(foreign, path)
		}
	}
	if len(foreign) > 0 {
		return fmt.Errorf("чужие правки в дереве потребителя: %s", strings.Join(foreign, ", "))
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

// writeJSON writes an indented JSON document atomically: a temp file in the
// same directory then a rename, so a lost journal is never half-written.
func writeJSON(path string, value any) error {
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		return err
	}
	data, err := json.MarshalIndent(value, "", "  ")
	if err != nil {
		return err
	}
	data = append(data, '\n')
	temp, err := os.CreateTemp(filepath.Dir(path), ".tmp-*")
	if err != nil {
		return err
	}
	defer os.Remove(temp.Name())
	if _, err := temp.Write(data); err != nil {
		temp.Close()
		return err
	}
	if err := temp.Close(); err != nil {
		return err
	}
	if err := os.Chmod(temp.Name(), 0o644); err != nil {
		return err
	}
	return os.Rename(temp.Name(), path)
}

// readJSON decodes a JSON document; a missing file returns fs.ErrNotExist.
func readJSON(path string, value any) error {
	data, err := os.ReadFile(path)
	if err != nil {
		return err
	}
	return json.Unmarshal(data, value)
}
