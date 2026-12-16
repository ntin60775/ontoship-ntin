# T4 — выпуск MINOR, поставка и закрытие юнита

Блокеры: 03.

Зачем: новая поставляемая поверхность получает версию, гейт выпуска,
запись поставки и закрытие юнита. Тег и push — отдельная команда
оператора; оркестратор сам релиз не запускает.

## Демо-путь

`upgrade/ledger.yaml` несёт запись MINOR с причиной; `upgrade verify
--release` зелёный; тег MINOR стоит на tip и отправлен — по команде
оператора; `docs/plans/README.md` называет юнит; после финальной приёмки
оператора в спеке `unit: done`, в папке юнита есть `00-closure.md`, проверка
закрытия без нарушений.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К4.1 | Г7 | `tickets/orchestrator-role/04-evidence/ledger.log` | `probe tickets/orchestrator-role/04-evidence/ledger.log` | В `upgrade/ledger.yaml` есть запись MINOR с непустой причиной для новой поставляемой поверхности оркестратора; версия и причина видны в логе |
| К4.2 | Г7 | `tickets/orchestrator-role/04-evidence/release.log` | `probe tickets/orchestrator-role/04-evidence/release.log` | `upgrade verify --release` зелёный, выход 0; вывод гейта выпуска сохранён |
| К4.3 | Г7 | `tickets/orchestrator-role/04-evidence/tag.log` | `probe tickets/orchestrator-role/04-evidence/tag.log` | Тег MINOR стоит на tip и отправлен; `git rev-parse` и `ls-remote --tags` подтверждают; тег поставлен командой оператора `release`, не оркестратором |
## После финишной приёмки

После финальной приёмки оператора юнит получает `unit: done`;
`validate_criteria.py --closure` пишет `00-closure.md` и проверяет закрытие
без нарушений. Это unit-level закрытие, а не критерий приёмки тикета; его
доказательство — diff закрытия и запись `00-closure.md`.

## Что не входит

Запуск релиза оркестратором, перенос тега и правка `skills/ship`,
`docs/reference/review-roles.md`, `skills/critic`. Тег и push выполняет
оператор командой `release`; финишное закрытие — после финальной приёмки,
не критерий тикета.
