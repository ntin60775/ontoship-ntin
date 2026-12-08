# Тикет 09 — локальная автономия git (без ремоута)

Блокеры: 07.
Спека: docs/plans/dry-contract.md, пункт «Готово» Г9, решения 11/12.
Статус: влит 2026-12-08

Обозначения: Г<n> — пункт «Готово» спеки; К<n>.<m> — критерий приёмки.

## Демо-путь

Метод работает полностью offline: ишью заводится локально (markdown в
issues/, под git), исполнение и миграция не требуют ремоута (sync-gap
назван, PR/CI недоступны). На /tmp-копии без origin ишью локальный,
платформа не требуется. Показать: якорные тесты + проба без origin.

## Скоуп

- Локальный трекер ишью: issues/ в корне репо, git-tracked markdown,
  индекс README; ишью — файл со статусом/метками; источник истины —
  локальный markdown всегда.
- Платформенные ишью (GitHub/GitLab/Bitbucket) — опциональная проекция
  при наличии remote (как push), не второй источник; единое правило без
  ветки «если remote иначе» (решение 12).
- Носители: ship «заводит ишью» → локальный markdown-ишью; init создаёт
  issues/README.md (идемпотентно); Г8 миграция обеспечивает issues/ у
  потребителя; исполнение без remote — push не требуется, sync-gap назван,
  PR/CI «недоступны (origin нет)» (no-remote уже сторожится, green на базе).
- issues/ исключён из KB-корпуса (gitmark.scope.json exclude_prefixes +=
  issues/, test_scope.py расширен); реестр зацепок tickets/<slug>/ носит
  ссылки на ишью.
- Этот репо принимает локальный issues/: GitHub-ишью #1–17 зеркалятся в
  локальный источник (GitHub остаётся проекцией).
- Г8 миграция использует локальный трекер (тикет 08 блокируется 09).

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К9.1 | Г9 | tickets/dry-contract/09-evidence/pytest-criteria.log | pytest tests/test_skill_ship.py::test_issue_filed_locally | ишью заводится локально (issues/ markdown, ship); на базе красный |
| К9.2 | Г9 | tickets/dry-contract/09-evidence/pytest-criteria.log | pytest tests/test_scope.py::test_issues_excluded_from_corpus | issues/ исключён из KB-корпуса; на базе красный |
| К9.3 | Г9 | tickets/dry-contract/09-evidence/local-issues.md | probe tickets/dry-contract/09-evidence/local-issues.md | issues/ источник, индекс README (init создаёт), GitHub #1–17 зеркалятся |
| К9.4 | Г9 | tickets/dry-contract/09-evidence/no-origin-probe.md | probe tickets/dry-contract/09-evidence/no-origin-probe.md | /tmp-копия без origin: ишью локально, sync-gap назван, платформа не требуется |
| К9.5 | Г9 | tickets/dry-contract/09-evidence/pytest-criteria.log | pytest tests/test_skill_ship.py::test_no_remote_invariant_guard | no-remote: green на базе, red на мутации (инвариант-охранник) |

Расхождение К9.3: «GitHub-ишью #1–17» — нумерация платформы общая с pull
request; ишью в диапазоне восемь (#1, 2, 3, 4, 14, 15, 16, 17), остальные
девять (#5–13) — слитые PR. Зеркалены 8 ишью; номера файлов трекера — свои,
платформенный номер живёт в шапке. Разбор — 09-evidence/local-issues.md.
