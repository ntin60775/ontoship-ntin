# 02-evidence — lint и разрешимость маркеров

Прогон 2026-12-08; ветка `dry-contract-02`; канон
`docs/decisions/ontoship-core.md` заменён на месте.

## KB: индекс и lint

```
$ python3 .agents/skills/kb-search/gitmark.py index
✓ index: 66 файлов · 540 чанков · 162 ссылок · trigram=on → .gitmark/index.db

$ python3 .agents/skills/kb-search/gitmark.py lint --strict

scope: 324 файлов исключено по 1 префиксам
✓ чисто  (66 файлов · —)
exit=0
```

## Трассируемость

```
$ python3 -m pytest tests/test_traceability.py -q
...                                                                      [100%]
3 passed in 0.03s
```

Гвард `test_every_test_marker_resolves_to_a_durable_source` проверяет
каждый маркер набора: файл `docs/decisions/ontoship-core.md` существует,
критерий после `#` непустой, маркер не указывает на эфемерный трекер.

## Маркеры на канон: инвентарь и разделы

Рабочее дерево после правки: 103 маркера на канон — 102 базисных
(85 `invariant:` + 17 `spec:`) плюс один новый `invariant:` охранника
жанра (`test_canon_genre_and_mirror_parity_can_fail`).

| раздел канона | маркеров |
|---|---:|
| Одно правило качества | 79 |
| Три фазы | 18 |
| Границы | 4 |
| Вне умолчания | 1 |
| Три артефакта (новый охранник жанра) | 1 |
| **итого** | **103** |

Разрешение разделов: каждый базисный маркер названного раздела находит
одноимённый заголовок нового канона (см.
[canon-assertion-diff.md](canon-assertion-diff.md), вывод компаратора:
`all marker sections resolve: True`). Новый маркер жанра указывает на
`#три артефакта` — раздел на месте.

## Линт онтологии

`tests/test_traceability.py` читает онтологию `docs/ontology.md`; строка
`plan` несёт жанр (введён тикетом 01), правка канона её не затрагивает.
`gitmark lint --strict` чист: 66 документов KB, нарушений нет.