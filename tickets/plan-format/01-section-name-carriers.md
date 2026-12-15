# 01: «Критерии готовности» на живых носителях

**Спека:** [docs/plans/plan-format.md](../../docs/plans/plan-format.md)

Блокеры: нет.
Статус: влит 2026-12-15.

**Что построить.**

1. Переименовать раздел «Готово» в «Критерии готовности» в живых
   носителях жанра: канон `docs/decisions/ontoship-core.md`, обе копии
   онтологии (`docs/ontology.md`, `skills/kb-curate/ontology.md`),
   `docs/reference/text-style.md`, живые скиллы (`skills/grilling/SKILL.md`,
   `skills/critic/SKILL.md`, `skills/ship/SKILL.md` и его зеркало
   `skills/ship/references/method-phases.md`, `skills/to-tickets/SKILL.md`).
   Формулировка держит смысл: «каждый пункт раздела … закрыт критерием»,
   меняется только имя раздела. Вместе с текстом правятся вербатим-якоря
   `tests/test_canon_sync.py`, иначе паритет канона и зеркала краснит.

2. Научить читающие код оба имени: `skills/to-tickets/validate_criteria.py`
   (поиск секции, пункты, гигиена «Готово»), `skills/to-tickets/assertion_diff.py`
   (`CONTRACT_HEADS`), `tests/test_traceability.py` (`GOTOVO_HEADING`,
   `_gotovo_section`), `tests/test_review_roles.py` (`_plan_live_errors`),
   `tests/test_engine.py` (`_engine_cap`). Узнавание обоих имён — не
   «fallback ради страховки»: имя проверяемой спеки задаёт Go-валидатор из
   тикета 02, а старые фикстуры, старый пакет и исключённые спеки
   остаются в старом имени.

3. Перевести живые секционные локаторы `#готово` на `#критерии-готовности`
   в `skills/to-tickets/validate_criteria.py`, `skills/to-tickets/assertion_diff.py`,
   `skills/pack/validate_pack.py`, `skills/pack/run_gates.py` и в живых
   маркерах тестов (`tests/test_scope.py`, `tests/test_skill_grilling.py`,
   `tests/test_skill_ship.py`, `tests/test_engine.py`). Заголовки и тела
   самих спек `docs/plans/` — работа тикета 02; здесь они не трогаются.

4. Не трогать: `upgrade/packages/kb-dry-contract/**`, `upgrade/probe/**`,
   фикстуры старого жанра (`tests/test_ticket_criteria.py`,
   `tests/test_traceability.py`, `tests/test_review_roles.py`,
   `tests/test_upgrade_kb_dry_contract.py`), deprecated
   `docs/ops/migration-dry-contract.md` и три исключённые спеки
   (`entry-and-continuity`, `core-team-boundaries`, `review-slices`).
   `Г-ID` и якоря `#Г<n>` не меняются нигде.

**Новые пробы** (красные на базовом коммите, зелёные после среза):
`tests/test_ticket_criteria.py::test_criteria_validator_accepts_both_section_names`,
фикстура нового заголовка в `test_traceability.py::test_spec_markers_use_gotovo_id`,
`tests/test_review_roles.py::test_live_sections_are_read_under_both_names`,
`tests/test_engine.py::test_engine_cap_reads_both_section_names`.

**Демо-путь.** На базовом коммите четыре новые пробы красные: валидатор
критериев не находит пунктов под новым заголовком, трассировка не
извлекает Г-ID, скан живых секций теряет раздел, предел движка не
читается. После среза: пробы зелёные, `carriers.log` показывает новое имя
в каноне, обеих онтологиях, text-style и скиллах при нуле «## Готово» в
них и старом имени у трёх исключённых спек и фикстур; `locators.log`
показывает переведённые живые `#готово` и сохранённые в старом пакете,
снимке `upgrade/probe`, deprecated runbook и исключённых спеках; полный
`pytest` зелёный.

## Демо-путь

