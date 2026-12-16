# 04: выпуск v2.1.0

**Спека:** [docs/plans/upgrade-package-kinds.md](../../docs/plans/upgrade-package-kinds.md)

Блокеры: 01, 02, 03.
Статус: влит 2026-12-16.

**Что построить.** После срезов 01–03 выпустить `v2.1.0` по проектному
регламенту версий.

1. Добавить в `upgrade/ledger.yaml` запись `v2.1.0` с `packages: []` и
   непустой причиной про виды пакетов и решение юнита; запись идёт после
   `v2.0.0` и после последнего изменения поставляемой поверхности.
2. Поставить локальный тег `v2.1.0` на tip целевой ветки и прогнать
   `upgrade verify --release`; гейт зелёный.
3. Опубликовать ветку и тег; `git rev-parse v2.1.0^{commit}` равен
   `git rev-parse main`, `git ls-remote origin refs/tags/v2.1.0` совпадает
   с локальным тегом.

## Демо-путь

Запись `v2.1.0` с `packages: []` видна в реестре; локальный тег стоит на
tip `main`; `upgrade verify --release` печатает `verify: ok`; после push
`ls-remote` показывает тот же тег.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К4.1 | Г5 | `tickets/upgrade-package-kinds/04-evidence/record.log` | `probe tickets/upgrade-package-kinds/04-evidence/record.log` | в `upgrade/ledger.yaml` есть запись `v2.1.0` с `packages: []` и непустой причиной; она позже `v2.0.0` и последнего изменения поставляемой поверхности |
| К4.2 | Г5 | `tickets/upgrade-package-kinds/04-evidence/release-gate.log` | `probe tickets/upgrade-package-kinds/04-evidence/release-gate.log` | после локального тега `upgrade verify --release` зелёный (`verify: ok`) и не называет нарушений реестра или поверхности |
| К4.3 | Г5 | `tickets/upgrade-package-kinds/04-evidence/tag.log` | `probe tickets/upgrade-package-kinds/04-evidence/tag.log` | `git rev-parse v2.1.0^{commit}` равен `git rev-parse main`; `git ls-remote origin refs/tags/v2.1.0` равен локальному `git rev-parse v2.1.0`; ветка и тег запушены |

## Порядок выпуска

Запись `v2.1.0` закоммичена в ветку тикета; её merge даёт release-коммит.
Локальный тег `v2.1.0` ставится на tip `main`, затем гейт
`upgrade verify --release`; ветка и тег пушатся. Доказательства выпуска
фиксируются следующим docs-коммитом `main` (как в выпуске `v2.0.0`): в
момент выпуска `main` и тег совпадают, после чего тег не переносится.

## Панель

Панель: reviewer-spec → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-tests → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-code — пропуск: пустая область (кода нет); reviewer-kb — пропуск: пустая область (KB нет).

Необязательное замечание проверки доказательств: в `tag.log` не названа
проверка пуша ветки. Закрыто в этом проходе: `tag.log` называет
`git ls-remote origin refs/heads/main` и его совпадение с локальным `main`
на момент выпуска. Обязательных и критичных находок нет.

## Проверки

- `04-evidence/record.log` — запись `v2.1.0` с `packages: []` и причиной;
  она позже `v2.0.0` и последнего изменения поставляемой поверхности.
- `04-evidence/release-gate.log` — до тега гейт красный по отсутствующему
  тегу, после локального тега на том же коммите — `verify: ok`.
- `04-evidence/tag.log` — тег на tip `main` на момент выпуска, локальный и
  origin совпадают; ветка и тег запушены.
- Полный `pytest` — 1175 passed.
- Механические гейты паков — паков нет (`.agents/packs` отсутствует),
  названный пробел.
- `sync`: main и тег `v2.1.0` запушены в origin; доказательства выпуска —
  следующим docs-коммитом, тег не переносится.
