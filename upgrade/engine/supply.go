package main

import (
	"fmt"
	"os"
	"path/filepath"
	"sort"
	"strings"

	"gopkg.in/yaml.v3"
)

// supplyPackage carries the delivery steps of the engine. They are not a
// version transition package: every run installs the core and hands the init
// brief, whatever the ledger records (spec decision 2, Г6).
const supplyPackage = "supply"

// initBrief is the agent step of the delivery. The calling session executes
// the init skill, so the plugin gate and the role coverage check stay with the
// session that has the layout plugin (spec decision 2); the brief names both
// checks and the named reason of a refusal, so a refusal is never silence.
const initBrief = `init: исполни скилл init в вызывающей сессии и продолжи прогон.
1) Плагин раскладок: в сессии есть spawn_role, spawn_batch_begin,
spawn_batch_end и roles_check. Нет хотя бы одного — стоп с названной
причиной «плагин dsh-ontoship не установлен в профиль <профиль>»; бандл
плагина лежит в чекауте продюсера: plugins/dsh-ontoship.
2) Покрытие ролей: вызови roles_check. Пробел покрытия или отказ
ROLES_GAPS — стоп с названной причиной «непокрытые роли: <роли>,
профиль <профиль>, раскладка <раскладка>».
3) init: блок ontoship в AGENTS.md, пять строк .gitignore,
issues/README.md.
4) Поле layout печати .agents/ontoship.json — активная раскладка из
roles_check.
Затем: upgrade apply --resume --profile <профиль> --roles-check
<результат roles_check>.`

// supplySteps are the delivery steps of a run. A drifted installed core is
// destructive to replace, so the run first asks the operator and only then
// removes the named entries; the install script follows, then the init brief.
// The channel of the installed core is kept: a copy install stays a copy, a
// link install stays a link (deliver, step 4: a channel changes on the
// operator's word, never silently).
func supplySteps(consumer string, drift []string, channel string) ([]Step, error) {
	if channel == "" {
		detected, err := supplyChannel(consumer)
		if err != nil {
			return nil, err
		}
		channel = detected
	}
	install := `"$UPGRADE_PRODUCER/scripts/install.sh"`
	if channel == "copy" {
		install += " --copy"
	}
	install += ` "$UPGRADE_CONSUMER"`
	var steps []Step
	if len(drift) > 0 {
		quoted := make([]string, 0, len(drift))
		for _, name := range drift {
			quoted = append(quoted, shellQuote(".agents/skills/"+name))
		}
		steps = append(steps,
			Step{
				Type: "ask",
				Payload: "Дрейф установленного ядра: байтовое расхождение с каноном — " +
					strings.Join(drift, ", ") + ". Удалить дрейфующие скиллы и поставить канон заново? " +
					"Ответ «нет» — стоп.",
				Expect:   "оператор разрешил удалить дрейф",
				Evidence: "scripts/install.sh",
			},
			Step{
				Type:     "run",
				Payload:  "rm -rf -- " + strings.Join(quoted, " "),
				Expect:   "дрейфующие скиллы удалены: " + strings.Join(drift, ", "),
				Evidence: "scripts/install.sh",
			},
		)
	}
	steps = append(steps,
		Step{
			Type:     "run",
			Payload:  install,
			Expect:   "ядро поставлено целевой версией",
			Evidence: "scripts/install.sh",
		},
		Step{
			Type:     "agent",
			Payload:  initBrief,
			Expect:   "бриф init исполнен: блок ontoship в AGENTS.md, строки .gitignore, issues/README.md",
			Evidence: "skills/init/SKILL.md",
		},
	)
	return steps, nil
}

// supplyChannel names the installed channel from the stamp and the tree.
func supplyChannel(consumer string) (string, error) {
	stamp, err := readStamp(consumer)
	if err != nil {
		return "", err
	}
	return installChannel(consumer, stamp)
}

// shellQuote wraps one path for the shell step payload.
func shellQuote(value string) string {
	return "'" + strings.ReplaceAll(value, "'", "'\\''") + "'"
}

// installChannel names the channel of the consumer's core. The tree is the
// fact: a link install is a symlink entry under .agents/skills, a copy install
// is a real directory. A consumer without the core takes the stamp's channel
// or, with no stamp either, the link default of a fresh install. A stamp and
// a tree that disagree, and a mixed tree, are a stop: the channel was changed
// outside deliver.
func installChannel(consumer string, stamp *Stamp) (string, error) {
	stamped := ""
	if stamp != nil && stamp.Channel != "" && stamp.Channel != "unknown" {
		stamped = stamp.Channel
	}
	entries, err := os.ReadDir(filepath.Join(consumer, ".agents", "skills"))
	if err != nil {
		if !os.IsNotExist(err) {
			return "", fmt.Errorf("установленное ядро: %w", err)
		}
		if stamped != "" {
			return stamped, nil
		}
		return "link", nil
	}
	links, dirs := 0, 0
	for _, entry := range entries {
		switch {
		case entry.Type()&os.ModeSymlink != 0:
			links++
		case entry.IsDir():
			dirs++
		}
	}
	channel := ""
	switch {
	case links > 0 && dirs > 0:
		return "", fmt.Errorf("канал поставки не определён: в .agents/skills " +
			"и ссылки, и каталоги — разбери установку (scripts/install.sh --check)")
	case links > 0:
		channel = "link"
	case dirs > 0:
		channel = "copy"
	}
	if channel == "" {
		if stamped != "" {
			return stamped, nil
		}
		return "link", nil
	}
	if stamped != "" && stamped != channel {
		return "", fmt.Errorf(
			"канал печати %s расходится с деревом (%s): смена канала — решение оператора, не молчаливая",
			stamped, channel)
	}
	return channel, nil
}

