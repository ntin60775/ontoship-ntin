package main

import (
	"fmt"
	"sort"
	"strings"
)

// isShippedSurface reports whether a repository path belongs to the shipped
// surface of the method: skills, the layout plugin, the installer, the
// upgrade engine and its packages, the stamp schema and the planformat
// sources. Test files and test/fixture directories are not shipped.
func isShippedSurface(path string) bool {
	if strings.HasSuffix(path, "_test.go") {
		return false
	}
	segments := strings.Split(path, "/")
	for _, segment := range segments[:len(segments)-1] {
		if segment == "test" || segment == "testdata" {
			return false
		}
	}
	switch {
	case strings.HasPrefix(path, "skills/"):
		return true
	case strings.HasPrefix(path, "plugins/dsh-ontoship/"):
		return true
	case path == "scripts/install.sh":
		return true
	case strings.HasPrefix(path, "upgrade/engine/"):
		return true
	case strings.HasPrefix(path, "upgrade/packages/"):
		return true
	case path == "upgrade/stamp.schema.json":
		return true
	case strings.HasPrefix(path, "tools/planformat/"):
		return true
	}
	return false
}

// surfaceCommit is a commit of the range after the last released tag that
// changes at least one shipped path.
type surfaceCommit struct {
	Hash  string
	Paths []string
}

// isAncestor reports whether ancestor is the same commit as descendant or
// an ancestor of it in the commit graph.
func isAncestor(root, ancestor, descendant string) (bool, error) {
	result, err := runGit(root, "merge-base", "--is-ancestor", ancestor, descendant)
	if err != nil {
		return false, err
	}
	if result.Code == 0 {
		return true, nil
	}
	if result.Code == 1 {
		return false, nil
	}
	return false, fmt.Errorf("git merge-base --is-ancestor %s %s: exit status %d: %s",
		ancestor, descendant, result.Code, result.Stderr)
}

// semverTags orders the given tags by their SemVer part; tags that are not
// SemVer are ignored.
func semverTags(tags []string) []string {
	type tagged struct {
		name    string
		version [3]int
	}
	var parsed []tagged
	for _, tag := range tags {
		version, ok := parseSemver(tag)
		if !ok {
			continue
		}
		parsed = append(parsed, tagged{name: tag, version: version})
	}
	sort.Slice(parsed, func(i, j int) bool {
		return semverLess(parsed[i].version, parsed[j].version)
	})
	names := make([]string, 0, len(parsed))
	for _, item := range parsed {
		names = append(names, item.name)
	}
	return names
}

// surfaceCommits lists the commits after lastTag up to HEAD that change a
// shipped path; the changed paths of a commit are kept for the named reason.
func surfaceCommits(root, lastTag string) ([]surfaceCommit, error) {
	// -m shows a merge commit against every parent, so a surface edit made
	// by the merge itself is a change too; the quoted-path escaping is off
	// so a non-ASCII path is matched as the path it is.
	out, err := git(root, "-c", "core.quotePath=false", "log", "-m",
		"--name-only", "--no-renames",
		"--format=UPGRADE-COMMIT:%H", lastTag+"..HEAD", "--")
	if err != nil {
		return nil, err
	}
	var commits []surfaceCommit
	indexByHash := map[string]int{}
	current := -1
	for _, line := range strings.Split(out, "\n") {
		line = strings.TrimSpace(line)
		if line == "" {
			continue
		}
		if strings.HasPrefix(line, "UPGRADE-COMMIT:") {
			hash := strings.TrimPrefix(line, "UPGRADE-COMMIT:")
			index, ok := indexByHash[hash]
			if !ok {
				index = len(commits)
				indexByHash[hash] = index
				commits = append(commits, surfaceCommit{Hash: hash})
			}
			current = index
			continue
		}
		if current < 0 || !isShippedSurface(line) {
			continue
		}
		commits[current].Paths = appendUnique(commits[current].Paths, line)
	}
	var changed []surfaceCommit
	for _, commit := range commits {
		if len(commit.Paths) > 0 {
			changed = append(changed, commit)
		}
	}
	return changed, nil
}

// appendUnique adds a path once, keeping the first-seen order.
func appendUnique(paths []string, path string) []string {
	for _, seen := range paths {
		if seen == path {
			return paths
		}
	}
	return append(paths, path)
}

