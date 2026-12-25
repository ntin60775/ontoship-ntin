# Отчёт проекции «окружение»

- Маршрут: слот пула, четвёртый по кругу — minimax-high (minimax-deepseek/DeepSeek-Flash, high), раскладка `fresh-minimax`.
- Уровень: high (рассуждение); субагент глубины 1.
- Проекция: окружение — предположения о хосте, версиях, провайдерах, плагинах и путях.
- Статус: находки есть — 1 (P2).

## Находка Н1 — команда доказательства Г5 не даёт код 2 в названной форме

- Проекция: окружение.
- Приоритет: P2.
- Место: `docs/plans/criteria-class-and-runner.md`, критерий Г5, строки 88–90.
- Утверждение: доказательство требует «лог `upgrade verify --release` до постановки тега с кодом 2 и причиной «тега <tag> нет в git»».
- Доказательство: исполняемого `upgrade` в окружении нет. `command -v upgrade` пуст. `scripts/install.sh` Go-бинарь не ставит. Движок — Go-модуль `upgrade/engine` (`go.mod`: `go 1.27.1`). Реальные способы запуска: `cd upgrade/engine && go run . verify --release` или сборка бинаря. `go run` при `os.Exit(2)` возвращает оболочке код 1 (проверено на временной программе; в stderr печатается `exit status 2`). Собранный бинарь возвращает код 2. Значит, лог с кодом 2 оболочки в названной форме получить нельзя. Сейчас `go run . verify --release` даёт `verify: ok`, код 0. Текст причины записи без тега в коде есть: «запись %s: тега %s нет в git» (`upgrade/engine/ledger.go:231`).
- Что править: назвать в Г5 точную команду и шаг сборки. Например: собрать бинарь в `upgrade/engine` командой `go build -o <path> .`, запустить `<path> verify --release`, ожидать код 2 и названную причину. Либо принять `go run . verify --release` и требовать в логе строку `exit status 2` и причину, а не код 2 оболочки. Указать Go 1.27.1.

## Проверено без находок

- Хост: Linux, python3 3.13.5, pytest 9.1.1, go 1.27.1, git. `python3 -m pytest --collect-only` собирает 1285 тестов.
- Все пути спеки существуют: `skills/to-tickets/validate_criteria.py`, `skills/to-tickets/SKILL.md`, `skills/ship/references/review-panel.md`, `skills/ship/references/method-phases.md`, `docs/reference/review-roles.md`, `docs/decisions/ontoship-core.md`, `docs/plans/formal-convergence.md`, `tests/test_ticket_criteria.py`, `tests/test_skill_to_tickets.py`, `tests/test_canon_sync.py`, `upgrade/ledger.yaml`, `issues/44-criteria-validator-red-on-base-scope.md`.
- Последний тег и последняя запись реестра — `v3.6.0`; следующий MINOR — `v3.7.0`. `skills/**` входит в поставляемую поверхность (`upgrade/engine/surface.go`).
- `go test ./...` в `upgrade/engine` — ok (кэш). `go run . verify --release` — `verify: ok`, код 0.
- `gitmark.py lint --strict` — `✓ чисто`. Доступны обе копии: `skills/kb-search/gitmark.py` и `.agents/skills/kb-search/gitmark.py` (симлинк на первую).
- Скилл `release` установлен в профиле (`~/.agents/skills/release`), в `skills/` репозитория его нет. Шаг закрытия юнита на этом хосте выполним.
- Валидатор использует только стандартную библиотеку: `argparse`, `re`, `sys`, `pathlib`.
- Спека не задействует провайдеров и плагинов; проверки локальные: python, Go, git.
- Тест `tests/test_skill_to_tickets.py::test_criteria_table_shape` существует, в `tests/test_ticket_criteria.py` — 19 тестов.
