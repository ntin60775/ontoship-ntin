# Т01 — роль chairman: фиксация контракта и доказательства

Блокеры: нет (базовый коммит `89b1f0e`).
Статус: влит 14.12.2026.

Зачем: решение о явной роли председателя консилиума уже влито коммитом
`cac13f5`; тикет фиксирует контракт и собирает доказательства постфактом,
не меняя поведение. Базовый коммит `89b1f0e` роли не знает, текущее дерево
её несёт.

## Демо-путь

`roles_check` показывает `chairman -> cash-latest` с `gaps: none`;
`layouts.example.yaml` в обеих раскладках даёт `chairman == worker`
(`fresh` — `cash-latest`, `crisis` — `cash`); тесты схемы требуют роль
`chairman`, тест скилла держит её у председателя, тесты реестра и runbook
держат её в ролях ядра.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г1 | `tickets/chairman-role/01-evidence/layout-example.log` | `probe tickets/chairman-role/01-evidence/layout-example.log` | обе раскладки файла: `chairman == worker`, `fresh` — `cash-latest`, `crisis` — `cash` |
| К1.2 | Г1 | `tickets/chairman-role/01-evidence/roles-check.log` | `probe tickets/chairman-role/01-evidence/roles-check.log` | отчёт `roles_check` называет `chairman -> cash-latest (deepseek-account/deepseek-flash, max)` и `gaps: none` |
| К1.3 | Г1 | `tickets/chairman-role/01-evidence/plugin-tests.log` | `probe tickets/chairman-role/01-evidence/plugin-tests.log` | `npm --prefix plugins/dsh-ontoship test` — 123 passed; тесты схемы требуют роль `chairman` и не оставляют её без маршрута |
| К1.4 | Г1 | `tickets/chairman-role/01-evidence/base-check.log` | `probe tickets/chairman-role/01-evidence/base-check.log` | на базовом `89b1f0e` роль `chairman` отсутствует в примере раскладки, скилле и `roles.py`; на текущем дереве — есть |
| К1.5 | Г2 | `tickets/chairman-role/01-evidence/skill-spawn.log` | `probe tickets/chairman-role/01-evidence/skill-spawn.log` | раздел «Председатель» — `spawn_role` роли `chairman`; первый проход и члены — роль `critic`, сверка консилиума называет обе роли |
| К1.6 | Г2 | `tickets/chairman-role/01-evidence/skill-critic.log` | `pytest tests/test_skill_critic.py::test_chairman_merges_without_findings_or_verdicts` | тест зелёный: якорь председателя держит роль `chairman` |
| К1.7 | Г3 | `tickets/chairman-role/01-evidence/role-registry.log` | `pytest tests/test_role_registry.py::test_registry_holds_two_way_parity_now` | тест зелёный: `CORE_ROLES` содержит `chairman`, паритет с носителями держится |
| К1.8 | Г3 | `tickets/chairman-role/01-evidence/skill-init.log` | `pytest tests/test_skill_init.py::test_delivery_table_is_named_and_routes_come_from_spawn_role` | тест зелёный: строка сверки и таблица поставки называют `chairman` |
| К1.9 | Г3 | `tickets/chairman-role/01-evidence/delegation-roles.log` | `pytest tests/test_delegation_roles.py::test_runbook_matrix_matches_core_roles` | тест зелёный: матрица переноса совпадает с `CORE_ROLES`, включая `chairman` |
| К1.10 | Г3 | `tickets/chairman-role/01-evidence/carriers.log` | `probe tickets/chairman-role/01-evidence/carriers.log` | `skills/init/roles.py`, `skills/init/SKILL.md`, `docs/ops/registry-migration.md`, `docs/reference/harnesses.md` и `plugins/dsh-ontoship/README.md` называют роль `chairman` |

## Разбор расхождений

- Тикет постфактум: поведение уже влито `cac13f5`, поэтому критерии
  доказывают контракт на базовом `89b1f0e` и текущем дереве, а не требуют
  новой реализации.
- Гейт проекций и ревью-панель не запускались по решению оператора
  (изменение уже влито, токены не жечь); запись — в
  `00-projection-report.md`, это осознанный отказ, а не пропуск.
