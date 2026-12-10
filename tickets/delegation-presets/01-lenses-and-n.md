# 01 — Проекции: определения и канон

Блокеры: нет.
Статус: влит 2026-12-10

## Демо-путь

Открыть `skills/critic/SKILL.md` — восемь проекций с определениями,
правило объявленного набора и «каждая проекция — отдельный субагент»;
`pytest tests/test_skill_critic.py tests/test_canon_sync.py -q` зелёные;
`grep -c "3/3/2" skills/critic/SKILL.md` даёт ноль.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г1 | `tickets/delegation-presets/01-evidence/tests.log` | `pytest tests/test_skill_critic.py::test_lenses_have_definitions` | восемь проекций ровно с этими именами и определением по одному предложению: покрытие, зависимости, доказательства, полномочия, сроки, окружение, термины, отказы |
| К1.2 | Г1 | `tickets/delegation-presets/01-evidence/tests.log` | `pytest tests/test_skill_critic.py::test_declared_lens_set_rule` | набор объявляется под спеку, минимум четыре проекции; каждый пропуск — с причиной в отчёт гейта; председатель проверяет покрытие объявленного набора, а не всех восьми |
| К1.4 | Г9 | `tickets/delegation-presets/01-evidence/tests.log` | `pytest tests/test_canon_sync.py::test_anchor_in_every_carrier` | одна и та же фраза в обоих носителях и в `METHOD_ANCHORS`: «один прогон — консилиум: каждая проекция на своём маршруте, председатель сводит, независимость держится входом» |
| К1.5 | Г1, Г2 | `tickets/delegation-presets/01-evidence/tests.log` | `pytest tests/test_skill_critic.py::test_every_required_phrase_has_a_failing_probe` | пробы краснят: удаление определения любой проекции, возврат «3/3/2», фраза «все восемь обязательны» |
| К1.6 | Г2 | `tickets/delegation-presets/01-evidence/tests.log` | `pytest tests/test_skill_critic.py::test_each_projection_has_its_own_member` | каждая объявленная проекция — отдельный субагент со своим брифом; группировки проекций по членам нет |
| К1.7 | Г2 | `tickets/delegation-presets/01-evidence/tests.log` | `pytest tests/test_skill_critic.py::test_routes_cycle_through_pool` | маршрут берётся из пула по кругу; соседние проекции не на одном семействе, пока пул позволяет |
| К1.8 | Г2 | `tickets/delegation-presets/01-evidence/tests.log` | `pytest tests/test_skill_critic.py::test_pool_needs_two_families` | пул — минимум два различных семейства; дубль семейства — красный; пул из одного маршрута — красный |
| К1.9 | Г2 | `tickets/delegation-presets/01-evidence/tests.log` | `pytest tests/test_skill_critic.py::test_quorum_counts_live_projections` | кворум — не меньше двух живых проекций; мёртвый маршрут выбивает проекцию без подмены; меньше двух — остановка |
| К1.10 | Г2 | `tickets/delegation-presets/01-evidence/tests.log` | `pytest tests/test_skill_critic.py::test_scope_phrase_probes_go_red` | пробы краснят: группировка проекций, пул из одного маршрута, дубль семейства, подмена мёртвой проекции |

Структура консилиума (проекция = субагент, раздача маршрутов по кругу) —
критерии К1.6–К1.10.

## Что не входит

Плагин и раскладки, миграция реестров, правка `ship` и `onto-doc` — это
тикеты 02–05.
