# 02-evidence — assertion-diff канона

Прогон 2026-12-08; ветка `dry-contract-02`; базис «до» — `a7713fd`
(коммит фиксирует базис); «после» — `docs/decisions/ontoship-core.md`
рабочего дерева.

## Метод

- Базис читается из коммита: `git show a7713fd:docs/decisions/ontoship-core.md`.
- Единица сверки — утверждение контракта; маркеры `invariant:`/`spec:` на
  канон извлекаются из `tests/*.py` базы по regex гварда
  (`tests/test_traceability.py`). Маркер называет раздел канона, чьи
  утверждения он охраняет.
- Сверка: пословный diff разделов (перенос строки изменением не считается),
  классификация каждого изменённого блока — включая преамбулу до первого
  заголовка и frontmatter — и построчная сверка имён разделов. Компаратор
  якорей — `_missing_carriers` из `tests/test_canon_sync.py`, тот же, что в
  прогоне набора.

## Инвентарь маркеров (базис)

| раздел канона | invariant: | spec: | всего |
|---|---:|---:|---:|
| Одно правило качества | 72 | 7 | 79 |
| Три фазы | 9 | 9 | 18 |
| Границы | 4 | 0 | 4 |
| Вне умолчания | 0 | 1 | 1 |
| **итого** | **85** | **17** | **102** |

Замер совпадает со спекой: 85 `invariant:` + 17 `spec:`.

## Имена разделов

Все девять имён сохранены дословно.

| раздел | базис | новый текст |
|---|:--:|:--:|
| Что такое OntoShip | ✓ | ✓ |
| Три источника | ✓ | ✓ |
| Три артефакта | ✓ | ✓ |
| Три фазы | ✓ | ✓ |
| Границы | ✓ | ✓ |
| Одно правило качества | ✓ | ✓ |
| E2E | ✓ | ✓ |
| Вне умолчания (строгий профиль) | ✓ | ✓ |
| Определение готовности | ✓ | ✓ |

## Diff по разделам

Вывод компаратора (`python3 /tmp/dc02/canon_diff.py`):

```
basis: a7713fd:docs/decisions/ontoship-core.md; new: worktree docs/decisions/ontoship-core.md
sections: base 9, new 9
section names lost: none
  CHANGED (4 blocks)  Что такое OntoShip
    replace: OLD[работу] NEW[тикет]
    replace: OLD[PR] NEW[целевой ветки]
    replace: OLD[субстрат (markdown] NEW[субстрат: markdown]
    replace: OLD[перегенерируются);] NEW[перегенерируются;]
  CHANGED (2 blocks)  Три источника
    replace: OLD[11-шаговый dev-flow; от 40 минут до 2 часов; 191 баг поймало] NEW[dev-flow: markdown, индекс, git и короткий цикл «спека → worktree → реализация → тесты →]
    replace: OLD[ревью; доказательство существованием на живой KB.] NEW[ревью → dev → prod → ship». Ядро берёт из него KB-субстрат, скелет dev-flow, worktree, независимое ревью, позиционирование «продукт — это workflow» и метрику пе]
  CHANGED (4 blocks)  Три артефакта
    replace: OLD[юнита: `Цель / Готово / Рамки / Ограничения / Контекст`, один файл] NEW[юнита]
    replace: OLD[Пишется] NEW[Жанр: контрактная зона (цель, готово, рамки, ограничения, контекст) + зона записей «Решения» (номер/решение/кто); хроника не пишется, даты решений — git. Спека ]
    replace: OLD[`grilling`,] NEW[`grilling` и]
    replace: OLD[план-гейте.] NEW[план-гейте; каждый пункт «Готово» несёт ID `Г<n>`, чтобы критерий тикета ссылался на пункт. История правок спеки живёт в git, инцидент — ссылка на ишью.]
  CHANGED (1 blocks)  Три фазы
    delete: OLD[нарезки] NEW[]
  WORD-IDENTICAL  Границы
  WORD-IDENTICAL  Одно правило качества
  WORD-IDENTICAL  E2E
  WORD-IDENTICAL  Вне умолчания (строгий профиль)
  WORD-IDENTICAL  Определение готовности

markers at base: 102 (invariant 85, spec 17)
  [вне умолчания] 1 markers -> headings ['Вне умолчания (строгий профиль)']
  [границы] 4 markers -> headings ['Границы']
  [одно правило качества] 79 markers -> headings ['Одно правило качества']
  [три фазы] 18 markers -> headings ['Три фазы']
all marker sections resolve: True
```

