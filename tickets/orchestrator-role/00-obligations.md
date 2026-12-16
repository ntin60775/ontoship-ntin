# 00-obligations — валидатор критериев (--check)

спека: docs/plans/orchestrator-role.md
тикеты: tickets/orchestrator-role

## Нарушения

нарушений нет

## Отложенные тест-иды

отложено: К1.1 → pytest tests/test_skill_orchestrator.py::test_skill_bundle_is_registered
отложено: К1.2 → pytest tests/test_skill_orchestrator.py::test_start_command_is_named
отложено: К1.4 → pytest tests/test_skill_orchestrator.py::test_start_reads_state_and_stops
отложено: К1.5 → pytest tests/test_skill_orchestrator.py::test_expected_roles_and_hard_stops
отложено: К2.1 → pytest tests/test_skill_orchestrator.py::test_roles_and_delegation_contract
отложено: К2.2 → pytest tests/test_skill_orchestrator.py::test_worktree_isolation_and_merge_contract
отложено: К2.3 → pytest tests/test_skill_orchestrator.py::test_loop_limit_panel_autoacceptance_and_report
отложено: К2.4 → pytest tests/test_skill_orchestrator.py::test_two_diagrams_and_no_acceptance_edge

## Покрытие

| пункт | критерии |
|---|---|
| Г1 | К1.1, К1.2, К1.3, К1.6 |
| Г2 | К1.4, К1.5, К1.6 |
| Г3 | К2.1, К2.2, К2.6, К2.7 |
| Г4 | К2.3, К2.6, К2.7 |
| Г5 | К2.4, К2.5, К2.6, К2.7 |
| Г6 | К3.1, К3.2, К3.3, К3.4 |
| Г7 | К4.1, К4.2, К4.3 |