Красная база — четыре новые пробы на дереве без правки. Зелёный срез —
эти же пробы плюс два лога наблюдений (`carriers.log`, `locators.log`) и
полный `pytest`; показывается переименованный раздел в каноне и скиллах и
нетронутое старое имя в старом пакете, снимке потребителя и исключённых
спеках.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г1 | `tickets/plan-format/01-evidence/carriers.log` | `probe tickets/plan-format/01-evidence/carriers.log` | канон, `docs/ontology.md`, `skills/kb-curate/ontology.md`, `docs/reference/text-style.md` и живые скиллы несут «Критерии готовности»; `grep -c "## Готово"` по ним — 0, у трёх исключённых спек и фикстур старое имя на месте |
| К1.2 | Г1 | `tickets/plan-format/01-evidence/parsers.log` | `pytest tests/test_ticket_criteria.py::test_criteria_validator_accepts_both_section_names` | спека с заголовком «Критерии готовности» разбирается валидатором критериев и не даёт нарушения «нет пунктов Готово с ID Г<n>»; на базовом коммите проба красная |
| К1.3 | Г1 | `tickets/plan-format/01-evidence/traceability.log` | `pytest tests/test_traceability.py::test_spec_markers_use_gotovo_id` | Г-ID извлекаются под обоими заголовками; пункт без ID и дубль ID по-прежнему краснят |
| К1.4 | Г1 | `tickets/plan-format/01-evidence/review-roles.log` | `pytest tests/test_review_roles.py::test_live_sections_are_read_under_both_names` | скан живых секций читает раздел под обоими именами и даёт тот же вердикт; на базовом коммите проба красная |
| К1.5 | Г1 | `tickets/plan-format/01-evidence/engine-cap.log` | `pytest tests/test_engine.py::test_engine_cap_reads_both_section_names` | предел движка читается из пункта Г4 под обоими заголовками, число то же; на базовом коммите проба красная |
| К1.6 | Г1 | `tickets/plan-format/01-evidence/locators.log` | `probe tickets/plan-format/01-evidence/locators.log` | живые `#готово` в скиллах и живых маркерах тестов переведены на `#критерии-готовности`; в `kb-dry-contract`, `upgrade/probe`, deprecated runbook и трёх исключённых спеках `#готово` остались |
| К1.7 | Г1 | `tickets/plan-format/01-evidence/anchors.log` | `pytest tests/test_canon_sync.py::test_anchor_in_every_carrier` | якорные наборы канона и зеркала обновлены вместе с текстом носителей, паритет зелёный, якорь `Г-ID` не тронут |

## Доказательства

База среза: `e0a28bbbb97c6096952b12f336b52f9c064eb33a`; работа — в ветке
`pf01-section-name`.

**Красная база.** `tickets/plan-format/01-evidence/red-base.log`: на копии
базового дерева с новыми пробами (старые парсеры) четыре пробы из
демо-пути красные: валидатор критериев не находит Г-ID под «Критерии
готовности» (`нет пунктов «Готово» с ID Г<n>`), трассировка — `no «Готово»
section`, скан живых секций теряет норму `the live text lost the route
stop`, предел движка — `TypeError: _engine_cap() takes 0 positional
arguments`. Там же красная дополнительная проба assertion-diff: новый
заголовок не даёт единиц. Пять проб зелёные после среза: `parsers.log`,
`traceability.log`, `review-roles.log`, `engine-cap.log`,
`assertion-diff.log`.

**Полный контур.** `tickets/plan-format/01-evidence/full-pytest.log` —
`1129 passed`, `exit=0`; `kb-lint.log` — `lint --strict` чисто, `exit=0`.
`anchors.log` — `test_anchor_in_every_carrier`: `83 passed`.

**Наблюдения носителей.** `carriers.log` — каждый живой носитель несёт
«критерии готовности» (канон 3, онтология 1, копия онтологии 1,
text-style 1, скиллы grilling 3, critic 4, ship 1, method-phases 3,
to-tickets 2; `## Готово` — 0 в каждом), три исключённые спеки и старые
фикстуры сохраняют `## Готово`. `locators.log` — живые `#готово` в скиллах
и тестах переведены на `#критерии-готовности`; старые фикстуры и маркеры
исключённых спек сохранены. Литерала `#готово` в `kb-dry-contract`,
deprecated runbook и трёх исключённых спеках не было и до среза — у них
сохранены старые имена «Готово»; локаторы `#готово` на месте в
`upgrade/probe` и фикстурах. Тела проверяемых спек (`kb-scope.md`,
`plan-format.md`) не трогались: их заголовки и локаторы — тикет 02.

**Границы среза.** Заголовки `docs/plans/**` не менялись. Старый пакет
`kb-dry-contract`, снимок `upgrade/probe`, deprecated runbook и три
исключённые спеки не менялись. `Г-ID` и якоря `#Г<n>` не тронуты.

**Панель.** Один прогон, четыре роли, пустых областей нет; находки панели
P1/P2 отсутствуют, P3 закрыты в проходе: хеш базы в тикете и логах,
подсчёт фикстур в `carriers.log` (включая `test_review_roles.py`),
трассировка `plan-format#Г1` у расширенной пробы трассировки, независимое
ожидание в пробе assertion-diff, `updated` у `docs/ontology.md` и
`docs/reference/text-style.md`. Дополнительная проба assertion-diff вне
списка четырёх проб названа в доказательствах как проверка G1
«assertion-diff узнаёт оба имени».

Панель: reviewer-spec → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-tests → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-code → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-kb → q38 (qwen-token-plan/qwen3.8-flash), xhigh.
