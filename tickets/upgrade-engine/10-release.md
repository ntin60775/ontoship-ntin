# Т10 — Выпуск v1.0.0

Блокеры: 09.

Зачем: выпуск связывает юнит с версией: запись в реестре перечисляет
пакеты перехода, гейт зелёный, тег стоит на tip. Это происходит до живого
догона.

## Демо-путь

Запись `v1.0.0` с тремя пакетами уже внесена срезом пакетов;
выпуск проверяет её гейтом и ставит тег.
`upgrade verify --release` зелёный. Тег `v1.0.0` стоит на tip целевой
ветки; `git rev-parse v1.0.0` совпадает с `git rev-parse HEAD`;
`ls-remote` показывает тег, если remote есть. `release` читает
`docs/reference/versioning.md`.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К10.1 | Г10 | `tickets/upgrade-engine/10-evidence/ledger-entry.log` | `probe tickets/upgrade-engine/10-evidence/ledger-entry.log` | запись `v1.0.0` в `upgrade/ledger.yaml` перечисляет пакеты юнита; `upgrade verify --release` зелёный |
| К10.2 | Г10 | `tickets/upgrade-engine/10-evidence/tag.log` | `probe tickets/upgrade-engine/10-evidence/tag.log` | тег `v1.0.0` стоит на tip целевой ветки; `git rev-parse v1.0.0` равен tip; `git tag -l` его видит; `release` читает `docs/reference/versioning.md` |
