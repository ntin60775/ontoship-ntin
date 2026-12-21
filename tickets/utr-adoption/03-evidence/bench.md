# К3.3 — model-bench, проектные правила и 1C-DSH

## Промпты tests/model-bench не изменены
$ git diff --name-only fa61e54 -- tests/model-bench
$ git diff --stat fa61e54 -- tests/model-bench
$ git status --porcelain tests/model-bench

## Проектные правила и 1C-DSH не тронуты
$ git diff --name-only fa61e54 -- AGENTS.md .agents docs/reference/text-style.md
$ git diff --name-only fa61e54 | grep -i -E '1c-dsh|redpolitika|TEXT-STYLE' || echo 'пути проектных правил и 1C-DSH в diff не входят'
пути проектных правил и 1C-DSH в diff не входят

## Поиск model-bench в планах и тикете
$ grep -rn 'tests/model-bench' docs/plans tickets/utr-adoption/03-closed-specs.md | head
docs/plans/worker-route-high.md:27:`tests/model-bench/worker-regex/` дал одинаковое качество при меньшем
docs/plans/worker-route-high.md:43:  `tests/model-bench/worker-regex/` лежит в репозитории. — Доказательство:
docs/plans/worker-route-high.md:54:`tests/model-bench/worker-regex/`, запись `v1.1.0` в реестре версий и тег.
docs/plans/worker-route-high.md:74:  high против max`; фикстура `tests/model-bench/worker-regex/`.
docs/plans/utr-adoption.md:159:  `tests/model-bench/**` заморожены как исторический бенч. Проектные
docs/plans/utr-adoption.md:206:обновление промптов `tests/model-bench/**`; переписывание закрытых спек
tickets/utr-adoption/03-closed-specs.md:24:| К3.3 | Г6 | `tickets/utr-adoption/03-evidence/bench.md` | `probe tickets/utr-adoption/03-evidence/bench.md` | Промпты `tests/model-bench/**` не изменены, проектные правила и 1C-DSH не тронуты, ссылка на ишью 37 записана; вывод поиска и `git diff --name-only` в evidence |

## Ссылка на ишью 37
- [Ишью 37 — Переход на УТР: проверка проектов-потребителей и миграция языковых правил](../../../issues/37-utr-consumer-rule-migration.md)
- 1C-DSH — отдельный продюсер; канал OntoShip его файлы не обновляет.

## git diff --name-only fa61e54
$ git diff --name-only fa61e54
docs/plans/deliver.md
docs/plans/operator-text.md
docs/plans/orchestrator-role.md
docs/plans/orchestrator-supervision.md
docs/plans/upgrade-engine.md
skills/deliver/SKILL.md
skills/orchestrator/SKILL.md
tests/test_skill_deliver.py
tests/test_skill_orchestrator.py

## Новые файлы (git ls-files --others --exclude-standard)
$ git ls-files --others --exclude-standard
tests/test_utr_contracts.py
tickets/utr-adoption/03-evidence/bench.md
tickets/utr-adoption/03-evidence/contracts.log
tickets/utr-adoption/03-evidence/reports.log
