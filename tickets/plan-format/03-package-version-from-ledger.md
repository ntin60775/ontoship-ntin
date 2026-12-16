# 03: версия пакета только из реестра версий

**Спека:** [docs/plans/plan-format.md](../../docs/plans/plan-format.md)

Блокеры: нет.
Статус: влит 2026-12-16.

**Что построить.** Версия пакета перестаёт быть полем манифеста: поле `to`
удаляется из манифестов, схемы, парсера, фикстур, тестов и движка.
Единственный носитель версии — запись `upgrade/ledger.yaml` и git-тег;
пакет принадлежит записи, где объявлен.

1. Убрать `to` из трёх манифестов `upgrade/packages/*/manifest.yaml`,
   из `upgrade/engine/manifest.go` (структура, `rawManifest`, проверки,
   доккомментарий схемы), из фикстур и тестов движка
   (`manifest_test.go`, `cli_test.go`, `fixtures_test.go`), из
   `upgrade/engine/testdata/`, из `tests/test_upgrade_cli.py`. Манифест с
   `to` теперь отказ парсера: `KnownFields(true)` его не пропустит, причина
   названа, а не проигнорирована.
2. Правило «один id — одна запись»: `ValidateLedger`/`ReleaseProblems` в
   `upgrade/engine/ledger.go` краснят, когда каталог пакета объявлен в двух
   записях; гейт `upgrade verify --release` это проверяет. Зеркало в
   тестовом валидаторе `tests/test_upgrade_ledger.py` (`validate_ledger`)
   получает то же правило и красную фикстуру — паритет с движком держится.
3. `to` акта раскатки в реестре потребителей — другое поле, оно не
   трогается.
4. Документы описывают новое правило: `docs/reference/versioning.md` и
   `docs/ops/upgrade.md` — версия из записи реестра и тега, пакет
   принадлежит записи; в `docs/plans/upgrade-engine.md` снимается
   устаревшее ограничение «контура CI в репозитории нет» — он есть
   (`.github/workflows/ci.yml`, `go.yml`).

**Демо-путь.** На базовом коммите `go test ./...` с добавленным тестом
повтора id красный: правило не названо, `verify --release` пропускает
запись. После среза: `go test ./...` зелёный, манифест без `to`
разбирается, манифест с `to` отвергается с названной причиной, фикстура
«id в двух записях» краснит `verify --release`, живой реестр проходит
`verify --release`. Показывается: `grep "^to:"` по манифестам и фикстурам
— ноль, три манифеста и парсер без поля, diff документов.

## Демо-путь

Схема манифеста без поля версии и версия только в записи реестра: на
базе новая проба повтора id красная, после — `go test ./...` зелёный,
`verify --release` зелёный на живом реестре и красный на фикстуре с
пакетом в двух записях.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К3.1 | Г4 | `tickets/plan-format/03-evidence/manifests.log` | `probe tickets/plan-format/03-evidence/manifests.log` | в трёх манифестах и фикстурах нет `to`; манифест без `to` разбирается, манифест с `to` отвергается с названной причиной |
| К3.2 | Г4 | `tickets/plan-format/03-evidence/go-test.log` | `probe tickets/plan-format/03-evidence/go-test.log` | `go test ./...` в `upgrade/engine` зелёный: схема, парсер, фикстуры и тесты без `to` |
| К3.3 | Г4 | `tickets/plan-format/03-evidence/red-fixture.log` | `probe tickets/plan-format/03-evidence/red-fixture.log` | проба «id в двух записях» на базовом коммите красная, после среза зелёная; `verify --release` на фикстуре называет повтор id, а не молчит |
| К3.4 | Г4 | `tickets/plan-format/03-evidence/verify-release.log` | `probe tickets/plan-format/03-evidence/verify-release.log` | на живом реестре `upgrade verify --release` — `verify: ok`; каждый каталог пакета объявлен ровно в одной записи |
| К3.5 | Г4 | `tickets/plan-format/03-evidence/docs.log` | `probe tickets/plan-format/03-evidence/docs.log` | `versioning.md` и `ops/upgrade.md` называют запись реестра и тег единственным носителем версии; в `plans/upgrade-engine.md` устаревшего «CI нет» нет |

## Разбор расхождений

не было

## Панель

Панель: reviewer-spec → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-tests → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-code → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-kb → q38 (qwen-token-plan/qwen3.8-flash), xhigh.
