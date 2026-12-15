# 00-obligations — валидатор критериев (--check)

спека: docs/plans/plan-format.md
тикеты: tickets/plan-format

## Нарушения

нарушений нет

## Отложенные тест-иды

отложено: К1.2 → pytest tests/test_ticket_criteria.py::test_criteria_validator_accepts_both_section_names
отложено: К1.4 → pytest tests/test_review_roles.py::test_live_sections_are_read_under_both_names
отложено: К1.5 → pytest tests/test_engine.py::test_engine_cap_reads_both_section_names
отложено: К2.3 → pytest tests/test_plan_format.py::test_current_corpus_is_clean
отложено: К2.4 → pytest tests/test_plan_format.py::test_mutations_redden
отложено: К2.5 → pytest tests/test_plan_format.py::test_missing_go_fails_loudly
отложено: К2.6 → pytest tests/test_plan_format.py::test_zero_corpus_refuses
отложено: К2.7 → pytest tests/test_plan_format.py::test_migrate_renames_and_is_idempotent
отложено: К4.5 → pytest tests/test_upgrade_cli.py::test_plan_and_status_carry_package_selection

## Покрытие

| пункт | критерии |
|---|---|
| Г1 | К1.1, К1.2, К1.3, К1.4, К1.5, К1.6, К1.7 |
| Г2 | К2.1, К2.2, К2.3, К2.4, К2.5, К2.6 |
| Г3 | К2.7, К2.8, К2.9 |
| Г4 | К3.1, К3.2, К3.3, К3.4, К3.5 |
| Г5 | К4.1, К4.2, К4.3, К4.4, К4.5 |
| Г6 | К5.1, К5.2, К5.3, К5.4, К5.5 |
| Г7 | К6.1, К6.2, К6.3 |
