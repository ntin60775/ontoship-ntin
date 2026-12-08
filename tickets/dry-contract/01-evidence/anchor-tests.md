# 01-evidence — якорные тесты жанра, гигиены и единого источника

Прогон 2026-12-08; ветка `dry-contract-01`, база `d32e072`.

## База: красные

Тест-узлы введены этим тикетом, поэтому на базовом коммите их нет (exit 4,
`no tests ran`). Поведенческая краснота доказана прогоном новых тестов на
дереве базы: `git archive d32e072` в `/tmp`, поверх скопированы четыре
тестовых файла изменения.

```
$ python3 -m pytest tests/test_skill_grilling.py::test_spec_genre_contract_and_records_zones \
    tests/test_skill_kb_curate.py::test_plan_genre_ontology_parity \
    tests/test_ticket_criteria.py::test_process_state_in_gotovo_reds \
    tests/test_traceability.py::test_single_source_rule_and_gate_link -q
FAILED tests/test_skill_grilling.py::test_spec_genre_contract_and_records_zones
FAILED tests/test_skill_kb_curate.py::test_plan_genre_ontology_parity
FAILED tests/test_ticket_criteria.py::test_process_state_in_gotovo_reds
1 passed
3 failed, 1 passed
```

Причины красноты:

| критерий | база |
|---|---|
| К1.1 | в выходе grilling нет якорных фраз жанра: `body: missing required phrase` |
| К1.2 | строка `plan` в обеих копиях онтологии без жанра: `plan row misses 'контрактная зона'` |
| К1.3 | валидатор базы не краснит процессный пункт: `assert 0 == 1` при ожидании exit 1 |
| К1.4 | зелёный на базе: спека пилота этим тикетом не меняется; охранник краснеет на мутациях (дубль якоря, полная запись гейта) — этого требует критерий К1.4 |

## После правки: зелёные

```
$ python3 -m pytest tests/test_skill_grilling.py::test_spec_genre_contract_and_records_zones \
    tests/test_skill_kb_curate.py::test_plan_genre_ontology_parity \
    tests/test_ticket_criteria.py::test_process_state_in_gotovo_reds \
    tests/test_traceability.py::test_single_source_rule_and_gate_link -v
tests/test_skill_grilling.py::test_spec_genre_contract_and_records_zones PASSED [ 25%]
tests/test_skill_kb_curate.py::test_plan_genre_ontology_parity PASSED    [ 50%]
tests/test_ticket_criteria.py::test_process_state_in_gotovo_reds PASSED  [ 75%]
tests/test_traceability.py::test_single_source_rule_and_gate_link PASSED [100%]
4 passed in 0.19s
```

## Мутационные пробы в тестах

- К1.1: снятие каждой якорной фразы жанра из выхода grilling краснит
  контракт скилла.
- К1.2: снятие зоны записей из проектной копии онтологии краснит и
  I8-паритет, и формулировку жанра.
- К1.3: фикстура «Исполнение впереди, тикеты приняты 2026-12-08» краснит
  категорией «гигиена»; дата отдельно от процессной фразы краснит строкой
  «дата в пункте «Готово»»; ноль и две строки «Доказательство:» краснят.
- К1.4: дубль якоря и встроенная запись гейта (`## Прогон <...>`) краснят
  проверку.
- Target-проба (P2 ревью): пустая строка внутри пункта с отступом-продолжением
  не рвёт пункт и не даёт ложного нуля «Доказательство:».

## Набор

```
$ python3 -m pytest tests/ -q
1019 passed in 14.27s
```

База: `1009 passed`; прирост — десять тестов (четыре якорных, target-проба
пустой строки, охранник жанра в `test_canon_sync.py` и его носители).