// pendingSupplyBrief reports whether the run still owes the init brief: the
// delivery checks below guard a brief the session has not executed yet.
func pendingSupplyBrief(run []runStep, journal *Journal) bool {
	// The run and the journal steps are built together; a mismatch is a broken
	// journal, and the delivery checks are the safe answer to it.
	if len(run) != len(journal.Steps) {
		return true
	}
	for index, step := range run {
		if step.Package == supplyPackage && step.Step.Type == "agent" &&
			journal.Steps[index].Status != "done" {
			return true
		}
	}
	return false
}

// deliveryProblems names what the delivery cannot do: the install script, the
// layout plugin the init brief needs, and a matrix with a role gap. The plugin
// gate itself stays with the calling session (decision 2); the engine refuses
// a brief nobody could fulfil instead of handing it silently.
//
// The matrix rules below (a role on a declared route, one role set in every
// layout) are the plugin's schema rules (plugins/dsh-ontoship/src/schema.ts,
// checkRoleSets and checkRoleRoutes). The engine repeats them on purpose: it
// is a Go binary that cannot load the plugin, and it must refuse a brief the
// session's roles_check would reject before the install touches the tree. The
// matrix itself stays one file, and the plugin owns its schema.
func deliveryProblems(root string) []string {
	var problems []string
	if _, err := os.Stat(filepath.Join(root, "scripts", "install.sh")); err != nil {
		problems = append(problems,
			"поставка ядра: нет scripts/install.sh в чекауте продюсера")
	}
	path := filepath.Join(root, "plugins", "dsh-ontoship", "layouts.example.yaml")
	data, err := os.ReadFile(path)
	if err != nil {
		return append(problems,
			"бриф init: плагин dsh-ontoship не поставляется чекаутом продюсера — "+
				"нет plugins/dsh-ontoship/layouts.example.yaml; покрытие ролей не проверить")
	}
	var matrix deliveryMatrix
	if err := yaml.Unmarshal(data, &matrix); err != nil {
		return append(problems,
			"бриф init: матрица раскладок не читается: "+err.Error())
	}
	if len(matrix.Layouts) == 0 {
		return append(problems,
			"бриф init: матрица раскладок пуста — покрытие ролей не проверить")
	}
	routes := map[string]bool{}
	for _, route := range matrix.Routes {
		routes[route.Name] = true
	}
	for _, layout := range matrix.Layouts {
		for _, role := range sortedRoles(layout.Roles) {
			switch route := layout.Roles[role]; {
			case route == "":
				problems = append(problems, fmt.Sprintf(
					"бриф init: пробел покрытия ролей — раскладка %s, роль %s без маршрута",
					layout.Name, role))
			case !routes[route]:
				problems = append(problems, fmt.Sprintf(
					"бриф init: пробел покрытия ролей — раскладка %s, роль %s ведёт на незаявленный маршрут %s",
					layout.Name, role, route))
			}
		}
	}
	// Every layout must carry the same role set (spec decision 18): a role one
	// layout drops is a hole the active layout may hit.
	reference := roleSet(matrix.Layouts[0].Roles)
	for _, layout := range matrix.Layouts[1:] {
		set := roleSet(layout.Roles)
		if missing := setDifference(reference, set); len(missing) > 0 {
			problems = append(problems, fmt.Sprintf(
				"бриф init: пробел покрытия ролей — раскладка %s не несёт роли: %s",
				layout.Name, strings.Join(missing, ", ")))
		}
		if extra := setDifference(set, reference); len(extra) > 0 {
			problems = append(problems, fmt.Sprintf(
				"бриф init: раскладка %s несёт роли вне набора: %s",
				layout.Name, strings.Join(extra, ", ")))
		}
	}
	return problems
}

// deliveryMatrix is the layout matrix the plugin ships: the routes it declares
// and the roles of every layout. Only the parts the delivery checks read are
// typed; the rest of the matrix belongs to the plugin.
type deliveryMatrix struct {
	Routes []struct {
		Name string `yaml:"name"`
	} `yaml:"routes"`
	Layouts []struct {
		Name  string            `yaml:"name"`
		Roles map[string]string `yaml:"roles"`
	} `yaml:"layouts"`
}

// sortedRoles lists the role names of a layout in a stable order.
func sortedRoles(roles map[string]string) []string {
	names := make([]string, 0, len(roles))
	for role := range roles {
		names = append(names, role)
	}
	sort.Strings(names)
	return names
}

// roleSet is the set of roles a layout carries.
func roleSet(roles map[string]string) map[string]bool {
	set := make(map[string]bool, len(roles))
	for role := range roles {
		set[role] = true
	}
	return set
}

// setDifference returns the sorted members of left that are not in right.
func setDifference(left, right map[string]bool) []string {
	var difference []string
	for name := range left {
		if !right[name] {
			difference = append(difference, name)
		}
	}
	sort.Strings(difference)
	return difference
}

// firstLine keeps the first line of a multi-line payload for the one-line
// reports: plan, dry-run and the unfinished run line.
func firstLine(text string) string {
	if index := strings.IndexByte(text, '\n'); index >= 0 {
		return text[:index]
	}
	return text
}
