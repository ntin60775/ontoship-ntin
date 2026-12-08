# 01-evidence — якорные тесты жанра, гигиены и единого источника

Прогон 2026-12-08; ветка `dry-contract-01`, база `d32e072`.

## База: красные

На базовом коммите тест-узлов нет; каждая команда завершается exit 4 и
сообщением `no match in any of [<Module ...>]` (`no tests ran`).

| критерий | команда | база |
|---|---|---|
| К1.1 | `python3 -m pytest tests/test_skill_grilling.py::test_spec_genre_contract_and_records_zones -q` | exit 4, `no tests ran` |
| К1.2 | `python3 -m pytest tests/test_skill_kb_curate.py::test_plan_genre_ontology_parity -q` | exit 4, `no tests ran` |
| К1.3 | `python3 -m pytest tests/test_ticket_criteria.py::test_process_state_in_gotovo_reds -q` | exit 4, `no tests ran` |
| К1.4 | `python3 -m pytest tests/test_traceability.py::test_single_source_rule_and_gate_link -q` | exit 4, `no tests ran` |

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
4 passed in 0.11s
```

## Мутационные пробы в тестах

- К1.1: снятие каждой якорной фразы жанра из выхода grilling краснит
  контракт скилла.
- К1.2: снятие зоны записей из проектной копии онтологии краснит и
  I8-паритет, и формулировку жанра.
- К1.3: фикстура «Исполнение впереди, тикеты приняты 2026-12-08» краснит
  категорией «гигиена»; отдельная фикстура краснит ноль и две строки
  «Доказательство:».
- К1.4: дубль якоря и встроенная запись гейта (`## Прогон`) краснят
  проверку.

## Набор

```
$ python3 -m pytest tests/ -q
1014 passed in 14.27s
```

База: `1009 passed`; прирост — пять новых тестов.