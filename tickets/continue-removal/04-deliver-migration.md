# Тикет 04 — deliver переводит проект на карту состояний

Юнит: continue-removal. Спека: [docs/plans/continue-removal.md](../../docs/plans/continue-removal.md).
Блокеры: 01.

## Демо-путь

Живая проба на игрушечном проекте с `docs/ops/continue.md`, статусами и
ссылками: `deliver` читает файл, переносит `unit:` и `Статус:`,
архивирует и удаляет файл, снимает мёртвые ссылки, создаёт
`tickets/README.md`, а отчёт называет `removed`, архив и перенос.
Показываю структуру доски до и после, лог пробы и пины теста.

## Что делает

- `skills/deliver/SKILL.md`: новый шаг «Карта состояний» после init —
  читает файл до удаления, переносит состояния юнитов в `unit:` планов и
  слияния в `Статус:` тикетов, архивирует в
  `~/.dsh/state/ontoship/legacy-archive/continue/`, удаляет файл,
  снимает мёртвые ссылки в markdown проекта (фразы не правит), создаёт
  `tickets/README.md` с правилами трекера, если его нет; отчёт называет
  `removed`, архив, перенос и остаточные упоминания; файла нет — шаг
  называет пробел.
- `tests/test_skill_deliver.py`: пины шага, переноса статусов и ветки
  «файла нет»; старый пин «deliver не пишет continue.md» заменён.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К4.1 | Г6 | `tickets/continue-removal/04-evidence/pytest-step.txt` | `pytest tests/test_skill_deliver.py::test_cleanup_step_contract` | шаг назван: чтение, перенос `unit:` и `Статус:`, архив, удаление, снятие ссылок, `tickets/README`, отчёт |
| К4.2 | Г6 | `tickets/continue-removal/04-evidence/pytest-absent.txt` | `pytest tests/test_skill_deliver.py::test_cleanup_absent_file_branch` | файла нет — названный пробел, сеять нечего, шаг не падает |
| К4.3 | Г6 | `tickets/continue-removal/04-evidence/toy-project.log` | `probe tickets/continue-removal/04-evidence/toy-project.log` | проба: файл архивирован и удалён, `unit:` и `Статус:` перенесены, ссылки сняты, `tickets/README.md` создан, отчёт полон |

Статус: влит 2026-12-01