## Классификация изменений

| раздел | изменение | класс | утверждение |
|---|---|---|---|
| Три источника | снято «11-шаговый dev-flow; от 40 минут до 2 часов; 191 баг поймало независимое ревью; доказательство существованием на живой KB» | хроника; цифры живут в `sources.md:33` | не утверждение контракта: метрики истории. Норма «у каждого источника свой вклад» сохранена и названа явно |
| Три источника | dev-flow описан циклом «спека → worktree → реализация → тесты → независимое ревью → dev → prod → ship»; метрика передачи — «первый влитый тикет без автора» | переформулировка без потери, метрика приведена к готовности (Р6) | сохранено |
| Три артефакта | «`Цель / Готово / Рамки / Ограничения / Контекст`, один файл» → жанр: контрактная зона (те же пять имён) + зона записей «Решения» | расширение (Г1) | имена разделов спеки сохранены, добавлены зона записей, запрет хроники, даты — git |
| Три артефакта | добавлены ID `Г<n>`, «история правок — git», «инцидент — ссылка на ишью» | расширение (Г1) | новые утверждения жанра |
| Три фазы | удалён дубль слова «нарезки» («после приёмки тикетов нарезки самопроверка нарезки») | редактура | ни одно утверждение не затронуто |
| Что такое OntoShip | «доводит работу до PR» → «доводит тикет до целевой ветки»; два знака пунктуации | правка по Р6 записи гейта проекций (готовность не зависит от remote) | утверждение передачи сохранено; признак готовности приведён к §«Определение готовности» (целевая ветка, не PR) |
| преамбула (до первого заголовка) | «Вернуться к исходной идее и держать её как арбитра» → «Арбитр метода»; «ошибается сама эта страница» → «сама страница»; «и правка» → «а правка» | переформулировка без потери | три исхода противоречащего правила сохранены: строгий профиль, история, ошибка страницы; правка — решением оператора |
| frontmatter | `updated` 2026-12-01 → 2026-12-08; tags: +`spec`, +`genre`, −`chain`; снят `links.relates_to: ../plans/core-team-boundaries.md` | метаданные модели KB | не утверждения контракта; `chain` остаётся в §«Границы», спека `core-team-boundaries` жива и связана из `docs/plans/README.md` |
| Три артефакта | снято «один файл» | переформулировка без потери | «контракт одного юнита в `docs/plans/<slug>.md`» — один путь на юнит |

Разделы «Одно правило качества» (79 маркеров), «Границы» (4), «Вне
умолчания» (1) пословно идентичны базису: каждое утверждение под маркером
сохранено дословно. «Три фазы» (18 маркеров) отличается только удалённым
дублем слова. У «Трёх артефактов» маркеров в базисе нет — изменения
перечислены выше.

## Якоря разделов

Компаратор якорей по канону — 62 якоря в шести наборах `test_canon_sync`:
потерь нет. Сверх наборов канон несёт четыре клаузы приоритета первого
прохода гейта проекций — их проверяет `test_critic_invariant_priority_clause`
(зелёный в полном прогоне).

```
spec-genre: 1 anchors, missing 0
quality: 7 anchors, missing 0
method-phases: 27 anchors, missing 0
boundaries: 21 anchors, missing 0
readiness: 4 anchors, missing 0
guard: 2 anchors, missing 0
```

## Пробы

Негативные (потеря утверждения краснеет и называет носитель) и позитивная
(перенос строки без потери проходит). Пробы подменяют текст канона
посевом; компаратор — `_missing_carriers`.

