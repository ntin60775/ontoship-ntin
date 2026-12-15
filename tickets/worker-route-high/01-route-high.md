# Т01 — маршрут worker high и версия v1.1.0

Блокеры: нет.
Статус: влит 2026-12-15.

Зачем: замер `worker: deepseek high против max` показал одинаковое качество
при меньшем расходе; раскладка `fresh` переводит роль на `high`, а матрица
поставки и версия фиксируют это. Остаток описанной в документах политики
остаётся ишью 19.

## Демо-путь

`plugins/dsh-ontoship/layouts.example.yaml` несёт маршрут
`cash-latest-high` и `fresh.worker: cash-latest-high`; `crisis.worker`
остаётся `cash`. Таблица поставки `skills/init/SKILL.md` называет `worker`
уровень `high`, тест-пин обновлён. `docs/reference/model-comparison.md`
несёт раздел замера, фикстура `tests/model-bench/worker-regex/` в
репозитории. `upgrade/ledger.yaml` несёт запись `v1.1.0` с `packages: []`
и причиной; `upgrade verify --release` зелёный; тег `v1.1.0` на tip.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г1 | `tickets/worker-route-high/01-evidence/layout.log` | `probe tickets/worker-route-high/01-evidence/layout.log` | `layouts.example.yaml` несёт маршрут `cash-latest-high` и `fresh.worker: cash-latest-high`, `crisis.worker` остаётся `cash`; `npm --prefix plugins/dsh-ontoship test` — 123 passed |
| К1.2 | Г1 | `tickets/worker-route-high/01-evidence/init.log` | `pytest tests/test_skill_init.py::test_delivery_table_is_named_and_routes_come_from_spawn_role` | таблица поставки называет `worker` с уровнем `high`; тест зелёный |
| К1.3 | Г2 | `tickets/worker-route-high/01-evidence/model-comparison.log` | `probe tickets/worker-route-high/01-evidence/model-comparison.log` | `docs/reference/model-comparison.md` несёт раздел `worker: deepseek high против max` с числами и выводом; фикстура `tests/model-bench/worker-regex/` несёт `prompt.md`, `go.mod`, `hidden_test.go` |
| К1.4 | Г3 | `tickets/worker-route-high/01-evidence/release.log` | `probe tickets/worker-route-high/01-evidence/release.log` | `upgrade/ledger.yaml` несёт запись `v1.1.0` с `packages: []` и причиной; `upgrade verify --release` — `verify: ok`; `git rev-parse v1.1.0` равен tip ветки на момент выпуска; `git ls-remote --tags origin v1.1.0` равен локальному тегу |

## Разбор расхождений

- Юнит постфактом: изменение уже сделано в ветке до спеки, план-гейт и
  гейт проекций не запускались по прямому решению оператора; запись
  реестра — прямая, `packages: []`, версия MINOR.
- Остальные роли матрицы не входят в юнит: расхождение с
  `model-comparison.md` описано ишью 19.
