# 02-evidence — lint и разрешимость маркеров

Прогон 2026-12-08; ветка `dry-contract-02`; канон
`docs/decisions/ontoship-core.md` заменён на месте.

## KB: индекс и lint

```
$ python3 .agents/skills/kb-search/gitmark.py index
✓ index: 66 файлов · 540 чанков · 162 ссылок · trigram=on → .gitmark/index.db

$ python3 .agents/skills/kb-search/gitmark.py lint --strict

scope: 326 файлов исключено по 1 префиксам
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

Рабочее дерево после правки: 102 маркера на канон — столько же, сколько в
базисе (85 `invariant:` + 17 `spec:`). Новые тест-узлы жанра помечены
`spec:` и указывают на спеку юнита (`docs/plans/dry-contract.md#готово`),
маркеров на канон правка не добавила.

| раздел канона | маркеров |
|---|---:|
| Одно правило качества | 79 |
| Три фазы | 18 |
| Границы | 4 |
| Вне умолчания | 1 |
| **итого** | **102** |

Разрешение разделов: каждый маркер названного раздела находит
одноимённый заголовок нового канона (см.
[canon-assertion-diff.md](canon-assertion-diff.md), вывод компаратора:
`all marker sections resolve: True`). Новые `spec:`-маркеры разрешаются
гвардом `test_every_test_marker_resolves_to_a_durable_source` — файл
спеки на месте, критерий непустой.

## Линт онтологии

`tests/test_traceability.py` читает онтологию `docs/ontology.md`; строка
`plan` несёт жанр (введён тикетом 01), правка канона её не затрагивает.
`gitmark lint --strict` чист: 66 документов KB, нарушений нет.