```
$ python3 <проба>
neg-quality: probe changed text, carrier named by comparator: ['neg-quality.md']
neg-phases: probe changed text, carrier named by comparator: ['neg-phases.md']
neg-genre: probe changed text, carrier named by comparator: ['neg-genre.md']
pos-reflow: probe changed text, carrier named by comparator: []
```

- `neg-quality` — «Тест-сироту не хранят» → «Тест-сироту хранят»;
- `neg-phases` — «P3 — не долг, а триаж» → «P3 — это долг»;
- `neg-genre` — «хроника не пишется» → «хроника пишется»;
- `pos-reflow` — тот же текст с переносом строки.

## Паритет канона и зеркала (К2.1)

Красный на базе: новый тест-узел на дереве `a7713fd` (поверх —
`tests/test_canon_sync.py` изменения).

```
$ git archive a7713fd | tar -x -C /tmp/dc02/base2
$ cp tests/test_canon_sync.py /tmp/dc02/base2/tests/
$ cd /tmp/dc02/base2 && python3 -m pytest \
    tests/test_canon_sync.py::test_canon_genre_and_mirror_parity \
    tests/test_canon_sync.py::test_canon_genre_and_mirror_parity_can_fail -q
E       AssertionError: the canon and the method mirror must carry the spec genre wording
E         Left contains 2 more items, first extra item: 'docs/decisions/ontoship-core.md'
E       AssertionError: the mutation must change the text: 'хроника не пишется'
FAILED tests/test_canon_sync.py::test_canon_genre_and_mirror_parity
FAILED tests/test_canon_sync.py::test_canon_genre_and_mirror_parity_can_fail
2 failed in 0.11s
```

Оба узла красны на базе: охранник не находит формулировку, проба не
находит фразу для посева. Это критерии нового поведения (на базе зелёны
быть не могут), поэтому оба помечены `spec:`, не `invariant:`.

Зелёный после правки:

```
$ python3 -m pytest \
    tests/test_canon_sync.py::test_canon_genre_and_mirror_parity \
    tests/test_canon_sync.py::test_canon_genre_and_mirror_parity_can_fail -v
tests/test_canon_sync.py::test_canon_genre_and_mirror_parity PASSED      [ 50%]
tests/test_canon_sync.py::test_canon_genre_and_mirror_parity_can_fail PASSED [100%]
2 passed in 0.02s
```

## Независимая сверка (иной маршрут)

Diff исполнен не автором правки: отдельный агент `diff-audit`
(qwen-token-plan-glm/glm-5.4, high) собрал свой замер из коммита базиса и
нового текста, артефакт исполнителя как источник чисел не использовал.

| что сверено | замер аудитора | артефакт |
|---|---|---|
| маркеры канона | 102 = 85 `invariant:` + 17 `spec:` + 0 `target:` | 102 (85/17) |
| разделы | 4 якоря резолвятся; 9 имён разделов и H1 сохранены, порядок тот же | 4; 9 |
| потери утверждений | 0 | 0 |
| неклассифицированные блоки | 5 вне маркерных разделов: интро (2), frontmatter (2), «один файл» | закрыты тремя строками таблицы выше |

Вердикт аудитора: «сохранено»; замечание к полноте таблицы классификации
закрыто. Правка Р6 («до PR» → «до целевой ветки» и метрика передачи) внесена
после сверки и классифицирована той же таблицей: она в маркерном разделе не
лежит и утверждений под маркерами не касается.

## Решение оператора по локаторам (закрытие двух P2)

Ревью-панель (rev-kb) нашла два P2: замена канона сдвинула номера строк,
на которые ссылались закрытые спеки. Правка закрытой спеки — решение
оператора; решение получено 2026-12-08, вариант A: разрешены две точечные
правки локаторов без изменения утверждений.

