# 00-obligations — валидатор критериев (--check)

спека: docs/plans/criteria-class-and-runner.md
тикеты: tickets/criteria-class-and-runner

## Нарушения

нарушений нет

## Отложенные тест-иды

отложено: К1.1 → pytest tests/test_ticket_criteria.py::test_run_form_in_check_and_closure
отложено: К1.2 → pytest tests/test_ticket_criteria.py::test_proof_kind_and_expectation_consistency
отложено: К1.4 → pytest tests/test_canon_sync.py::test_criteria_kind_rule_and_closed_spec
отложено: К1.7 → pytest tests/test_upgrade_criteria_class_runner.py::test_package_detects_active_old_tickets

## Покрытие

| пункт | критерии |
|---|---|
| Г1 | К1.1 |
| Г2 | К1.2 |
| Г3 | К1.3, К1.4 |
| Г4 | К1.5, К1.6 |
| Г5 | К1.7, К1.8 |
