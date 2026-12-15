# Т03 — API движка обновления

Блокеры: 02.

Зачем: движок должен сам вести обновление — показывать состояние и план,
исполнять шаги с журналом и остановками, говорить с оператором и агентом,
возвращать машине понятные ответы.

## Демо-путь

На фикстуре `upgrade status`, `plan`, `apply --dry-run`, `apply`, `verify`
дают версию из печати или «неизвестна», состояние поставки, дрейф или
«не вычислим», применимые пакеты с вердиктами предикатов и незавершённый
прогон. `apply` ведёт журнал, держит замок, умеет `--resume` и `--abort`,
повтор на целевом состоянии — no-op; коды выхода 0, 2, 3, 4 различают
успех, стоп, ask и бриф. `go test ./...` и `tests/test_upgrade_cli.py`
зелёные; схема печати `upgrade/stamp.schema.json` создана.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К3.1 | Г4 | `tickets/upgrade-engine/03-evidence/go-test.log` | `probe tickets/upgrade-engine/03-evidence/go-test.log` | `go test ./...` в `upgrade/engine` зелёный: порядок шагов по записи реестра, журнал, resume и abort, грязное дерево, коды выхода |
| К3.2 | Г4 | `tickets/upgrade-engine/03-evidence/status-plan.log` | `probe tickets/upgrade-engine/03-evidence/status-plan.log` | `status` показывает версию из печати или «неизвестна», состояние поставки, дрейф или «не вычислим», применимые пакеты с вердиктами, незавершённый прогон; `plan` идёт в порядке записи реестра |
| К3.3 | Г4 | `tickets/upgrade-engine/03-evidence/apply-flags.log` | `probe tickets/upgrade-engine/03-evidence/apply-flags.log` | `apply --dry-run` называет шаги без исполнения; `--resume` повторяет только незавершённый шаг; `--abort` возвращает к `BASE0`; `--json` отдаёт машине читаемый ответ; повтор на целевом состоянии — no-op; коды 0, 2, 3, 4 различают успех, стоп, ask, бриф |
| К3.4 | Г4 | `tickets/upgrade-engine/03-evidence/verify.log` | `probe tickets/upgrade-engine/03-evidence/verify.log` | `verify` сверяет печать, реестр и дерево; `verify --package` проверяет манифест и проверки пакета и что `evidence`-путь шага существует; `skip` виден в `plan`; `verify --release` красный на записи без пакетов и на теге без записи |
| К3.5 | Г4 | `tickets/upgrade-engine/03-evidence/cli-pytest.log` | `pytest tests/test_upgrade_cli.py::test_upgrade_cli_json_contract` | pytest собирает бинарь и проверяет `--json`; тест зелёный |
| К3.6 | Г4 | `tickets/upgrade-engine/03-evidence/stamp-schema.log` | `probe tickets/upgrade-engine/03-evidence/stamp-schema.log` | `upgrade/stamp.schema.json` создан со схемой `ontoship-stamp/1`; `status` и `verify` читают печать по ней |

## Разбор расхождений

- Пакет, последний шаг которого ask или agent, не коммитился: коммит был
  только в ветке `run`/`check`, и после `--resume` правки пакета оставались
  в дереве, а следующий `apply` упирался в них как в «грязное дерево».
  Исправлено: коммит идёт после снятия паузы, когда шаг последний в пакете;
  тест `TestApplyCommitsPackageEndingWithAskOnResume`.
- `--abort` после паузы упирался в собственный журнал и правки прогона.
  Исправлено: журнал ведёт список `touched`, `--abort` откатывает только
  свои пути и останавливается на чужих; `reset --hard` дополнен снятием
  своих неотслеживаемых файлов. Тесты `TestApplyAbortAfterPauseAllowsOwnChanges`
  и `TestApplyAbortRefusesForeignChanges`.
- `apply --dry-run` создавал `.agents/upgrade/lock` и оставлял дерево
  грязным: следующий `apply` упирался в «грязное дерево» на собственном
  замке. Дефект правки, снят в том же проходе: dry-run замок не берёт,
  путь `.agents/upgrade/lock` исключён из проверки дерева; тесты
  `TestApplyRunsStepsInLedgerOrder` и `TestApplyDryRunNamesStepsWithoutExecuting`
  держат дерево чистым после прогона.

Статус: влит 2026-12-15.