| место | было | стало | утверждение |
|---|---|---|---|
| docs/plans/dry-contract.md:59 | «(канон:51)» | «(канон, «Три артефакты»)» | не менялось |
| docs/plans/continue-removal.md:57 | `docs/decisions/ontoship-core.md:238` | `docs/decisions/ontoship-core.md, §«Вне умолчания (строгий профиль)»` | не менялось |

Локаторы стали секционными: номера строк канона больше не гниют при его
правке. После правки: полный pytest — 1021 passed; `test_canon_sync` +
`test_traceability` — 134 passed; `gitmark lint --strict` — «✓ чисто
(66 файлов)». Оба P2 закрыты.

## Вердикт

Сверено 102 маркера (85 `invariant:` + 17 `spec:`) на 4 раздела канона;
потерь утверждений нет — 0. Все девять имён разделов целы. Изменения вне
маркерных разделов — описанный жанр и снятая хроника, классифицированы
выше. Панель: один P2 (Р6) исправлен, два P2 локаторов закрыты решением
оператора; открытых P1/P2 нет.

## Приложение А: маркеры базиса

Номера строк — базиса `a7713fd`. Личность маркера — вид, файл и
утверждение; в HEAD строки `tests/` сдвинуты правкой набора, поэтому
семь номеров базиса в HEAD не резолвятся — это ожидаемо для инвентаря
базиса, не потеря.

