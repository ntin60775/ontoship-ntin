# Т02 — закрытие юнита

Блокеры: 01.
Статус: влит 14.12.2026.

Зачем: закрыть юнит механически и проверяемо — спека входит в корпус нулевого
скана хроники, полный прогон и `lint --strict` зелёные.

## Демо-путь

`tickets/chairman-role/00-closure.md` пишется `validate_criteria.py --closure`
без нарушений; спека несёт `unit: done` и входит в `LATER_CLOSED`; строка
юнита есть в `docs/plans/README.md`; полный `python3 -m pytest tests/ -q`
и `python3 skills/kb-search/gitmark.py lint --strict` зелёные.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К2.1 | Г4 | `tickets/chairman-role/02-evidence/state.log` | `probe tickets/chairman-role/02-evidence/state.log` | спека несёт `unit: done`, `LATER_CLOSED` содержит `chairman-role`, `docs/plans/README.md` содержит строку юнита, `validate_criteria.py --closure` — «нарушений нет» |
| К2.2 | Г4 | `tickets/chairman-role/02-evidence/contour.log` | `probe tickets/chairman-role/02-evidence/contour.log` | полный `python3 -m pytest tests/ -q` зелёный; `gitmark.py lint --strict` чистый |

## Разбор расхождений

- `unit: done`, `LATER_CLOSED` и `00-closure.md` идут одним коммитом закрытия:
  сторож корпуса сверяет их одновременно.
- Открытых зацепок нет: поведение уже влито и проверено тестами; новых
  находок этот юнит не заводит.
