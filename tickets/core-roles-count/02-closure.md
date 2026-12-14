# T2 — закрытие юнита

Блокеры: 01.
Статус: влит 2026-12-14.

Зачем: после правки текстов закрыть юнит и ишью одним коммитом, чтобы метка
«что в работе» не врала, корпус нулевого скана не разошёлся с флагом,
`updated:` был проставлен, а ишью нёс след принятого решения. Полный прогон
идёт в worktree тикета: корневой чекаут при живом worktree собирает чужой
`tests/` (ишью 15).

## Демо-путь

`grep -rnE "шесть|шести" docs/plans | grep -v core-roles-count` даёт ровно
перечень «Ограничений» спеки; коммит закрытия несёт `unit: done`, строку
`core-roles-count` в `LATER_CLOSED`, `updated:` пяти файлов;
`python3 -m pytest tests/ -q` в worktree зелёный; ишью 14 — `closed` со
строкой-ссылкой закрытия.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К2.1 | Г3 | `tickets/core-roles-count/02-evidence/g3.log` | `probe tickets/core-roles-count/02-evidence/g3.log` | набор файлов остатка — `role-registry.md`, `onto-doc.md`, `review-loose-ends.md`, `delegation-roles.md`, `standards-autoship.md`, `canon-section-in-bundles.md`, `delegation-presets.md`, `dsh-adaptation.md`; новых вхождений нет |
| К2.2 | Г4 | `tickets/core-roles-count/02-evidence/closure.diff` | `probe tickets/core-roles-count/02-evidence/closure.diff` | diff коммита закрытия: `unit: done` в спеке, `core-roles-count` в `LATER_CLOSED`, `updated:` четырёх планов и спеки; `grep -n "core-roles-count" docs/plans/README.md` — одна строка |
| К2.3 | Г4 | `tickets/core-roles-count/02-evidence/suite.log` | `probe tickets/core-roles-count/02-evidence/suite.log` | `python3 -m pytest tests/ -q` в worktree — ноль failed, passed не меньше базы юнита (1084); `python3 skills/kb-search/gitmark.py index` и `lint --strict` чисты |
| К2.4 | Г5 | `tickets/core-roles-count/02-evidence/issue.diff` | `probe tickets/core-roles-count/02-evidence/issue.diff` | `Статус: closed` в `issues/14-stale-core-six-claims.md`, строка индекса — `closed`, одна строка-ссылка закрытия; `grep -nE "14 —.*closed" issues/README.md` — одна строка |

## Что не входит

Новые тесты; правка истории закрытых планов; проекция ишью на платформу
(remote у репозитория нет).
