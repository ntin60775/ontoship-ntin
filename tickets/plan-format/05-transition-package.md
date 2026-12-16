# 05: пакет перехода `kb-plan-format`

**Спека:** [docs/plans/plan-format.md](../../docs/plans/plan-format.md)

Блокеры: 02, 03, 04.
Статус: влит 2026-12-16.

Причины рёбер: 02 даёт бинарь и мигратор, которые пакет запускает; 03 —
манифест без `to`; 04 — правило, по которому пакет записи `v2.0.0`
достаётся только потребителю ниже версии записи.

**Что построить.** Переход потребителей к новому формату — пакет, а не
ручная правка: механика в Go, агентской работы нет.

1. Запись `v2.0.0` в `upgrade/ledger.yaml` с `packages: [kb-plan-format]`
   и причиной: формат спеки меняет контракт, потребителям нужен переход.
   Каталог пакета объявлен этой записью и только ею.
2. Каталог `upgrade/packages/kb-plan-format/`: манифест без `to` и
   `apply.sh`. Шаги пакета: сборка бинаря из `tools/planformat` (Go в
   `PATH`; нет Go — отказ шага, не тихий skip), прогон `migrate` по
   потребителю, затем `check`. Остаточные нарушения — ISO-даты, спорное
   содержание — останавливают прогон шагом `check` со списком оператору
   потребителя; механических правок сверх `migrate` пакет не делает и
   агентского шага на них не заводит.
3. `docs/ops/upgrade.md` перечисляет четыре перехода вместо трёх и
   называет новый пакет.
4. Проба — не живой потребитель и не пустой `erp-demo`: `/tmp`-снимок,
   собранный `upgrade/probe/build.sh`, плюс засеянный `docs/plans/` с
   проверяемым корпусом старого жанра (закрытые и открытые спеки) и
   фикстурой ISO-даты для останова. Снимок: `check` до прогона —
   ненулевой счётчик нарушений; после `upgrade apply` — ноль; засеянная
   дата — стоп со списком и неизменённым файлом.
5. Старый `kb-dry-contract` поведение не меняет: из его манифеста ушло
   только `to` (тикет 03). Его скан, шаги и фикстуры старого жанра
   остаются как были.

**Демо-путь.** Базовая линия — тот же снимок на базовом коммите: пакета
в реестре нет, `upgrade apply` его не исполняет, корпус остаётся с
нарушениями. В срезе: `upgrade apply` на
`/tmp`-снимке проходит шаги сборки, `migrate` и `check`, валидатор
печатает ноль нарушений и «проверено N, исключено 3»; тот же прогон на
снимке с засеянной ISO-датой останавливается с названным списком и не
меняет файл. Показывается: запись реестра, манифест пакета, два лога
снимка (до и после), лог останова, зелёный
`tests/test_upgrade_kb_dry_contract.py`.

## Демо-путь

Снимок потребителя старого жанра проходит переход пакетом: нарушения до,
ноль после, спорное — стоп со списком; старый пакет не изменился.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К5.1 | Г6 | `tickets/plan-format/05-evidence/package.log` | `probe tickets/plan-format/05-evidence/package.log` | запись `v2.0.0` несёт `packages: [kb-plan-format]`; манифест пакета без `to`; `upgrade verify --release` зелёный; `ops/upgrade.md` называет четыре перехода |
| К5.2 | Г6 | `tickets/plan-format/05-evidence/probe-before.log` | `probe tickets/plan-format/05-evidence/probe-before.log` | на `/tmp`-снимке с засеянным корпусом старого жанра `planformat check` печатает нарушения и итог «проверено N, исключено M», код 1 |
| К5.3 | Г6 | `tickets/plan-format/05-evidence/probe-after.log` | `probe tickets/plan-format/05-evidence/probe-after.log` | после `upgrade apply` на том же снимке `planformat check` — ноль нарушений, код 0; мигрированы и закрытые, и открытые спеки |
| К5.4 | Г6 | `tickets/plan-format/05-evidence/manual-stop.log` | `probe tickets/plan-format/05-evidence/manual-stop.log` | засеянная ISO-дата останавливает пакет на шаге `check` списком нарушений; файл с датой не изменён, механических правок сверх `migrate` нет |
| К5.5 | Г6 | `tickets/plan-format/05-evidence/old-package.log` | `probe tickets/plan-format/05-evidence/old-package.log` | `kb-dry-contract` не изменил поведение, его фикстуры сохраняют «Готово», `tests/test_upgrade_kb_dry_contract.py` зелёный |

## Доказательства

Сверх таблицы критериев: `tickets/plan-format/05-evidence/base-line.log` —
базовая линия на `b871f03`: записи пакета нет, `upgrade apply` его не
исполняет, засеянный корпус остаётся с нарушениями; `go-test.log` и
`full-pytest.log` — Go-тесты обоих модулей и полный набор зелёные.

## Разбор расхождений

По правилу `docs/reference/testing.md`, «Артефакт доказательства»:

не было

## Панель

Панель: reviewer-spec → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-tests → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-code → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-kb → q38 (qwen-token-plan/qwen3.8-flash), xhigh.

Находки панели: P2 — базовая линия снята без исключённой спеки, снимок приведён к тому же засеянному корпусу (`проверено 2, исключено 1`); P3 — устаревшие комментарии «три пакета» и README снимка, `package.log` без exit кода grep, порядок проверки `UPGRADE_PRODUCER` и Go, отсутствие тестов на отказ без Go и на сохранность ISO-даты при `migrate`, уточнено описание снимка в `probe-before.log`. P1 нет, других P2/P3 нет.