| # | вид | место (базис a7713fd) | раздел | вердикт |
|---:|---|---|---|---|
| 1 | `invariant:` | `tests/test_baseline_standards.py:170` | одно правило качества | сохранено |
| 2 | `invariant:` | `tests/test_baseline_standards.py:181` | одно правило качества | сохранено |
| 3 | `invariant:` | `tests/test_baseline_standards.py:206` | одно правило качества | сохранено |
| 4 | `invariant:` | `tests/test_bundle_references.py:375` | одно правило качества | сохранено |
| 5 | `invariant:` | `tests/test_bundle_references.py:440` | одно правило качества | сохранено |
| 6 | `invariant:` | `tests/test_bundle_references.py:564` | одно правило качества | сохранено |
| 7 | `invariant:` | `tests/test_canon_sync.py:52` | одно правило качества | сохранено |
| 8 | `invariant:` | `tests/test_canon_sync.py:529` | три фазы | сохранено |
| 9 | `invariant:` | `tests/test_canon_sync.py:587` | границы | сохранено |
| 10 | `spec:` | `tests/test_canon_sync.py:636` | три фазы | сохранено |
| 11 | `invariant:` | `tests/test_canon_sync.py:646` | три фазы | сохранено |
| 12 | `invariant:` | `tests/test_canon_sync.py:666` | одно правило качества | сохранено |
| 13 | `invariant:` | `tests/test_canon_sync.py:812` | три фазы | сохранено |
| 14 | `invariant:` | `tests/test_engine.py:76` | одно правило качества | сохранено |
| 15 | `invariant:` | `tests/test_kb_flow.py:24` | одно правило качества | сохранено |
| 16 | `invariant:` | `tests/test_kb_flow.py:244` | одно правило качества | сохранено |
| 17 | `invariant:` | `tests/test_method_contract.py:12` | границы | сохранено |
| 18 | `invariant:` | `tests/test_method_contract.py:57` | границы | сохранено |
| 19 | `invariant:` | `tests/test_no_session_state.py:18` | одно правило качества | сохранено |
| 20 | `invariant:` | `tests/test_no_session_state.py:353` | одно правило качества | сохранено |
| 21 | `invariant:` | `tests/test_review_roles.py:33` | одно правило качества | сохранено |
| 22 | `invariant:` | `tests/test_review_roles.py:650` | одно правило качества | сохранено |
| 23 | `invariant:` | `tests/test_review_roles.py:705` | одно правило качества | сохранено |
| 24 | `invariant:` | `tests/test_review_roles.py:791` | одно правило качества | сохранено |
| 25 | `invariant:` | `tests/test_role_registry.py:459` | одно правило качества | сохранено |
| 26 | `invariant:` | `tests/test_role_registry.py:711` | одно правило качества | сохранено |
| 27 | `invariant:` | `tests/test_sa08_unfreeze.py:178` | одно правило качества | сохранено |
| 28 | `invariant:` | `tests/test_skill_critic.py:13` | одно правило качества | сохранено |
| 29 | `invariant:` | `tests/test_skill_critic.py:580` | одно правило качества | сохранено |
| 30 | `invariant:` | `tests/test_skill_critic.py:592` | одно правило качества | сохранено |
| 31 | `invariant:` | `tests/test_skill_critic.py:623` | одно правило качества | сохранено |
| 32 | `invariant:` | `tests/test_skill_critic.py:645` | одно правило качества | сохранено |
| 33 | `invariant:` | `tests/test_skill_deliver.py:29` | одно правило качества | сохранено |
| 34 | `invariant:` | `tests/test_skill_deliver.py:240` | одно правило качества | сохранено |
| 35 | `invariant:` | `tests/test_skill_grilling.py:28` | три фазы | сохранено |
| 36 | `invariant:` | `tests/test_skill_grilling.py:289` | три фазы | сохранено |
| 37 | `invariant:` | `tests/test_skill_grilling.py:298` | три фазы | сохранено |
| 38 | `invariant:` | `tests/test_skill_grilling.py:309` | три фазы | сохранено |
| 39 | `spec:` | `tests/test_skill_grilling.py:318` | три фазы | сохранено |
| 40 | `invariant:` | `tests/test_skill_grilling.py:346` | одно правило качества | сохранено |
| 41 | `invariant:` | `tests/test_skill_grilling.py:385` | одно правило качества | сохранено |
| 42 | `spec:` | `tests/test_skill_grilling.py:450` | вне умолчания | сохранено |
| 43 | `invariant:` | `tests/test_skill_grilling.py:457` | одно правило качества | сохранено |
| 44 | `invariant:` | `tests/test_skill_grilling.py:616` | одно правило качества | сохранено |
| 45 | `invariant:` | `tests/test_skill_grilling.py:646` | одно правило качества | сохранено |
| 46 | `invariant:` | `tests/test_skill_grilling.py:685` | одно правило качества | сохранено |
| 47 | `spec:` | `tests/test_skill_grilling.py:724` | три фазы | сохранено |
| 48 | `invariant:` | `tests/test_skill_init.py:761` | одно правило качества | сохранено |
| 49 | `invariant:` | `tests/test_skill_init.py:872` | одно правило качества | сохранено |
| 50 | `invariant:` | `tests/test_skill_init.py:1004` | одно правило качества | сохранено |
| 51 | `invariant:` | `tests/test_skill_kb_curate.py:110` | одно правило качества | сохранено |
| 52 | `invariant:` | `tests/test_skill_kb_curate.py:179` | одно правило качества | сохранено |
| 53 | `invariant:` | `tests/test_skill_kb_curate.py:375` | одно правило качества | сохранено |
| 54 | `invariant:` | `tests/test_skill_kb_search.py:162` | одно правило качества | сохранено |
| 55 | `invariant:` | `tests/test_skill_kb_search.py:281` | одно правило качества | сохранено |
| 56 | `invariant:` | `tests/test_skill_kb_search.py:306` | одно правило качества | сохранено |
| 57 | `invariant:` | `tests/test_skill_onto_doc.py:361` | одно правило качества | сохранено |
| 58 | `invariant:` | `tests/test_skill_onto_doc.py:470` | одно правило качества | сохранено |
| 59 | `invariant:` | `tests/test_skill_onto_doc.py:701` | одно правило качества | сохранено |
| 60 | `invariant:` | `tests/test_skill_onto_doc.py:807` | одно правило качества | сохранено |
| 61 | `spec:` | `tests/test_skill_ship.py:51` | три фазы | сохранено |
| 62 | `invariant:` | `tests/test_skill_ship.py:60` | три фазы | сохранено |
| 63 | `spec:` | `tests/test_skill_ship.py:511` | три фазы | сохранено |
| 64 | `invariant:` | `tests/test_skill_ship.py:550` | три фазы | сохранено |
| 65 | `invariant:` | `tests/test_skill_ship.py:761` | одно правило качества | сохранено |
| 66 | `invariant:` | `tests/test_skill_ship.py:866` | одно правило качества | сохранено |
| 67 | `invariant:` | `tests/test_skill_ship.py:893` | одно правило качества | сохранено |
| 68 | `invariant:` | `tests/test_skill_ship.py:923` | одно правило качества | сохранено |
| 69 | `invariant:` | `tests/test_skill_ship.py:948` | одно правило качества | сохранено |
| 70 | `invariant:` | `tests/test_skill_ship.py:1002` | одно правило качества | сохранено |
| 71 | `invariant:` | `tests/test_skill_ship.py:1121` | одно правило качества | сохранено |
| 72 | `invariant:` | `tests/test_skill_ship.py:1195` | одно правило качества | сохранено |
| 73 | `invariant:` | `tests/test_skill_ship.py:1299` | одно правило качества | сохранено |
| 74 | `invariant:` | `tests/test_skill_ship.py:1358` | одно правило качества | сохранено |
| 75 | `spec:` | `tests/test_skill_testing.py:13` | одно правило качества | сохранено |
| 76 | `spec:` | `tests/test_skill_testing.py:197` | одно правило качества | сохранено |
| 77 | `spec:` | `tests/test_skill_testing.py:207` | одно правило качества | сохранено |
| 78 | `spec:` | `tests/test_skill_testing.py:240` | одно правило качества | сохранено |
| 79 | `spec:` | `tests/test_skill_testing.py:269` | одно правило качества | сохранено |
| 80 | `invariant:` | `tests/test_skill_testing.py:301` | одно правило качества | сохранено |
| 81 | `invariant:` | `tests/test_skill_testing.py:367` | одно правило качества | сохранено |
| 82 | `spec:` | `tests/test_skill_to_tickets.py:9` | три фазы | сохранено |
| 83 | `spec:` | `tests/test_skill_to_tickets.py:377` | три фазы | сохранено |
| 84 | `spec:` | `tests/test_skill_to_tickets.py:387` | три фазы | сохранено |
| 85 | `spec:` | `tests/test_skill_to_tickets.py:402` | три фазы | сохранено |
| 86 | `invariant:` | `tests/test_skill_to_tickets.py:461` | одно правило качества | сохранено |
| 87 | `invariant:` | `tests/test_skill_to_tickets.py:562` | одно правило качества | сохранено |
| 88 | `invariant:` | `tests/test_skill_to_tickets.py:636` | одно правило качества | сохранено |
| 89 | `invariant:` | `tests/test_skill_to_tickets.py:648` | одно правило качества | сохранено |
| 90 | `invariant:` | `tests/test_skill_to_tickets.py:688` | одно правило качества | сохранено |
| 91 | `invariant:` | `tests/test_skill_to_tickets.py:751` | одно правило качества | сохранено |
| 92 | `invariant:` | `tests/test_skill_to_tickets.py:771` | одно правило качества | сохранено |
| 93 | `invariant:` | `tests/test_skill_to_tickets.py:874` | одно правило качества | сохранено |
| 94 | `invariant:` | `tests/test_skill_to_tickets.py:970` | одно правило качества | сохранено |
| 95 | `invariant:` | `tests/test_skill_to_tickets.py:988` | одно правило качества | сохранено |
| 96 | `invariant:` | `tests/test_skill_to_tickets.py:1022` | одно правило качества | сохранено |
| 97 | `invariant:` | `tests/test_team_literals.py:11` | границы | сохранено |
| 98 | `invariant:` | `tests/test_team_literals.py:81` | одно правило качества | сохранено |
| 99 | `spec:` | `tests/test_traceability.py:18` | одно правило качества | сохранено |
| 100 | `invariant:` | `tests/test_traceability.py:21` | одно правило качества | сохранено |
| 101 | `spec:` | `tests/test_traceability.py:118` | одно правило качества | сохранено |
| 102 | `invariant:` | `tests/test_traceability.py:128` | одно правило качества | сохранено |

