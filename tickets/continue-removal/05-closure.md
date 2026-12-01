# Тикет 05 — закрытие юнита: контур, issue, запись закрытия

Юнит: continue-removal. Спека: [docs/plans/continue-removal.md](../../docs/plans/continue-removal.md).
Блокеры: 01, 02, 03, 04.

## Демо-путь

Полный контур: `pytest -q`, `gitmark.py lint --strict`,
`gitmark.py index`; `unit: done` в спеке после финишной приёмки;
`00-closure.md` пишет валидатор `--closure`; issue #15 закрыт
комментарием «решено удалением, в потребителях снимает `deliver`».
Показываю логи прогонов, комментарий ишью и `00-closure.md`.

## Что делает

- Прогоняет полный контур и складывает логи в evidence.
- Ставит `unit: done` в спеке после финишной приёмки оператора.
- Прогоняет `validate_criteria.py --closure`, пишет `00-closure.md`.
- Комментирует и закрывает issue #15; remote недоступен — называет
  sync-пробел, готовность от него не зависит.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К5.1 | Г10 | `tickets/continue-removal/05-evidence/pytest.txt` | `probe tickets/continue-removal/05-evidence/pytest.txt` | полный набор зелёный, число прошедших не меньше базы 908 |
| К5.2 | Г10 | `tickets/continue-removal/05-evidence/lint.txt` | `probe tickets/continue-removal/05-evidence/lint.txt` | `lint --strict` чист, `index` пересобран |
| К5.3 | Г10 | `tickets/continue-removal/05-evidence/issue.txt` | `probe tickets/continue-removal/05-evidence/issue.txt` | issue #15 закрыт с формулировкой «решено удалением» либо назван sync-пробел |
| К5.4 | Г10 | `tickets/continue-removal/05-evidence/closure.txt` | `probe tickets/continue-removal/05-evidence/closure.txt` | `--closure` чист, `00-closure.md` записан, все артефакты критериев непусты |

Статус: влит 2026-12-01
