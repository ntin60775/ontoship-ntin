# Тикет 01 — правила формата критериев и контур гейтов

Юнит: formal-convergence. Спека: [docs/plans/formal-convergence.md](../../docs/plans/formal-convergence.md).
Блокеры: нет (базовый коммит).

## Демо-путь

`pytest tests/test_skill_grilling.py tests/test_skill_to_tickets.py
tests/test_skill_ship.py tests/test_canon_sync.py -q` зелёный; в текстах
носителей есть иглы нового формата (ID `Г<n>`, таблица «Критерии
приёмки», записи `00-obligations.md` и `00-logic-report.md`, стоп без
`logika`); мутация возврата старого текста краснит нужную иглу.
Показываю: вывод pytest, диффы носителей, красную мутацию.

## Что делает

Правит носители правил, механики ещё нет — она в тикете 02. Новые тесты
несут иглы: `test_spec_items_carry_gotovo_ids` (grilling),
`test_criteria_table_shape` и `test_runbook_checklist_lines` (to-tickets),
`test_gate_records_before_worktree` (ship),
`test_gate_anchors_in_canon_and_mirror` (canon-sync).

- `skills/grilling/SKILL.md`: каждый пункт «Готово» несёт ID `Г<n>`;
  контрольная вычитка перед план-гейтом — прогон `logika` по спеке с
  отчётом `tickets/<slug>/00-logic-spec.md`.
- `skills/to-tickets/SKILL.md`: тикет несёт таблицу «Критерии приёмки»
  с колонками `ID`, `проверяет`, `артефакт`, `проверка`, `ожидание`;
  шаг 6 самопроверки — валидатор `--check` плюс логический гейт;
  отчёт гейта `00-logic-report.md` в каталоге юнита; стоп без скилла
  `logika`.
- `skills/ship/SKILL.md`: шаг 1 сверяет `00-logic-report.md` и
  `00-obligations.md` — файлы на месте, вердикт назван; нет — проход
  стоит.
- `docs/decisions/ontoship-core.md`, «Три фазы»: нарезка замыкается
  логической вычиткой и валидатором; автоприёмка требует записи
  логического гейта и записи валидатора. «Границы»: `logika` —
  пререквизит профиля, отсутствие — стоп.
- `skills/ship/references/method-phases.md` — зеркало канона в паритете.
- `docs/ops/continue.md`, чек-лист фазовых переходов: обе точки
  логической проверки, прогон валидатора; строки сторожит тест.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г2 | `tickets/formal-convergence/01-evidence/pytest-grilling.txt` | `pytest tests/test_skill_grilling.py::test_spec_items_carry_gotovo_ids` | скилл требует ID `Г<n>` у каждого пункта «Готово» и прогон `logika` перед план-гейтом — игла зелёная |
| К1.2 | Г3 | `tickets/formal-convergence/01-evidence/pytest-totickets.txt` | `pytest tests/test_skill_to_tickets.py::test_criteria_table_shape` | скилл несёт таблицу «Критерии приёмки» с пятью полями, самопроверку «валидатор плюс логический гейт» и стоп без `logika` |
| К1.3 | Г3 | `tickets/formal-convergence/01-evidence/pytest-ship.txt` | `pytest tests/test_skill_ship.py::test_gate_records_before_worktree` | ship сверяет `00-logic-report.md` и `00-obligations.md` до worktree; нет отчёта — проход стоит |
| К1.4 | Г1 | `tickets/formal-convergence/01-evidence/pytest-canon.txt` | `pytest tests/test_canon_sync.py::test_gate_anchors_in_canon_and_mirror` | канон и зеркало несут логический гейт, валидатор и пререквизит `logika`; якоря зелёные |
| К1.5 | Г6 | `tickets/formal-convergence/01-evidence/pytest-runbook.txt` | `pytest tests/test_skill_to_tickets.py::test_runbook_checklist_lines` | чек-лист фазовых переходов `continue.md` несёт обе точки логики и валидатор — строки проверены тестом |
| К1.6 | Г2 | `tickets/formal-convergence/01-evidence/mutation.txt` | `probe tickets/formal-convergence/01-evidence/mutation.txt` | возврат старого текста в каждом носителе краснит его иглу; вывод мутаций записан |

## Проверки dev и prod

- dev: полный `pytest tests/ -q` после правок.
- prod: `python3 skills/kb-search/gitmark.py lint --strict` чист.

## Что не входит

Реализация валидатора и его тестов — тикет 02; догфуд и закрытие —
тикет 03. Якорей `file:line` нет.