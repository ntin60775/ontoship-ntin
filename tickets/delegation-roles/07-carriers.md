# Т7 — справочники, регламент и README плагина

Блокеры: 01, 04, 05.
Статус: влит 2026-12-11.

Зачем: после юнита шесть носителей врут или молчат — справочник
харнесса обещает `maxDepth: 3`, регламент переноса остаётся с матрицей
из шести ролей и тремя раскладками, README плагина не знает управления
ролями, а `review-roles` может вырасти лишним.

## Демо-путь

`docs/reference/harnesses.md` называет три рабочие роли и живой
`maxDepth: 1`; `docs/ops/registry-migration.md` — матрицу из девяти
строк и «в каждой раскладке файла» без `crisis-dry`;
`plugins/dsh-ontoship/README.md` описывает добавление и удаление роли.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К7.1 | Г8 | `tickets/delegation-roles/07-evidence/harnesses.log` | `pytest tests/test_delegation_roles.py::test_harnesses_names_roles_and_depth` | зелёный; в `harnesses.md` три имени роли и `maxDepth: 1`; на базовом коммите тест красный |
| К7.2 | Г8 | `tickets/delegation-roles/07-evidence/runbook.log` | `pytest tests/test_delegation_roles.py::test_runbook_has_nine_rows` | зелёный; матрица девять строк, шаг 5 берёт имена из `CORE_ROLES`, шаг 4 говорит «в каждой раскладке файла», `crisis-dry` нет |
| К7.3 | Г8 | `tickets/delegation-roles/07-evidence/readme.log` | `pytest tests/test_delegation_roles.py::test_plugin_readme_documents_role_management` | зелёный; README описывает добавление и удаление роли и инвариант набора |
| К7.4 | Г8 | `tickets/delegation-roles/07-evidence/review-roles.log` | `pytest tests/test_role_registry.py::test_registry_holds_two_way_parity_now` | зелёный: `review-roles.md` остаётся четырьмя ревьюерами, панель не разрастается |
| К7.5 | Г8 | `tickets/delegation-roles/07-evidence/lint.log` | `probe tickets/delegation-roles/07-evidence/lint.log` | `python3 skills/kb-search/gitmark.py lint --strict` чист, индекс планов знает юнит |

## Разбор расхождений

- Колонка «проверка» К7.5 называет
  `probe tickets/delegation-roles/07-evidence/lint.log`; инструмента
  `probe` в этой сессии нет — артефакт самодостаточен, команда в его
  шапке воспроизводима. Отсутствие `probe` — названный пробел окружения,
  не расхождение ожидания с фактом.
- Красный прогон на базе: `test_harnesses_names_roles_and_depth` падает на
  первом утверждении — в базовом `harnesses.md` нет ни одной из трёх
  ролей; `maxDepth: 1` там тоже нет, зато есть `maxDepth: 3` — тест
  красный на обоих фактах базы (`07-evidence/red-base.log`).
- «Матрица девять строк» считает строки ролей: сверх девяти строк
  `CORE_ROLES` в таблице стоит схема-строка «роль пака», маршрутом роли не
  является и в счёт не входит — как и в прежнем счёте «матрица из шести
  ролей».
- Остальных расхождений ожидание/факт не было.

## Что не входит

Правка вторичных пинов «шесть» (решение оператора, Т4); канон-файлы
вне перечисленных.