// recordCommit finds the commit that introduced version into
// upgrade/ledger.yaml in the history of HEAD: the added ledger line of the
// record names it. A merge commit is shown against every parent (-m), so a
// record added in the merge is visible; when several commits show the same
// added line (a merge recounting the record of its parent), the oldest one
// that is an ancestor of the rest is the record commit. An empty result
// means the record is not committed in the history of HEAD.
func recordCommit(root, version string) (string, error) {
	out, err := git(root, "log", "-m", "--format=UPGRADE-COMMIT:%H", "-p", "--",
		"upgrade/ledger.yaml")
	if err != nil {
		return "", err
	}
	var matches []string
	seen := map[string]bool{}
	current := ""
	for _, line := range strings.Split(out, "\n") {
		if strings.HasPrefix(line, "UPGRADE-COMMIT:") {
			current = strings.TrimPrefix(line, "UPGRADE-COMMIT:")
			continue
		}
		if current == "" || !strings.HasPrefix(line, "+") || strings.HasPrefix(line, "+++") {
			continue
		}
		trimmed := strings.TrimSpace(strings.TrimPrefix(line, "+"))
		if !strings.HasPrefix(trimmed, "- version:") {
			continue
		}
		value := strings.TrimSpace(strings.TrimPrefix(trimmed, "- version:"))
		if strings.Trim(value, "\"'") == version && !seen[current] {
			seen[current] = true
			matches = append(matches, current)
		}
	}
	if len(matches) == 0 {
		return "", nil
	}
	if len(matches) == 1 {
		return matches[0], nil
	}
	for _, candidate := range matches {
		minimal := true
		for _, other := range matches {
			if candidate == other {
				continue
			}
			ancestor, err := isAncestor(root, candidate, other)
			if err != nil {
				return "", err
			}
			if !ancestor {
				minimal = false
				break
			}
		}
		if minimal {
			return candidate, nil
		}
	}
	return "", fmt.Errorf("несколько независимых коммитов добавляют версию %s в upgrade/ledger.yaml",
		version)
}

// shortHash keeps the commit name readable in a named stop.
func shortHash(hash string) string {
	if len(hash) > 12 {
		return hash[:12]
	}
	return hash
}

// SurfaceProblems is the release-gate rule for the shipped surface. From the
// last released tag reachable from HEAD to HEAD it finds the commits that
// change the shipped surface; when such a change exists, a ledger record
// with a version above that tag must be committed as the same commit or a
// descendant of every one of them. A tag set outside the history of HEAD
// stops the gate unless the ledger and the tags are both empty.
func SurfaceProblems(ledger *Ledger, root string, tags []string) []string {
	merged, err := git(root, "tag", "--merged", "HEAD")
	if err != nil {
		return []string{fmt.Sprintf("гейт выпуска: теги не читаются: %v", err)}
	}
	reachable := semverTags(strings.Fields(merged))
	if len(reachable) == 0 {
		if len(ledger.Versions) > 0 || len(tags) > 0 {
			return []string{
				"гейт выпуска: ни один выпущенный тег не достижим из HEAD — последний выпуск не определить",
			}
		}
		return nil
	}
	lastTag := reachable[len(reachable)-1]
	commits, err := surfaceCommits(root, lastTag)
	if err != nil {
		return []string{fmt.Sprintf(
			"гейт выпуска: изменения поставляемой поверхности после тега %s не читаются: %v",
			lastTag, err)}
	}
	if len(commits) == 0 {
		return nil
	}
	lastVersion, _ := parseSemver(lastTag)
	var record *LedgerRecord
	var recordVersion [3]int
	for index := range ledger.Versions {
		version, ok := parseSemver(ledger.Versions[index].Version)
		if !ok || !semverLess(lastVersion, version) {
			continue
		}
		if record == nil || semverLess(recordVersion, version) {
			record = &ledger.Versions[index]
			recordVersion = version
		}
	}
	if record == nil {
		return []string{fmt.Sprintf(
			"поставляемая поверхность изменена после тега %s, а записи версии выше него в реестре нет",
			lastTag)}
	}
	hash, err := recordCommit(root, record.Version)
	if err != nil {
		return []string{fmt.Sprintf(
			"гейт выпуска: запись %s: %v", record.Version, err)}
	}
	if hash == "" {
		return []string{fmt.Sprintf(
			"запись версии %s: коммит записи в upgrade/ledger.yaml не найден в истории HEAD",
			record.Version)}
	}
	var problems []string
	for _, commit := range commits {
		ok, err := isAncestor(root, commit.Hash, hash)
		if err != nil {
			problems = append(problems, fmt.Sprintf(
				"гейт выпуска: порядок записи %s не проверен: %v", record.Version, err))
			continue
		}
		if !ok {
			problems = append(problems, fmt.Sprintf(
				"запись версии %s (коммит %s) не потомок изменения поставляемой поверхности %s (%s)",
				record.Version, shortHash(hash), shortHash(commit.Hash),
				strings.Join(commit.Paths, ", ")))
		}
	}
	return problems
}
