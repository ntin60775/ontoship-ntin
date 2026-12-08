# Тикет 04 — контракт входа по ролям (каждому свой контекст)

Блокеры: 01.
Спека: docs/plans/dry-contract.md, пункт «Готово» Г4.
Статус: влит 2026-12-08

Обозначения: Г<n> — пункт раздела «Готово» спеки; К<n>.<m> — критерий
приёмки тикета.

## Демо-путь

Каждый работник получает только свой контекст. Исполнитель тикета видит
тикет, нужные пункты «Готово», «Рамки» и «Ограничения» — не всё досье.
Ревью-роль видит свою область. Критик и консилиум читают спеку целиком.
Показать: тесты-иглы зелёные, на возврат старого входа краснеют.

## Скоуп

- Исполнитель ship: тикет + пункты «Готово» по ссылкам критериев +
  «Рамки» + «Ограничения» дословно + инвариант-источник критерия.
- Ревью-роль: область роли по контракту review-output (не унифицированный
  дифф; каждый ревьюер видит своё).
- Критик первый проход: весь спек + корпус. Консилиум: весь спек + фокус.
- Носители: skills/ship/SKILL.md, skills/ship/references/review-panel.md,
  docs/reference/review-roles.md, skills/critic/SKILL.md,
  skills/to-tickets/SKILL.md.
- Термин «контракт входа по ролям» не путать с «Матрицей поставки»
  review-roles (та о маршрутах/моделях).

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К4.1 | Г4 | tickets/dry-contract/04-evidence/02-green-criteria.log | pytest tests/test_skill_ship.py::test_executor_input_slice | исполнитель получает срез (тикет + Г по ссылкам + Рамки + Ограничения), не всю спеку; на базе красный |
| К4.2 | Г4 | tickets/dry-contract/04-evidence/02-green-criteria.log | pytest tests/test_review_roles.py::test_role_input_domain_per_review_output | ревью-роль получает свою область по review-output; на базе красный |
| К4.3 | Г4 | tickets/dry-contract/04-evidence/02-green-criteria.log | pytest tests/test_skill_critic.py::test_first_pass_reads_whole_spec | критик первый проход читает весь спек + корпус; на базе красный |
| К4.4 | Г4 | tickets/dry-contract/04-evidence/02-green-criteria.log | pytest tests/test_skill_ship.py::test_invariant_source_delivered | критерий с ожиданием из инварианта получает инвариант-источник |

## Доказательства

| что | артефакт | команда | итог |
|---|---|---|---|
| К4.1–К4.4 зелёные | 04-evidence/02-green-criteria.log | pytest четырёх игл | 4 passed |
| иглы красные на базе | 04-evidence/01-red-base.log | те же иглы на carriers 372e3a6 | 7 failed, 94 passed |
| полный контур | 04-evidence/04-full-suite.log | pytest tests/ -q | 1036 passed |
| KB | 04-evidence/05-lint-index.log | gitmark lint --strict, index | чисто, exit 0 |

## Разбор расхождений

Расхождений ожидание/факт не было: все четыре иглы дали красное на базе
372e3a6 и зелёное после правки носителей.

## Ревью-панель

Один прогон, четыре роли: reviewer-spec, reviewer-tests, reviewer-code,
reviewer-kb. P1 нет. P2 исправлены в этом проходе: иглы панельного входа
в ship (якоря + запрет старого унифицированного входа), docstring иглы,
вакуальная проба to-tickets (оракул перенесён в тест), дублирующий
mutation-скрипт удалён, дата `updated` и ссылка на review-output в
справочнике. P3 закрыты правкой: повтор входа в ship снят, «панельная
пара» заменена прямой ссылкой, шапки логов названы. Открытых зацепок нет.