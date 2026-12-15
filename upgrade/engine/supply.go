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
Затем: upgrade apply --resume.`

// supplySteps are the delivery steps of a run: the install script as a run
// step, then the init brief as an agent step. The channel of the stamp is
// kept: a copy install stays a copy, a fresh consumer gets the link default.
func supplySteps(consumer string) ([]Step, error) {
	stamp, err := readStamp(consumer)
	if err != nil {
		return nil, err
	}
	install := `"$UPGRADE_PRODUCER/scripts/install.sh"`
	if stamp != nil && stamp.Channel == "copy" {
		install += " --copy"
	}
	install += ` "$UPGRADE_CONSUMER"`
	return []Step{
		{
			Type:     "run",
			Payload:  install,
			Expect:   "ядро поставлено целевой версией",
			Evidence: "scripts/install.sh",
		},
		{
			Type:     "agent",
			Payload:  initBrief,
			Expect:   "бриф init исполнен: блок ontoship в AGENTS.md, строки .gitignore, issues/README.md",
			Evidence: "skills/init/SKILL.md",
		},
	}, nil
}

// pendingSupplyBrief reports whether the run still owes the init brief: the
// delivery checks below guard a brief the session has not executed yet.
func pendingSupplyBrief(run []runStep, journal *Journal) bool {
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
