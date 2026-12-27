package main

import (
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

// supplyPackage carries the delivery steps of the engine. They are not a
// version transition package: every run installs the core and hands the init
// brief, whatever the ledger records (spec decision 2, Г6).
const supplyPackage = "supply"

// initBrief is the agent step of the delivery. The calling session executes
// the init skill, so the plugin gate and the role coverage check stay with the
// session that has the layout plugin (spec decision 2). The brief demands the
// exact pair of plugin tools and a plugin reload before roles_check, and names
// the reason of a refusal, so a refusal is never silence (spawn-fresh-layout
// Г5).
const initBrief = `init: исполни скилл init в вызывающей сессии и продолжи прогон.
1) Плагин раскладок: из инструментов плагина в сессии есть только spawn_role
и roles_check, других инструментов плагина нет. Нет их или есть другие
инструменты плагина — стоп: плагин старой версии, не перезагружен или не
установлен в профиль <профиль>. Поставь бандл плагина в профиль и перезагрузи
плагин в профиле или перезапусти процесс DSH, затем повтори проверку до
roles_check и продолжи upgrade apply --consumer <путь> --resume.
2) Покрытие ролей: вызови roles_check. Отказ «раскладка не настроена»
— стоп с этой причиной и указанием создать раскладку в панели. Пробел
покрытия или отказ ROLES_GAPS — стоп с названной причиной «непокрытые
роли: <роли>, профиль <профиль>, раскладка <раскладка>».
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
func supplySteps(root, consumer string, drift []string, channel string) ([]Step, error) {
	if channel == "" {
		detected, err := supplyChannel(root, consumer)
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
func supplyChannel(root, consumer string) (string, error) {
	stamp, err := readStamp(consumer)
	if err != nil {
		return "", err
	}
	return installChannel(root, consumer, stamp)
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
func installChannel(root, consumer string, stamp *Stamp) (string, error) {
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
	owned, err := ownedSkillNames(root)
	if err != nil {
		return "", err
	}
	links, dirs := 0, 0
	for _, entry := range entries {
		if !owned[entry.Name()] {
			continue
		}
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

// deliveryProblems names what the delivery cannot do: the install script and
// the layout plugin the init brief needs. The plugin gate itself stays with
// the calling session (decision 2); the engine refuses a brief nobody could
// fulfil instead of handing it silently. The layout lives in the host file
// and the role coverage belongs to init and roles_check: the engine reads no
// template and no matrix (layouts-panel-creation Г6).
func deliveryProblems(root string) []string {
	var problems []string
	if _, err := os.Stat(filepath.Join(root, "scripts", "install.sh")); err != nil {
		problems = append(problems,
			"поставка ядра: нет scripts/install.sh в чекауте продюсера")
	}
	pluginPackage := filepath.Join(root, "plugins", "dsh-ontoship", "package.json")
	if info, err := os.Stat(pluginPackage); err != nil || info.IsDir() {
		problems = append(problems,
			"бриф init: плагин dsh-ontoship не поставляется чекаутом продюсера — "+
				"нет plugins/dsh-ontoship/package.json")
	}
	return problems
}

// firstLine keeps the first line of a multi-line payload for the one-line
// reports: plan, dry-run and the unfinished run line.
func firstLine(text string) string {
	if index := strings.IndexByte(text, '\n'); index >= 0 {
		return text[:index]
	}
	return text
}
