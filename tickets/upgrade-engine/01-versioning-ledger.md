# Т01 — Регламент версий и реестр версий

Блокеры: нет.

Зачем: версии выпускались тегами без связи с юнитами, а потребитель не
знал своей версии. Регламент и реестр задают, что значит версия и какие
переходы она несёт; на них опираются гейт выпуска и движок.

## Демо-путь

`docs/reference/versioning.md` читается как норма: SemVer и его смысл для
метода (MAJOR — потребителю нужен переход, MINOR — новая поверхность без
обязательного перехода, PATCH — исправление), единица версии — юнит,
обязанность записи в реестре и тег, гейт `upgrade verify --release`.
`docs/ops/upgrade.md` — скелет входа оператора: как запустить, что значит
ask и бриф, со ссылкой на регламент. `upgrade/ledger.yaml` со схемой
`ontoship-ledger/1` проходит тесты: записи строго по возрастанию, каждая
SemVer; «дыра» — тег не ниже `base` без записи; пустой список пакетов
обязан иметь `reason`; пакет объявлен хотя бы в одной записи. Команда:
`pytest tests/test_versioning.py tests/test_upgrade_ledger.py`.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г1 | `tickets/upgrade-engine/01-evidence/versioning.log` | `pytest tests/test_versioning.py::test_versioning_names_semver_meaning_and_unit` | регламент называет SemVer, смысл MAJOR/MINOR/PATCH для метода, единицу версии — юнит, обязанность юнита принести запись и тег, гейт `upgrade verify --release`; тест зелёный |
| К1.2 | Г1 | `tickets/upgrade-engine/01-evidence/ops-skeleton.log` | `pytest tests/test_versioning.py::test_upgrade_ops_skeleton_links_regulation` | скелет `docs/ops/upgrade.md` создан, ссылается на регламент, называет ask и бриф; тест зелёный |
| К1.3 | Г2 | `tickets/upgrade-engine/01-evidence/ledger-shape.log` | `pytest tests/test_upgrade_ledger.py::test_ledger_shape_and_base` | `upgrade/ledger.yaml` создан со схемой `ontoship-ledger/1` и полем `base`; запись несёт `version`, `tag`, `packages`, `reason`, `version` — SemVer; тест зелёный |
| К1.4 | Г2 | `tickets/upgrade-engine/01-evidence/ledger-fixtures.log` | `pytest tests/test_upgrade_ledger.py::test_ledger_red_fixtures` | фикстуры: нарушенный порядок записей — красная; «дыра» — тег не ниже `base` без записи — красная; пустой `packages` без `reason` — красная; пакет-сирота — красная; валидный реестр — зелёный |

## Разбор расхождений

Не было.

Статус: влит 2026-12-15.
