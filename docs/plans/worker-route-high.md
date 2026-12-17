---
node_type: plan
title: worker-route-high — маршрут worker на high по замеру
service: _platform
status: active
unit: done
updated: 2026-12-17
tags: [plan, roles, route, worker, versioning]
links:
  part_of: [README.md]
  relates_to:
    - delegation-roles.md
    - upgrade-engine.md
    - ../reference/model-comparison.md
---

# worker-route-high — маршрут worker на high по замеру

> **Заменено.** Шаблон `layouts.example.yaml` из Г1 снят: раскладка
> живёт только в живом файле `$DSH_HOME/ontoship/layouts.yaml` и
> создаётся в панели; матрица продюсера больше не носитель. Действующий
> контракт — [layouts-panel-creation.md](layouts-panel-creation.md).

## Цель

`worker` на прямом DeepSeek идёт с уровнем `high` вместо `max`: замер на
`tests/model-bench/worker-regex/` дал одинаковое качество при меньшем
расходе токенов. В раскладке появляется маршрут `cash-latest-high`,
`fresh` назначает его `worker`, таблица поставки `init` называет `high`.
Остальные роли матрицы этим юнитом не меняются — расхождение с
описанной в документах политикой названо ишью 19.

## Критерии готовности

- **Г1 — Маршрут и матрица.** `plugins/dsh-ontoship/layouts.example.yaml`
  несёт маршрут `cash-latest-high` и `fresh.worker: cash-latest-high`;
  `crisis.worker` остаётся `cash`; таблица поставки `skills/init/SKILL.md`
  называет `worker` с уровнем `high`; тест-пин матрицы обновлён. —
  Доказательство: `pytest tests/test_skill_init.py`,
  `npm --prefix plugins/dsh-ontoship test` и `grep` — в evidence тикета.
- **Г2 — Замер и фикстура.** `docs/reference/model-comparison.md` несёт
  раздел `worker: deepseek high против max` с числами и выводом; фикстура
  `tests/model-bench/worker-regex/` лежит в репозитории. — Доказательство:
  пути и тексты в evidence тикета.
- **Г3 — Версия.** `upgrade/ledger.yaml` несёт запись `v1.1.0` с
  `packages: []` и причиной; `upgrade verify --release` зелёный; тег
  `v1.1.0` на tip основной ветки; тег запушен. — Доказательство: вывод
  гейта, `git rev-parse v1.1.0` и `ls-remote` в evidence тикета.

## Рамки

Входит: маршрут `cash-latest-high`, `fresh.worker`, таблица поставки
`init` и её тест-пин, раздел замера в `model-comparison.md`, фикстура
`tests/model-bench/worker-regex/`, запись `v1.1.0` в реестре версий и тег.
Не входит: остальные роли матрицы, пул консилиума, `fresh-night` и
маршруты `q38-med`, `cash-off`, `*-night`; выравнивание живых раскладок
потребителей; правка закрытых спек.

## Ограничения

- Юнит оформлен постфактом прямым решением оператора: изменение уже
  сделано в ветке до спеки, план-гейт и гейт проекций не запускались;
  доказательство — тесты и замер, а не прохождение флоу на момент правки.
- Грязное дерево до юнита содержало следы другой сессии (бенчмарк,
  `.playwright-mcp`); в юнит входит только рабочее изменение и фикстура.
- Версия — MINOR: новый маршрут и новое поведение поставляемой матрицы;
  обязательного перехода потребителей нет, поэтому запись прямая.
- `docs/ops/registry-migration.md` выведен и историей не переписывается;
  его матрица — не норма, а источник расхождений для ишью 19.

## Контекст

- Замер: `docs/reference/model-comparison.md`, раздел `worker: deepseek
  high против max`; фикстура `tests/model-bench/worker-regex/`.
- До изменения `fresh.worker` был `cash-latest` (`max`); матрица
  `model-comparison.md` уже описывала `cash-latest-high` и другие роли
  новой политики — код отставал, это зафиксировано ишью 19.
- Версия 1.0.0 выпущена до этого юнита; регламент версий —
  `docs/reference/versioning.md`, реестр — `upgrade/ledger.yaml`.
- Прямое решение оператора: маршрут меняется без ship-панели, потому что
  замер и матрица уже сделаны; юнит фиксирует изменение постфактом.

## Решения

| # | решение | кто | альтернатива |
|---|---|---|---|
| 1 | `worker` в раскладке `fresh` — `cash-latest-high` (`deepseek-account/deepseek-flash`, high); `crisis` не меняется | оператор, по замеру | оставить `worker` на `max` |
| 2 | Маршрут `cash-latest-high` — прямой `deepseek-account/deepseek-flash` с уровнем high и пиковым двойником `cash-plan-high` | агент, по решению 1 | отдельный маршрут в подписке |
| 3 | Таблица поставки `init` называет `worker` с уровнем `high`; тест-пин матрицы идёт тем же срезом | агент, по решению 1 | не менять рекомендацию init |
| 4 | Выпуск — `v1.1.0` (MINOR: новый маршрут и смена поведения worker без обязательного перехода), запись в реестре версий — прямая, `packages: []` с причиной | оператор | `v1.0.1` как PATCH |
| 5 | Остальные роли матрицы из `model-comparison.md` (reviewer-*, chairman, curator, mechanic, scout, пул, `fresh-night`) — вне юнита, ишью 19 | оператор | довести всю матрицу одним срезом |
