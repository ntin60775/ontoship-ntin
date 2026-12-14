# Т06 — Пакет continue-state и снимок старого потребителя

Блокеры: 05.

Зачем: первый переход из трёх — снять у потребителя файл состояния и
мёртвые ссылки на него. Заодно появляется постоянная фикстура снимка
старого потребителя, на которой проверяются все переходы.

## Демо-путь

Пакет `upgrade/packages/continue-state/manifest.yaml` объявляет
применимость, `on_inapplicable: skip`, шаги с `expect` и `evidence`;
`upgrade verify --package continue-state` зелёный. На снимке
`upgrade/probe/` с `docs/ops/continue.md` применение пакета снимает файл
и мёртвые ссылки; на снимке без него пакет виден как `skip` в плане и
журнале. Фикстура несёт три маркера (файл состояния, реестр ролей,
закрытые спеки старого жанра), `DSH_HOME` изолирован.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К6.1 | Г7 | `tickets/upgrade-engine/06-evidence/continue-state-manifest.log` | `probe tickets/upgrade-engine/06-evidence/continue-state-manifest.log` | манифест `continue-state` объявляет `applies_when`, `on_inapplicable: skip`, шаги с `expect` и `evidence`; `upgrade verify --package continue-state` зелёный |
| К6.2 | Г7 | `tickets/upgrade-engine/06-evidence/continue-state-apply.log` | `probe tickets/upgrade-engine/06-evidence/continue-state-apply.log` | на снимке с `docs/ops/continue.md` пакет снимает файл и мёртвые ссылки; на снимке без файла — `skip` в плане и журнале; повтор — no-op |
| К6.3 | Г7 | `tickets/upgrade-engine/06-evidence/probe-fixture.log` | `probe tickets/upgrade-engine/06-evidence/probe-fixture.log` | фикстура `upgrade/probe/` в репозитории несёт три маркера (файл состояния, реестр ролей, закрытые спеки старого жанра); `DSH_HOME` изолирован; сборка фикстуры воспроизводима |
