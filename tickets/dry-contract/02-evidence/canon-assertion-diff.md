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
  классификация каждого изменённого блока и построчная сверка имён
  разделов. Компаратор якорей — `_missing_carriers` из
  `tests/test_canon_sync.py`, тот же, что в прогоне набора.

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
  CHANGED (2 blocks)  Что такое OntoShip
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
| Три источника | dev-flow описан циклом «спека → worktree → реализация → тесты → независимое ревью → dev → prod → ship» | переформулировка без потери | сохранено |
| Три артефакта | «`Цель / Готово / Рамки / Ограничения / Контекст`, один файл» → жанр: контрактная зона (те же пять имён) + зона записей «Решения» | расширение (Г1) | имена разделов спеки сохранены, добавлены зона записей, запрет хроники, даты — git |
| Три артефакта | добавлены ID `Г<n>`, «история правок — git», «инцидент — ссылка на ишью» | расширение (Г1) | новые утверждения жанра |
| Три фазы | удалён дубль слова «нарезки» («после приёмки тикетов нарезки самопроверка нарезки») | редактура | ни одно утверждение не затронуто |
| Что такое OntoShip | два знака пунктуации | редактура | не затронуто |

Разделы «Одно правило качества» (79 маркеров), «Границы» (4), «Вне
умолчания» (1) пословно идентичны базису: каждое утверждение под маркером
сохранено дословно. «Три фазы» (18 маркеров) отличается только удалённым
дублем слова. У «Трёх артефактов» маркеров в базисе нет — изменения
перечислены выше.

## Якоря разделов

Компаратор якорей по канону — 62 якоря в шести наборах, потерь нет:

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
$ git archive a7713fd | tar -x -C /tmp/dc02/base
$ cp tests/test_canon_sync.py /tmp/dc02/base/tests/
$ cd /tmp/dc02/base && python3 -m pytest \
    tests/test_canon_sync.py::test_canon_genre_and_mirror_parity -q
E       AssertionError: the canon and the method mirror must carry the spec genre wording
E         Left contains 2 more items, first extra item: 'docs/decisions/ontoship-core.md'
FAILED tests/test_canon_sync.py::test_canon_genre_and_mirror_parity
1 failed in 0.05s
```

Зелёный после правки:

```
$ python3 -m pytest \
    tests/test_canon_sync.py::test_canon_genre_and_mirror_parity \
    tests/test_canon_sync.py::test_canon_genre_and_mirror_parity_can_fail -v
tests/test_canon_sync.py::test_canon_genre_and_mirror_parity PASSED      [ 50%]
tests/test_canon_sync.py::test_canon_genre_and_mirror_parity_can_fail PASSED [100%]
2 passed in 0.02s
```

## Вердикт

Сверено 102 маркера (85 `invariant:` + 17 `spec:`) на 4 раздела канона;
потерь утверждений нет — 0. Все девять имён разделов целы. Изменения вне
маркерных разделов — описанный жанр и снятая хроника, классифицированы
выше.

## Приложение: маркеры базиса

| # | вид | место | раздел | вердикт |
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