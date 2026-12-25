# Проекционная валидация: окружение

member: proj-environment
маршрут: minimax-high (провайдер minimax-deepseek, модель DeepSeek-Flash)
уровень: high
проекция: окружение
статус: находки есть — 4

## Проверено

- База: коммит `2a8b6fb`, `unit: open`.
- Node `v24.22.3`. `npm test` в `plugins/dsh-ontoship` — 148 тестов, 0 ошибок. Скрипт `test` — `node test/run.ts`, TypeScript идёт без сборки.
- Go `go1.27.1`. `upgrade/engine/go.mod` — `go 1.27.1`, `vendor/` содержит `gopkg.in/yaml.v3 v3.0.1`. `go test ./...` в `upgrade/engine` — код 0, 5.3 с.
- Python `3.13.5`, pytest `9.1.1`. Все семь тестовых файлов из Г5 есть в `tests/`.
- Полный `python3 -m pytest -q` — `1 failed, 1312 passed` (см. находку 1).
- `tools/planformat` — `go 1.27.1`; `go run ./tools/planformat check .` — код 0 (48 проверено, 5 исключено).
- Линтер KB: `skills/kb-search/gitmark.py` и `.agents/skills/kb-search/gitmark.py` — один файл через симлинк. `python3 skills/kb-search/gitmark.py lint --strict` — код 0, «✓ чисто».
- Тег и реестр: последний тег `v5.0.0`, последняя запись `upgrade/ledger.yaml` — `v5.0.0`.
- Восемь закрытых спек из Г5 есть, у всех `unit: done`. Открыт только `spawn-fresh-layout.md`.
- Ссылки `spawn_batch` в `tests/*.py` — ровно шесть файлов из Г5. В `upgrade/engine` — только `supply.go` и `supply_test.go`.
- Профиль `web`: `~/.dsh/profiles/web/package.json` ставит `dsh-ontoship` ссылкой на `plugins/dsh-ontoship` продюсера. Раскладка — `~/.dsh/ontoship/layouts.yaml`, активная раскладка `fresh-minimax`, пул `[q38, minimax-high]`.
- DSH — `0.3.0-rc.2`; `engines.dsh` плагина — `^0.3.0-0`.
- В PATH нет `dsh`, `planformat`, `upgrade`. `gitmark.py` лежит без права исполнения.

## Находки

### Находка 1 — P2

- Место: `docs/plans/README.md:56`; `tests/test_no_session_state.py:250-253`; `docs/plans/spawn-fresh-layout.md:146-159` (Г5) и `:189-195` (Г6).
- Утверждение: полный `pytest` на базе красный. Строка индекса плана `spawn-fresh-layout` несёт прозу. Тест требует одну ссылку без прозы. Спека требует полный `pytest` с кодом 0 и не называет эту правку.
- Доказательство: `python3 -m pytest -q` даёт `FAILED tests/test_no_session_state.py::test_plans_index_shape`, итог `1 failed, 1312 passed`. Строку добавил коммит `5515218`. `_index_errors` печатает `index line 56 is not one plan link`.
- Что править: уберите хвост « — свежее чтение `layouts.yaml` в `spawn_role` и снятие пачек» из строки 56. Добавьте правку в рамки группы 3 или в Г5. Проверьте полный `pytest` с кодом 0.

### Находка 2 — P3

- Место: `docs/plans/spawn-fresh-layout.md:189-195` (Г6).
- Утверждение: доказательство Г6 называет `planformat check` и `gitmark.py lint --strict` без пути и сборки. В PATH нет `planformat`, `gitmark.py` и `upgrade`. `planformat` собирается из `tools/planformat`. `gitmark.py` лежит в `skills/kb-search/` и в `.agents/skills/kb-search/` (симлинк), права без исполнения. Бинарь `upgrade` собирается из `upgrade/engine`.
- Доказательство: `command -v planformat` и `command -v upgrade` пусты. `go run ./tools/planformat check .` даёт код 0. `python3 skills/kb-search/gitmark.py lint --strict` даёт «✓ чисто». `go run ./upgrade/engine verify --release` даёт `verify: ok`. `go test ./...` в `upgrade/engine` зелёный.
- Что править: запишите точные команды. Формат: `go run ./tools/planformat check .`. Линтер: `python3 skills/kb-search/gitmark.py lint --strict`. Выпуск: `go run ./upgrade/engine verify --release`. Оба пути `gitmark.py` верны: `.agents/skills` — симлинк на `skills`.

### Находка 3 — P3

- Место: `skills/deliver/SKILL.md:80-84`; `docs/plans/spawn-fresh-layout.md:143-146`.
- Утверждение: deliver ставит плагин командой `dsh plugin --profile <профиль> add <каталог бандла>`. В этом хосте нет исполняемого `dsh` в PATH. DSH запущен из исходников: `node --import tsx/esm apps/cli/src/bin.ts web --no-open`.
- Доказательство: `command -v dsh` пуст в текущей и login-оболочке. Процесс сервера — pid 3530134 с этой командой. Профиль `web` уже содержит `dsh-ontoship` ссылкой на каталог плагина продюсера.
- Что править: при правке deliver в Г5 назовите фактический вызов этого хоста. Например, `npm run dsh -- plugin --profile <профиль> add <каталог>` из чекаута DSH. Либо запишите требование наличия CLI `dsh`. Место доставки назовите: профиль `web`, `~/.dsh/profiles/web`.

### Находка 4 — P3, вне проекции

- Место: `docs/plans/spawn-fresh-layout.md:143-159` (Г5 и его доказательство).
- Утверждение: Г5 требует явно записать перезагрузку плагина или профиля хоста. Доказательство Г5 не проверяет эту запись командой или тестом. Сейчас `skills/deliver/SKILL.md` и `docs/ops/upgrade.md` не упоминают перезагрузку.
- Доказательство: `grep -n "перезагруз" skills/deliver/SKILL.md docs/ops/upgrade.md` даёт пустой вывод. В доказательстве Г5 есть grep по снятым инструментам, `pytest`, `go test` и чтение восьми спек.
- Что править: добавьте в доказательство проверку `grep -n "перезагруз" skills/deliver/SKILL.md docs/ops/upgrade.md` с непустым выводом. Либо добавьте контрактный тест.
