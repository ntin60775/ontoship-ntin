# Тикет 03 — карта состояний: unit, статус тикета, правила трекера

Юнит: continue-removal. Спека: [docs/plans/continue-removal.md](../../docs/plans/continue-removal.md).
Блокеры: 01.

## Демо-путь

`grep -l '^unit: open' docs/plans/*.md` называет ровно текущий юнит,
`unit:` есть у всех планов; `pytest tests/test_no_session_state.py
tests/test_skill_ship.py -q` зелёный; следующий тикет этого юнита
выводится из `tickets/continue-removal/` без реестра. Показываю вывод
грепа, таблицу норм и пины `ship`.

## Что делает

- Бэкфилл `unit: done` в 26 закрытых спек; `unit: open` — у текущего.
- `skills/grilling/SKILL.md`: после план-гейта — `unit: open` в спеке.
- `skills/ship/SKILL.md`: шаг merge пишет `Статус: влит <дата>`;
  раздел «Синхронизация» пишет `sync: догнал N коммитов` в файл тикета;
  §«Честность» — чужие правки не трогать, коммитить свои поимённо;
  §«Автоприёмка» — «приёмка пачкой приёмкой не считается»; шаг 2 —
  «исследуй до того, как писать».
- `tickets/README.md`: перечисленные правила трекера, правило «следующий
  тикет», правило закрытия юнита (`--closure` и `unit: done` после
  финишной приёмки); ≤ 60 строк.
- `norms.md`: таблица «норма → дом» по всем нормам файла состояния.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К3.1 | Г3 | `tickets/continue-removal/03-evidence/pytest-budget.txt` | `pytest tests/test_no_session_state.py::test_tickets_readme_budget` | `tickets/README.md` ≤ 60 строк, летописи закрытых юнитов нет |
| К3.2 | Г3 | `tickets/continue-removal/03-evidence/pytest-rules.txt` | `pytest tests/test_no_session_state.py::test_tracker_rules_pinned` | правила трекера перечислены и запинены: один файл на тикет, блокеры первыми, тикеты не KB, `00-*` — записи гейтов |
| К3.3 | Г3 | `tickets/continue-removal/03-evidence/pytest-next.txt` | `pytest tests/test_no_session_state.py::test_next_ticket_rule` | правило разрешимо: `NN-*.md`, поле `Блокеры:`, `00-*` не тикеты |
| К3.4 | Г4 | `tickets/continue-removal/03-evidence/pytest-status.txt` | `pytest tests/test_skill_ship.py::test_ticket_status_line_written` | `ship` на merge пишет `Статус: влит <дата>` без hash |
| К3.5 | Г4 | `tickets/continue-removal/03-evidence/pytest-sync.txt` | `pytest tests/test_skill_ship.py::test_sync_gap_goes_to_ticket` | догон и sync-пробел пишутся в файл тикета, слова «runbook» в строке нет |
| К3.6 | Г3 | `tickets/continue-removal/03-evidence/pytest-unit.txt` | `pytest tests/test_no_session_state.py::test_unit_state_field` | `unit:` есть у каждого плана, значение из словаря `open`/`done`/`cancelled`; у текущего — `open` до закрытия |
| К3.7 | Г11 | `tickets/continue-removal/03-evidence/norms.md` | `probe tickets/continue-removal/03-evidence/norms.md` | каждая норма файла имеет дом или снятие; предобъявленного числа пробелов нет |
| К3.8 | Г11 | `tickets/continue-removal/03-evidence/pytest-norms.txt` | `pytest tests/test_skill_ship.py::test_continuation_norms_have_homes` | три нормы названы в `ship`: «исследуй до того, как писать», чужие правки, приёмка пачкой |

Статус: влит 2026-12-01
