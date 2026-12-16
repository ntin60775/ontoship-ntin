# 01: виды пакетов обновления и отбор

**Спека:** [docs/plans/upgrade-package-kinds.md](../../docs/plans/upgrade-package-kinds.md)

Блокеры: нет.
Статус: влит 2026-12-16.

**Что построить.** Манифест пакета получает обязательный `kind`:
`reconcile` — проверка состояния по `applies_when` на каждом обновлении
независимо от версии потребителя; `migrate` — одноразовый переход только
из записей с версией выше версии потребителя. Живые пакеты размечены:
`roles-layout` — `reconcile`; `continue-state`, `kb-dry-contract` и
`kb-plan-format` — `migrate`. Шаги и `applies_when` пакетов не меняются.

1. `upgrade/engine/manifest.go`: поле `kind` обязательно, значение вне
   `reconcile | migrate` — отказ с названной причиной; значение по
   умолчанию не подставляется.
2. `upgrade/engine/state.go`: один отбор для `status`, `plan` и `apply`.
   `reconcile` проверяется по `applies_when` всегда; `migrate` — только из
   записей выше версии потребителя; dev-описание — по SemVer-части;
   `unknown`, sha, отсутствие печати и версия ниже `base` дают все
   `migrate`-пакеты. Правило «один `id` — одна запись» уже держит движок
   после тикета 04 формата; не ломать его.
3. Разметить все четыре манифеста; `kb-plan-format` — `migrate`.
4. Тесты движка и CLI на отбор, no-op на целевой версии, отказ манифеста
   без `kind` и значение вне набора; `go test ./...` в `upgrade/engine` и
   `pytest tests/test_upgrade_cli.py`.

## Демо-путь

На снимке потребителя с печатью `v1.0.0` и цели `v2.0.0` команда `plan`
показывает шаги `roles-layout` (запись `v1.0.0`, вид `reconcile`), но не
повторяет старые `migrate`-пакеты; при `unknown`, sha и отсутствии печати
видны все пакеты. `go test ./...` в `upgrade/engine` и CLI-набор зелёные;
на базовом дереве новые тесты красные.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г1 | `tickets/upgrade-package-kinds/01-evidence/red-base.log` | `probe tickets/upgrade-package-kinds/01-evidence/red-base.log` | новые тесты вида и отбора падают на базовом дереве: манифест без `kind` принимается, а `reconcile` пропускается по версии |
| К1.2 | Г1 | `tickets/upgrade-package-kinds/01-evidence/go-test.log` | `probe tickets/upgrade-package-kinds/01-evidence/go-test.log` | `go test ./...` в `upgrade/engine` зелёный; покрыты манифест без `kind` и с недопустимым значением, `reconcile` всегда, `migrate` по версии, dev-описание, `unknown`, sha, отсутствие печати, версия ниже `base`, no-op на целевой версии |
| К1.3 | Г1 | `tickets/upgrade-package-kinds/01-evidence/cli.log` | `probe tickets/upgrade-package-kinds/01-evidence/cli.log` | `pytest tests/test_upgrade_cli.py -q` зелёный; `plan`, `status` и `apply` используют тот же отбор; известная версия не повторяет пройденные `migrate`-пакеты, no-op на целевой версии сохранён |
| К1.4 | Г1 | `tickets/upgrade-package-kinds/01-evidence/manifests.log` | `probe tickets/upgrade-package-kinds/01-evidence/manifests.log` | во всех четырёх `upgrade/packages/*/manifest.yaml` есть `kind`: `roles-layout` — `reconcile`, остальные — `migrate`; diff не меняет `steps` и `applies_when` |

## Разбор расхождений

Краснота новых тестов на базовом коммите — `01-evidence/red-base.log`:
манифест без `kind` принимается, а `reconcile` пропускается по версии.
Полный `pytest` на базе среза красный в
`tests/test_plan_format.py::test_current_corpus_is_clean`: тест ждёт 35
проверенных спек, в корпусе 36 после нарезки юнита; хардкод снимает
тикет 03 (Г4), этот срез его не трогает — `01-evidence/full-pytest.log`.

## Панель

Панель: reviewer-spec → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-tests → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-code → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-kb — пропуск: KB-документы не менялись.

Три необязательных замечания проверки тестов о проверках отсутствия
`old.txt` и `gated.txt`, которые не могли упасть, закрыты правкой тестов
в этом проходе. Обязательных и критичных находок нет. Отчёт панели —
`01-evidence/panel-report.md`.

## Проверки

- `go test ./...` в `upgrade/engine` — зелёный, `01-evidence/go-test.log`.
- `pytest tests/test_upgrade_cli.py -q` — зелёный, `01-evidence/cli.log`.
- Механические гейты паков — паков нет (`.agents/packs` отсутствует),
  названный пробел.
- `sync`: main запушен в origin вместе с веткой тикета.
