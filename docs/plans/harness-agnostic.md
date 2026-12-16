---
node_type: plan
title: harness-agnostic — один project-local корень установки
service: _platform
status: archived
unit: done
updated: 2026-12-16
links:
  relates_to: [core-kb.md, ../decisions/ontoship-core.md]
---

# harness-agnostic — один project-local корень установки

> Superseded: DSH-only. Установка — только DSH, project-local `.agents/skills`;
> общий корень для ZCode/Qoder не поддерживается. Действующие правила —
> [README](../../README.md), [harnesses.md](../reference/harnesses.md) и
> [scripts/install.sh](../../scripts/install.sh). План — история.

## Цель

Проект ставит ядро один раз, в `<project>/.agents/skills`, и zcode, DSH и Qoder
находят одни и те же три скилла. Глобальной установки нет, копий под каждый харнесс
нет, путей конкретного харнесса нет ни в скиллах, ни в управляемом блоке `AGENTS.md`.

## Критерии готовности

- **Г1.** `scripts/install.sh <project>` ставит `kb-search`, `kb-curate` и `init` в
   `<project>/.agents/skills`; повторный запуск ничего не меняет; `--check` выходит с
   кодом 0 на правильной установке и называет расхождение. Скрипт не пишет ни в
   `.dsh`, ни в `.zcode`, ни в `.qoder`. Install-режимы (`link`/`copy`) сами
   сносят legacy-симлинки, указывающие в `skills/` этого репозитория
   (legacy-корень целиком или отдельные бандлы), и печатают факт
   `removed legacy`; реальные каталоги бандлов ядра в legacy-корнях сносятся
   с предварительным архивом в `~/.dsh/state/ontoship/legacy-archive/` —
   отказ архивации останавливает снос и называется; реальные каталоги вне
   legacy-корней установщик не трогает; симлинк-корни и симлинк-base наружу
   не разыменовываются; симлинк не несёт локального контента — снос
   безопасен и обратим; `--pack`-установка legacy-корни не трогает.
- **Г2.** `--check` сообщает о старой записи `.dsh/skills`, `.zcode/skills` или
   `.qoder/skills`, которая ведёт в `skills/` этого репозитория, как о предупреждении;
   он её никогда не удаляет. В предупреждении названо, что `.dsh` с рангом 100 в DSH
   затеняет `.agents`. `--check` остаётся read-only: реальные legacy-копии
   называет warning'ом, ничего не удаляет; выведенные бандлы — прежний
   режим: назвать, не удалять.
- **Г3.** Ни один текст инструкции в `skills/*/SKILL.md` и ни один управляемый блок не
   называет корень харнесса: установленный путь движка —
   `.agents/skills/kb-search/gitmark.py`, а скилл находит движок рядом со своим
   `SKILL.md`. В движке `.dsh` и `.zcode` остаются только в legacy-`EXCLUDE_DIRS` и
   их тестах.
- **Г4.** Движок не индексирует установленную копию `.agents`; `.dsh` и `.zcode` остаются
   исключёнными, чтобы старые установки не засоряли корпус.
- **Г5.** `init` пишет `.agents/skills/` в `.gitignore` (четвёртая строка), сохраняет три
   строки KB и остаётся идемпотентным; управляемый блок остаётся дословным и
   нейтральным к харнессу.
- **Г6.** Этот репозиторий мигрирован: в `.agents/skills` три ссылки, `.dsh/skills` удалён,
   `AGENTS.md` несёт новый блок, `install.sh --check "$PWD"` возвращает 0.
- **Г7.** Свежая сессия Qoder и сессия DSH показывают `kb-search`, `kb-curate` и `init`;
   каталог workspace в zcode тоже. Если zcode нельзя запустить без графического
   интерфейса, тикет фиксирует ручную проверку или точный пробел; E2E не подделывается.
- **Г8.** `pytest` проходит, `lint --strict` чистый, `search "canon"` и
   `search "target test"` по-прежнему возвращают ожидаемые документы, `stat --json`
   разбирается, `map` пишет HTML.
- **Г9.** Runbook фиксирует новое состояние, стартовый промпт и оставшиеся пробелы
   харнессов; `core-kb.md` сохраняет историю и получает однострочную пометку о
   замене только для корня установки.

## Рамки

- `scripts/install.sh`, `tests/test_install.py` — назначение, `--check`,
  предупреждение о legacy-записях.
- `skills/kb-search/SKILL.md`, `skills/kb-curate/SKILL.md`, `skills/init/SKILL.md`,
  `skills/kb-search/gitmark.py` — переносимые пути, раздел про `AGENTS.md`, исключение
  `.agents`.
