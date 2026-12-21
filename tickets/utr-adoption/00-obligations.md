# 00-obligations — валидатор критериев (--check)

спека: docs/plans/utr-adoption.md
тикеты: tickets/utr-adoption

## Нарушения

нарушений нет

## Отложенные тест-иды

отложено: К1.1 → pytest tests/test_utr_core.py::test_vendored_skill_and_install_composition
отложено: К1.2 → pytest tests/test_utr_core.py::test_glossary_and_lint_in_bundle
отложено: К1.4 → pytest tests/test_utr_core.py::test_global_rule_and_init_core
отложено: К1.5 → pytest tests/test_utr_core.py::test_global_rule_and_init_core
отложено: К2.1 → pytest tests/test_utr_ask.py::test_marker_rule_in_rule_and_skills
отложено: К2.4 → pytest tests/test_utr_ask.py::test_one_question_and_analysis_rule
отложено: К2.5 → pytest tests/test_utr_ask.py::test_closed_specs_ask_contracts
отложено: К3.1 → pytest tests/test_utr_contracts.py::test_closed_specs_revised
отложено: К3.2 → pytest tests/test_utr_contracts.py::test_reports_hide_internal_metrics
отложено: К4.1 → pytest tests/test_utr_carriers.py::test_all_live_carriers_use_utr
отложено: К4.2 → pytest tests/test_utr_carriers.py::test_canon_priority_clause
отложено: К4.3 → pytest tests/test_utr_carriers.py::test_init_managed_block_carries_utr
отложено: К5.2 → pytest tests/test_utr_release.py::test_release_record_minor_no_packages

## Покрытие

| пункт | критерии |
|---|---|
| Г1 | К1.1, К1.2, К1.3 |
| Г2 | К1.4, К1.5 |
| Г3 | К2.1, К2.2, К2.3 |
| Г4 | К2.4, К2.5 |
| Г5 | К4.1, К4.2, К4.3, К4.4, К4.5 |
| Г6 | К2.5, К3.1, К3.2, К3.3 |
| Г7 | К5.1 |
| Г8 | К5.2, К5.3, К5.4 |
