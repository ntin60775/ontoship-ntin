# T2 — полная петля оркестратора: роли, изоляция, панель, отчёт

Блокеры: 01.
Статус: влит 2026-12-16.

Зачем: после среза скилл ведёт тикет от изолированного worktree до мержа:
роли, петля доработок, один прогон панели, автоприёмка, отчёт; в скилле
две блок-схемы. `ship`, `review-roles` и `critic` не меняются.

## Демо-путь

В `skills/orchestrator/SKILL.md` обе схемы — петля и изоляция;
`python3 -m pytest tests/test_skill_orchestrator.py -q` зелёный на ролях,
изоляции, петле, пределе, отчёте и схемах; в
`tickets/orchestrator-role/02-evidence/panel-report.md` — вердикт
`reviewer-spec` об отсутствии пересказа схем; полный `python3 -m pytest
-q` зелёный.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К2.1 | Г3 | `tickets/orchestrator-role/02-evidence/roles.log` | `pytest tests/test_skill_orchestrator.py::test_roles_and_delegation_contract` | Скилл передаёт воркеру тикет, связанные критерии спеки, рамки и ограничения; воркер пишет только реализацию и тесты, субагентов не вызывает; механик запускает тесты и отдаёт отчёт; оркестратор не пишет код и тесты; роли идут через `spawn_role` в пачке, `roles_check` называет раскладку и пробелы, плагин и роли паков учтены; отказ воркера или механика — одна повторная попытка, затем стоп и вопрос оператору; тест зелёный |
| К2.2 | Г3 | `tickets/orchestrator-role/02-evidence/isolation.log` | `pytest tests/test_skill_orchestrator.py::test_worktree_isolation_and_merge_contract` | Оркестратор заводит worktree с именем юнита и тикета, `enter_worktree` с `from` = tip целевой ветки, обрабатывает `WORKTREE_ALREADY_EXISTS`, восстанавливает ссылки `.agents/skills` от `repositoryRoot`, передаёт worktree как `cwd`; воркер коммитит код и тесты в ветку; целевая ветка не меняется до автоприёмки; после приёмки — мерж, строка `Статус: влит`, `exit_worktree`, `git worktree remove` и удаление слитой ветки; конфликт мержа — стоп и вопрос оператору; тест зелёный |
| К2.3 | Г4 | `tickets/orchestrator-role/02-evidence/loop.log` | `pytest tests/test_skill_orchestrator.py::test_loop_limit_panel_autoacceptance_and_report` | Петля: воркер → механик → разбор → проверки и гейты → один прогон панели → автоприёмка → мерж; не больше трёх доработок на тикет; после P1/P2 панель не повторяется, правки закрываются тестами, гейтами и приёмкой; автоприёмка только на полном зелёном контуре, с записями `00-logic-report.md` и `00-obligations.md`, критериями и остановками; непройденная приёмка — вопрос оператору, не возврат воркеру; P3 — триаж; `Панель:` читается как признак уже бывшего прогона; отчёт называет тикет, что сделано, доказательства, число доработок, число запусков ролей и что дальше; команда «весь юнит» разрешает мерж и push каждого принятого тикета; тест зелёный |
| К2.4 | Г5 | `tickets/orchestrator-role/02-evidence/diagrams.log` | `pytest tests/test_skill_orchestrator.py::test_two_diagrams_and_no_acceptance_edge` | В этой спеке и в `skills/orchestrator/SKILL.md` есть две финальные блок-схемы — основная петля с автоприёмкой и изоляция worktree с точкой мержа; в схеме изоляции нет ребра «неполная приёмка → воркер»; скилл открывается основной схемой и даёт схему изоляции в разделе про worktree; тест зелёный |
| К2.5 | Г5 | `tickets/orchestrator-role/02-evidence/panel-report.md` | `probe tickets/orchestrator-role/02-evidence/panel-report.md` | Вердикт роли `reviewer-spec` в отчёте панели подтверждает, что проза скилла не пересказывает схемы шаг за шагом и что обе схемы на месте; отчёт панели несёт этот вердикт |
| К2.6 | Г3, Г4, Г5 | `tickets/orchestrator-role/02-evidence/suite.log` | `probe tickets/orchestrator-role/02-evidence/suite.log` | Полный `python3 -m pytest -q` зелёный; вывод тестов сохранён |
| К2.7 | Г3, Г4, Г5 | `tickets/orchestrator-role/02-evidence/scope-diff.log` | `probe tickets/orchestrator-role/02-evidence/scope-diff.log` | Diff тикета не содержит `skills/ship`, `docs/reference/review-roles.md` и `skills/critic`; срез сохранён |

## Что не входит

Живая проба, версия, выпуск и закрытие — срезы 03–04. Логика, ревью,
интервью, нарезка и закрытие как действия новых ролей не добавляются.


## Разбор расхождений

Краснота новых тестов на базовом коммите — `02-evidence/red-base.log`.
Расхождений ожидания и факта не было.

## Панель

Панель: reviewer-spec → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-tests → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-code → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-kb → q38 (qwen-token-plan/qwen3.8-flash), xhigh.

Вердикт роли reviewer-spec по пункту K2.5: обе блок-схемы на месте, проза
скилла не пересказывает схемы шаг за шагом. Обязательные находки панели
закрыты правками прохода: пример в основной схеме заменён на `<slug>`, метка
ветки в схеме изоляции — «целевая ветка» вместо `main`, `roles_check` назван
внутри пачки, `baseCommit` отнесён к созданному worktree, тесты не понижают
регистр машинных литералов, сняты дубли и лишнее «дословно». Доказательства
K2.5 и K2.7 добавлены: `02-evidence/panel-report.md` и
`02-evidence/scope-diff.log`. Критичных находок не осталось.
