# 00-obligations — валидатор критериев (--check)

спека: docs/plans/operator-text.md
тикеты: tickets/operator-text

## Нарушения

нарушений нет

## Отложенные тест-иды

отложено: К1.1 → pytest tests/test_skill_init.py::test_operator_text_rule_in_init_template
отложено: К1.5 → pytest tests/test_operator_text_rule.py::test_old_forms_removed_and_pointers_present
отложено: К1.6 → pytest tests/test_operator_text_rule.py::test_contract_tests_and_anchors_updated
отложено: К1.8 → pytest tests/test_operator_text_rule.py::test_old_plan_marked_replaced

## Покрытие

| пункт | критерии |
|---|---|
| Г1 | К1.1, К1.2, К1.3, К1.4 |
| Г2 | К1.5, К1.6, К1.7 |
| Г3 | К1.8 |
| Г4 | К2.1, К2.2, К2.3, К2.4 |
| Г5 | К3.1, К3.2, К3.3 |
| Г6 | К3.4 |
