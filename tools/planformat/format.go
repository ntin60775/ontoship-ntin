package main

import (
	"fmt"
	"io"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strings"
)

// requiredSections is the canonical order of the level-2 headings.
var requiredSections = []string{
	"Цель",
	"Критерии готовности",
	"Рамки",
	"Ограничения",
	"Контекст",
	"Решения",
}

// excludedSpecs is the explicit full-removal list; status archived or
// deprecated excludes a spec as well.
var excludedSpecs = map[string]bool{
	"entry-and-continuity": true,
	"core-team-boundaries": true,
	"review-slices":        true,
}

var isoDate = regexp.MustCompile(`\b[0-9]{4}-[0-9]{2}-[0-9]{2}(?:T[0-9]{2}:[0-9]{2}(?::[0-9]{2}(?:\.[0-9]+)?)?(?:Z|[+-][0-9]{2}:[0-9]{2})?)?\b`)

const (
	exitOK      = 0
	exitBadSpec = 1
	exitRefuse  = 2
)

type specFile struct {
	path     string
	rel      string
	text     string
	excluded bool
}

type heading struct {
	name string
	line int
}

type violation struct {
	line    int
	message string
}

func refuse(stderr io.Writer, message string) int {
	fmt.Fprintf(stderr, "planformat: отказ: %s\n", message)
	return exitRefuse
}

func required(name string) bool {
	for _, section := range requiredSections {
		if section == name {
			return true
		}
	}
	return false
}

func splitLines(text string) ([]string, bool) {
	finalNewline := strings.HasSuffix(text, "\n")
	return strings.Split(strings.TrimSuffix(text, "\n"), "\n"), finalNewline
}

func joinLines(lines []string, finalNewline bool) string {
	text := strings.Join(lines, "\n")
	if finalNewline {
		text += "\n"
	}
	return text
}

func trimTrailingBlank(lines []string) []string {
	for len(lines) > 0 && strings.TrimSpace(lines[len(lines)-1]) == "" {
		lines = lines[:len(lines)-1]
	}
	return lines
}

// frontmatter returns the frontmatter lines and the first body line index.
func frontmatter(text string) ([]string, int) {
	lines, _ := splitLines(text)
	if len(lines) == 0 || strings.TrimSpace(lines[0]) != "---" {
		return nil, 0
	}
	for i := 1; i < len(lines); i++ {
		if strings.TrimSpace(lines[i]) == "---" {
			return lines[1:i], i + 1
		}
	}
	return nil, 0
}

func status(text string) string {
	meta, _ := frontmatter(text)
	for _, line := range meta {
		trim := strings.TrimSpace(line)
		if !strings.HasPrefix(trim, "status:") {
			continue
		}
		value := strings.TrimSpace(strings.TrimPrefix(trim, "status:"))
		return strings.Trim(value, `"'`)
	}
	return ""
}

func excluded(name, text string) bool {
	if excludedSpecs[strings.TrimSuffix(name, ".md")] {
		return true
	}
	switch status(text) {
	case "archived", "deprecated":
		return true
	}
	return false
}

func loadSpecs(project string) ([]specFile, error) {
	plans := filepath.Join(project, "docs", "plans")
	info, err := os.Stat(plans)
	if err != nil {
		return nil, fmt.Errorf("нет каталога docs/plans в %s: %v", project, err)
	}
	if !info.IsDir() {
		return nil, fmt.Errorf("docs/plans в %s — не каталог", project)
	}
	entries, err := os.ReadDir(plans)
	if err != nil {
		return nil, fmt.Errorf("отказ чтения %s: %v", plans, err)
	}
	var specs []specFile
	for _, entry := range entries {
		if entry.IsDir() || !strings.HasSuffix(entry.Name(), ".md") ||
			entry.Name() == "README.md" {
			continue
		}
		path := filepath.Join(plans, entry.Name())
		data, err := os.ReadFile(path)
		if err != nil {
			return nil, fmt.Errorf("отказ чтения %s: %v", path, err)
		}
		rel, err := filepath.Rel(project, path)
		if err != nil {
			return nil, fmt.Errorf("отказ пути %s: %v", path, err)
		}
		text := string(data)
		specs = append(specs, specFile{
			path:     path,
			rel:      filepath.ToSlash(rel),
			text:     text,
			excluded: excluded(entry.Name(), text),
		})
	}
	sort.Slice(specs, func(i, j int) bool { return specs[i].rel < specs[j].rel })
	return specs, nil
}

// parseHeadings collects level-2 headings outside fenced code blocks. A
// fence closes only with the same marker (``` or ~~~) that opened it.
func parseHeadings(lines []string) []heading {
	var headings []heading
	fence := ""
	for i, line := range lines {
		trim := strings.TrimSpace(line)
		if fence == "" {
			if strings.HasPrefix(trim, "```") {
				fence = "```"
				continue
			}
			if strings.HasPrefix(trim, "~~~") {
				fence = "~~~"
				continue
			}
		} else {
			if strings.HasPrefix(trim, fence) {
				fence = ""
			}
			continue
		}
		if strings.HasPrefix(trim, "## ") {
			headings = append(headings, heading{
				name: strings.TrimSpace(strings.TrimPrefix(trim, "## ")),
				line: i,
			})
		}
	}
	return headings
}

