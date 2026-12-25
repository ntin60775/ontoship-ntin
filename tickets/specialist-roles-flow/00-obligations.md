# 00-obligations — валидатор критериев (--check)

спека: docs/plans/specialist-roles-flow.md
тикеты: tickets/specialist-roles-flow

## Нарушения

нарушений нет

## Отложенные тест-иды

отложено: К1.1 → pytest tests/test_skill_grilling.py::test_grilling_requires_boundary_and_interface_sections
отложено: К1.2 → pytest tests/test_ticket_criteria.py::test_boundary_sections_and_ui_scenario
отложено: К1.3 → pytest tests/test_skill_ship.py::test_architect_contract
отложено: К1.4 → pytest tests/test_skill_orchestrator.py::test_architect_contract
отложено: К1.5 → pytest tests/test_skill_ship.py::test_ui_tester_contract
отложено: К1.6 → pytest tests/test_skill_orchestrator.py::test_ui_tester_and_order_contract
отложено: К1.7 → pytest tests/test_flow_roles.py::test_role_reference_and_init_check
отложено: К1.8 → pytest tests/test_canon_sync.py::test_specialist_roles_carriers
отложено: К1.11 → pytest tests/test_upgrade_specialist_roles_flow.py::test_package_transition
отложено: К1.12 → pytest tests/test_upgrade_specialist_roles_flow.py::test_apply_stops_and_resumes

## Покрытие

| пункт | критерии |
|---|---|
| Г1 | К1.1, К1.2 |
| Г2 | К1.2 |
| Г3 | К1.3, К1.4 |
| Г4 | К1.2 |
| Г5 | К1.5, К1.6 |
| Г6 | К1.3, К1.4, К1.5, К1.6, К1.7, К1.9 |
| Г7 | К1.6, К1.7, К1.8, К1.10 |
| Г8 | К1.10, К1.11, К1.12, К1.13 |
| Г9 | К2.1, К2.2, К2.3, К2.4 |
