# Тикет 02 — файл состояния удалён: факты, индекс, история, чек-лист, плагин

Юнит: continue-removal. Спека: [docs/plans/continue-removal.md](../../docs/plans/continue-removal.md).
Блокеры: 01.

## Демо-путь

`git ls-files docs/ops/continue.md` пуст; `pytest
tests/test_no_session_state.py -q` зелёный; `gitmark.py lint --strict`
чист; вброшенное в живой носитель упоминание краснит охранник.
Показываю инвентарь `facts.md`, дифф индекса планов, `history.diff` и
лог линта.

## Что делает

- Удаляет `docs/ops/continue.md`; `docs/ops/README.md` переписывает без
  файла.
- Читает файл на `2bc807a`, пишет `facts.md` (факты окружения — с путями
  и версиями, без дат) и переносит их в `docs/reference/harnesses.md`
  разделом «Окружение этого репозитория».
- `docs/plans/README.md` — простой индекс папки: строка на план, ссылка
  на план, без статусов, колонки тикетов и свободной прозы.
- Снимает мёртвые ссылки на файл (markdown и `relates_to`) из 25 спек,
  четырёх справочников и корневого `README.md`; в живых носителях правит
  и фразу; три спеки получают пометку об отмене контракта
  (`entry-and-continuity`, `formal-convergence`, `evidence-verification`).
- Переносит чек-лист четырёх записей гейтов и триггер `--closure` в
  `skills/ship/references/method-phases.md`; канон не трогает;
  перенацеливает `test_runbook_checklist_lines` и traceability-анкер.
- Удаляет каталог `.dsh-created-plugins/bd6e3948-…`.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К2.1 | Г1 | `tickets/continue-removal/02-evidence/artifact-gone.txt` | `pytest tests/test_no_session_state.py::test_artifact_is_gone` | пути `docs/ops/continue.md` нет, `git ls-files` по нему пуст |
| К2.2 | Г1 | `tickets/continue-removal/02-evidence/pytest-facts.txt` | `pytest tests/test_no_session_state.py::test_facts_inventory_needles` | каждая строка `facts.md` с домом находит иглу в носителе, все 8 разделов файла покрыты |
| К2.3 | Г2 | `tickets/continue-removal/02-evidence/pytest-index.txt` | `pytest tests/test_no_session_state.py::test_plans_index_shape` | индекс без прозы, статусов и ссылок на тикеты; ссылка только на план |
| К2.4 | Г7 | `tickets/continue-removal/02-evidence/pytest-carriers.txt` | `pytest tests/test_no_session_state.py::test_live_carriers_clean` | ноль упоминаний в именованном списке вне шага чистки `deliver` |
| К2.5 | Г7 | `tickets/continue-removal/02-evidence/pytest-single-mention.txt` | `pytest tests/test_no_session_state.py::test_deliver_mentions_file_once` | в `skills/deliver/SKILL.md` ровно одно упоминание файла |
| К2.6 | Г8 | `tickets/continue-removal/02-evidence/history.diff` | `probe tickets/continue-removal/02-evidence/history.diff` | дифф `tickets/<slug>/**` закрытых юнитов пуст; в старых спеках только снятые ссылки и три пометки |
| К2.7 | Г9 | `tickets/continue-removal/02-evidence/pytest-checklist.txt` | `pytest tests/test_skill_to_tickets.py::test_runbook_checklist_lines` | `method-phases.md` несёт четыре записи гейтов и триггер `--closure` |
| К2.8 | Г12 | `tickets/continue-removal/02-evidence/plugin-gone.txt` | `pytest tests/test_no_session_state.py::test_plugin_removed` | `git ls-files .dsh-created-plugins/` пуст, `git grep bd6e3948 -- ':!tickets'` пуст |
| К2.9 | Г8 | `tickets/continue-removal/02-evidence/pytest-traceability.txt` | `pytest tests/test_traceability.py::test_every_test_marker_resolves_to_a_durable_source` | анкер инварианта перенацелен, все маркеры разрешаются в живой дом |
| К2.10 | Г7 | `tickets/continue-removal/02-evidence/lint.txt` | `probe tickets/continue-removal/02-evidence/lint.txt` | `gitmark.py lint --strict` чист: ссылок на файл не осталось |

Статус: влит 2026-12-01
