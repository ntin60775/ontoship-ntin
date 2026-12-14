# Т08 — Пакет kb-dry-contract, вывод проз и цепочка

Блокеры: 07.

Зачем: третий переход переводит базу знаний потребителя на жанр dry-contract;
его проза и бандл `migrate` выводятся, чтобы не было второго входа. После
этого вся цепочка на снимке должна доводить потребителя до целевой версии
без ручных шагов.

## Демо-путь

Пакет `kb-dry-contract` объявляет жанр спеки, адреса и вычистку,
`on_inapplicable: skip`, шаги с `expect` и `evidence`. Бандл `migrate`
выведен (`RETIRED_SKILLS`), runbook'и `migration-dry-contract.md` и
`registry-migration.md` помечены выводом, мёртвые ссылки сняты, индексы и
тесты правлены. В реестр добавляется запись `v1.0.0`, перечисляющая три пакета, — иначе
движку не на что нацелить цепочку. На `upgrade/probe/` цепочка трёх
пакетов до `v1.0.0`: `status` и `verify` зелёные, повтор — no-op; число
брифов — один `init` плюс по одному на пакет с `agent`-шагом; журнал и
отчёт лежат в тикете.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К8.1 | Г7 | `tickets/upgrade-engine/08-evidence/kb-dry-contract.log` | `probe tickets/upgrade-engine/08-evidence/kb-dry-contract.log` | манифест `kb-dry-contract` объявляет жанр спеки, адреса, вычистку и `skip`; `verify --package` зелёный; на снимке с закрытой спекой старого жанра переход применён, на подходящем снимке — `skip` |
| К8.2 | Г7 | `tickets/upgrade-engine/08-evidence/retire-prose.log` | `probe tickets/upgrade-engine/08-evidence/retire-prose.log` | бандла `migrate` нет и имя в `RETIRED_SKILLS`; runbook'и помечены выводом; тесты вывода и мёртвые ссылки правлены; индексы `docs/` и `skills/README.md` согласованы |
| К8.3 | Г7 | `tickets/upgrade-engine/08-evidence/chain-run.log` | `probe tickets/upgrade-engine/08-evidence/chain-run.log` | запись `v1.0.0` перечисляет три пакета; прогон на `upgrade/probe/` до `v1.0.0`: `status` и `verify` зелёные, повтор — no-op; число брифов — один `init` плюс по одному на пакет с `agent`-шагом; журнал и отчёт в тикете |
| К8.4 | Г7 | `tickets/upgrade-engine/08-evidence/retired-skill-test.log` | `pytest tests/test_retired_skills.py::test_retired_migrate_bundle_is_gone` | файла бандла `migrate` нет, имя есть в `RETIRED_SKILLS`; тест зелёный |
| К8.5 | Г7 | `tickets/upgrade-engine/08-evidence/deliver-pin.log` | `pytest tests/test_no_session_state.py::test_deliver_mentions_file_once` | пин правлен тем же срезом под вывод файла состояния; тест зелёный |