- `tests/test_skill_init.py`, `tests/test_engine.py`, `tests/conftest.py` — ожидаемый
  блок, тест внешнего пакета, тест исключений.
- `AGENTS.md` — перегенерируется через `init`, не правится руками внутри маркеров.
- `docs/reference/harnesses.md`, `docs/reference/README.md`, `docs/README.md` —
  матрица и её доказательства.
- `docs/plans/README.md`, `tickets/README.md` — индекс планов и состояние
  индекс.
- `.gitignore` — `.agents/skills/` (собственная установка проекта; для проектов её
  пишет `init`).
- Собственные `.agents/skills` этого репозитория и удаление его ссылок
  `.dsh/skills` — локальное состояние под gitignore.

## Ограничения

- Только project-local; никакой глобальной установки, никаких записей в `~/.agents`,
  `~/.dsh`, `~/.zcode` или `~/.qoder`; единственное исключение — state-архив
  legacy `~/.dsh/state/ontoship/legacy-archive` (решение оператора);
  миграция знаний из архива — отдельным проходом решением оператора.
- Одно каноническое тело скилла; копий под харнессы нет. Если однажды харнесс
  отвергнет `.agents/skills`, это будет новый план, а не адаптер, добавленный здесь.
- В этом юните скиллы не переименовываются: `kb-search`, `kb-curate`, `init`
  остаются. Коллизия имён с другим пакетом вне рамок; старые установки OntoShip
  удаляются, а не сосуществуют.
- Никаких новых инвариантов, реестров, инвентаря, provenance, Reel, аккордов приёмки
  и счётчиков issue. Движок остаётся одним файлом на Python stdlib.
- `vendor/` не трогаем; документация `ontoship-zcode` не копируется.
- Старый OntoShip в zcode удаляет оператор; этот юнит не удаляет и не переписывает
  глобальную или пользовательскую установку. Он описывает удаление.

## Контекст

`core-kb` выбрал `.dsh/skills`, когда DSH был единственной целью. Сам канон
нейтрален к харнессу: project-local установка, markdown + git, механизмы вместо
прозы. Этот план меняет канал установки, а не метод. Факты совместимости выше —
причина, по которой побеждает универсальный корень.

Справочник `harnesses` — durable-запись для трёх проверенных версий, и он
должен называть точные пути исходников и запасной вариант, когда настройка
выключена (Qoder `loadFromAgentsDirectory`).

### Факты

Durable-запись — `docs/reference/harnesses.md`; у каждого утверждения
ниже есть путь в коде или живая настройка, а не догадка.

- **DSH** читает `<project>/.dsh/skills` (ранг 100) и `<project>/.agents/skills`
  (ранг 200). Источник:
  `deepseek-harness/packages/skill/skill-filesystem/src/index.ts`. Старая запись в
  `.dsh` имеет ранг выше `.agents`, поэтому её нужно удалить, а не дублировать.
- **zcode 3.16.2** сканирует каждый корень workspace вверх по дереву на
  `.zcode/skills` и `.agents/skills`; оба варианта — кандидаты workspace. Доказательство:
  `app.asar`, `resolveAncestorWorkspaceRoots` → `getWorkspaceZcodeSkillRoot` /
  `getWorkspaceAgentsSkillRoot`, их потребляет сканирование workspace в `T3`.
- **Qoder 0.4.8** загружает `<cwd>/.agents/skills`, когда
  `skills.loadFromAgentsDirectory` равен true; в живом манифесте запуска стоит
  `true`. Пользовательский `~/.agents/skills` уже виден в этой сессии.
  Доказательство: `qoder-worker-runtime.obf.mjs`,
  `buildProjectSkillDirectorySet` / `resolveAgentSkillsDir`.
- Все три читают `AGENTS.md` в корне проекта: Qoder загружает `AGENTS.md` и файлы
  предков; `NodeContextSourceAdapter` в zcode разрешает `AGENTS.md` от рабочего
  каталога вверх; DSH загружает его из корня проекта.

## Решения

- Матрица совместимости становится `docs/reference/harnesses.md`, чтобы
  следующая сессия не выводила факты заново.
- Старый план `core-kb` остаётся историей. Его пункт о корне установки
  заменён; движок, скиллы, тесты и доказательства dogfood остаются в силе.
- Одного project-local корня `<project>/.agents/skills` достаточно; слой
  адаптеров для этих трёх харнессов не нужен.
- Только project-local; единственное исключение — state-архив legacy
  `~/.dsh/state/ontoship/legacy-archive` (решение оператора); миграция
  знаний из архива — отдельным проходом решением оператора.
