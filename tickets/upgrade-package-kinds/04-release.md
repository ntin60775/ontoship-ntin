# 04: выпуск v2.1.0

**Спека:** [docs/plans/upgrade-package-kinds.md](../../docs/plans/upgrade-package-kinds.md)

Блокеры: 01, 02, 03.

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