## Приложение Б: компаратор

Скрипт прогонялся из корня рабочего дерева; воспроизводится копией в
файл и запуском `python3 <файл>`.

```python
"""Assertion diff of the canon: base commit vs the new text.

Basis is fixed by commit a7713fd. Units: the canon's contract assertions,
grouped by section; markers under invariant:/spec: name the section whose
assertions they guard. The comparator is a word-level diff that ignores
wrapping: an unchanged assertion set is word-identical, a change is printed
as blocks for classification.
"""
import re
import subprocess
import sys
from pathlib import Path

BASE = "a7713fd"
CANON = "docs/decisions/ontoship-core.md"
MARKER_RE = re.compile(
    r'^\s*(?:"""|\'\'\')?(spec|invariant|target):\s*(.+?)(?:"""|\'\'\')?\s*$')


def sections(text):
    out = {}
    for part in re.split(r"^## ", text, flags=re.M)[1:]:
        name = part.split("\n", 1)[0].strip()
        out[name] = re.sub(r"\s+", " ", part.split("\n", 1)[1]).strip()
    return out


def base_texts():
    listing = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", BASE, "tests/"], text=True)
    texts = {}
    for name in listing.split():
        if name.endswith(".py"):
            texts[name] = subprocess.check_output(
                ["git", "show", f"{BASE}:{name}"], text=True)
    return texts


def markers(texts):
    found = []
    for name, text in sorted(texts.items()):
        for lineno, line in enumerate(text.splitlines(), 1):
            match = MARKER_RE.match(line)
            if not match or "ontoship-core.md#" not in match.group(2):
                continue
            value = match.group(2)
            section = re.search(
                r"ontoship-core\.md#([^—]+?)\s*(?:—|$)", value).group(1).strip()
            found.append((match.group(1), name, lineno, section))
    return found


def resolve(section, headings):
    low = section.lower()
    return [h for h in headings if h.lower().startswith(low)]


def main():
    old = subprocess.check_output(
        ["git", "show", f"{BASE}:{CANON}"], text=True)
    new = Path(CANON).read_text("utf-8")
    old_secs, new_secs = sections(old), sections(new)
    print(f"basis: {BASE}:{CANON}; new: worktree {CANON}")
    print(f"sections: base {len(old_secs)}, new {len(new_secs)}")
    lost_sections = [name for name in old_secs if name not in new_secs]
    print("section names lost:", lost_sections or "none")
    for name in old_secs:
        if name not in new_secs:
            continue
        if old_secs[name] == new_secs[name]:
            print(f"  WORD-IDENTICAL  {name}")
            continue
        a, b = old_secs[name].split(" "), new_secs[name].split(" ")
        import difflib
        blocks = [(tag, " ".join(a[i1:i2]), " ".join(b[j1:j2]))
                  for tag, i1, i2, j1, j2
                  in difflib.SequenceMatcher(None, a, b, autojunk=False)
                  .get_opcodes() if tag != "equal"]
        print(f"  CHANGED ({len(blocks)} blocks)  {name}")
        for tag, x, y in blocks:
            print(f"    {tag}: OLD[{x[:160]}] NEW[{y[:160]}]")
    found = markers(base_texts())
    print(f"\nmarkers at base: {len(found)} "
          f"(invariant {sum(1 for f in found if f[0]=='invariant')}, "
          f"spec {sum(1 for f in found if f[0]=='spec')})")
    by_sec = {}
    for kind, name, lineno, section in found:
        by_sec.setdefault(section, []).append((kind, name, lineno))
    ok = True
    for section, items in sorted(by_sec.items()):
        matches = resolve(section, list(new_secs))
        print(f"  [{section}] {len(items)} markers -> headings {matches}")
        if not matches:
            ok = False
    print("all marker sections resolve:", ok)
    return 0 if ok and not lost_sections else 1


if __name__ == "__main__":
    sys.exit(main())
```