func validate(text string) []violation {
	lines, _ := splitLines(text)
	headings := parseHeadings(lines)
	var out []violation
	present := make(map[string][]int)
	for _, h := range headings {
		if h.name == "Готово" {
			out = append(out, violation{
				line:    h.line + 1,
				message: "неканоническое имя раздела «Готово»; ожидается «Критерии готовности»",
			})
			continue
		}
		if required(h.name) {
			present[h.name] = append(present[h.name], h.line)
		}
	}
	for _, name := range requiredSections {
		lines := present[name]
		if len(lines) == 0 {
			out = append(out, violation{
				line:    1,
				message: fmt.Sprintf("нет обязательного раздела «%s»", name),
			})
			continue
		}
		for _, line := range lines[1:] {
			out = append(out, violation{
				line:    line + 1,
				message: fmt.Sprintf("повтор обязательного раздела «%s»", name),
			})
		}
	}
	prevLine, prevName := -1, ""
	for _, name := range requiredSections {
		lines := present[name]
		if len(lines) == 0 {
			continue
		}
		line := lines[0]
		if prevLine >= 0 && line < prevLine {
			out = append(out, violation{
				line:    line + 1,
				message: fmt.Sprintf("нарушен порядок разделов: «%s» должен идти после «%s»", name, prevName),
			})
		}
		if line > prevLine {
			prevLine, prevName = line, name
		}
	}
	_, bodyStart := frontmatter(text)
	for i := bodyStart; i < len(lines); i++ {
		if match := isoDate.FindString(lines[i]); match != "" {
			out = append(out, violation{
				line:    i + 1,
				message: fmt.Sprintf("ISO-дата в теле: %s", match),
			})
		}
	}
	return out
}

func runCheck(project string, stdout, stderr io.Writer) int {
	specs, err := loadSpecs(project)
	if err != nil {
		return refuse(stderr, err.Error())
	}
	checked, skipped, found := 0, 0, false
	for _, spec := range specs {
		if spec.excluded {
			skipped++
			continue
		}
		checked++
		for _, v := range validate(spec.text) {
			found = true
			fmt.Fprintf(stdout, "%s:%d: %s\n", spec.rel, v.line, v.message)
		}
	}
	if checked == 0 && len(specs) > 0 {
		return refuse(stderr, fmt.Sprintf(
			"нет проверяемых спек (проверено 0, исключено %d)", skipped))
	}
	fmt.Fprintf(stdout, "проверено %d, исключено %d\n", checked, skipped)
	if found {
		return exitBadSpec
	}
	return exitOK
}

func nextHeadingLine(headings []heading, after int) int {
	for _, h := range headings {
		if h.line > after {
			return h.line
		}
	}
	return -1
}

func appendSection(lines, block []string) []string {
	lines = trimTrailingBlank(lines)
	if len(lines) > 0 {
		lines = append(lines, "")
	}
	return append(lines, block...)
}

func migrateText(text string) string {
	lines, finalNewline := splitLines(text)
	for _, h := range parseHeadings(lines) {
		if h.name == "Готово" {
			lines[h.line] = strings.Replace(lines[h.line], "## Готово", "## Критерии готовности", 1)
		}
	}
	headings := parseHeadings(lines)
	var decisions []int
	for _, h := range headings {
		if h.name == "Решения" {
			decisions = append(decisions, h.line)
		}
	}
	switch len(decisions) {
	case 0:
		lines = appendSection(lines, []string{"## Решения"})
	case 1:
		start := decisions[0]
		end := nextHeadingLine(headings, start)
		if end != -1 {
			block := trimTrailingBlank(lines[start:end])
			prefix := trimTrailingBlank(lines[:start])
			if len(prefix) > 0 && end < len(lines) {
				prefix = append(prefix, "")
			}
			rest := make([]string, 0, len(prefix)+len(lines)-end)
			rest = append(rest, prefix...)
			rest = append(rest, lines[end:]...)
			lines = appendSection(rest, block)
		}
	default:
		// Duplicate exact headings are content, not mechanical formatting:
		// check names them and the agent resolves them.
	}
	return joinLines(lines, finalNewline)
}

func runMigrate(project string, stdout, stderr io.Writer) int {
	specs, err := loadSpecs(project)
	if err != nil {
		return refuse(stderr, err.Error())
	}
	checked, changed := 0, 0
	for _, spec := range specs {
		if spec.excluded {
			continue
		}
		checked++
		migrated := migrateText(spec.text)
		if migrated == spec.text {
			continue
		}
		if err := os.WriteFile(spec.path, []byte(migrated), 0o644); err != nil {
			return refuse(stderr, fmt.Sprintf("отказ записи %s: %v", spec.rel, err))
		}
		changed++
	}
	if checked == 0 && len(specs) > 0 {
		return refuse(stderr, "нет проверяемых спек")
	}
	manual := 0
	for _, spec := range specs {
		if spec.excluded {
			continue
		}
		data, err := os.ReadFile(spec.path)
		if err != nil {
			return refuse(stderr, fmt.Sprintf("отказ чтения %s: %v", spec.rel, err))
		}
		problems := validate(string(data))
		if len(problems) == 0 {
			continue
		}
		manual++
		for _, v := range problems {
			fmt.Fprintf(stdout, "%s:%d: %s\n", spec.rel, v.line, v.message)
		}
	}
	fmt.Fprintf(stdout, "изменено %d, оставлено ручных %d\n", changed, manual)
	return exitOK
}
