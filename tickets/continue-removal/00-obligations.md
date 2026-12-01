# 00-obligations — валидатор критериев (--check)

спека: docs/plans/continue-removal.md
тикеты: tickets/continue-removal

## Нарушения

нарушений нет

## Отложенные тест-иды

отложено: К1.1 → pytest tests/test_skill_init.py::test_init_owns_exactly_three_files
отложено: К1.5 → pytest tests/test_skill_init.py::test_init_has_no_skeleton
отложено: К2.1 → pytest tests/test_no_session_state.py::test_artifact_is_gone
отложено: К2.2 → pytest tests/test_no_session_state.py::test_facts_inventory_needles
отложено: К2.3 → pytest tests/test_no_session_state.py::test_plans_index_shape
отложено: К2.4 → pytest tests/test_no_session_state.py::test_live_carriers_clean
отложено: К2.5 → pytest tests/test_no_session_state.py::test_deliver_mentions_file_once
отложено: К2.8 → pytest tests/test_no_session_state.py::test_plugin_removed
отложено: К3.1 → pytest tests/test_no_session_state.py::test_tickets_readme_budget
отложено: К3.2 → pytest tests/test_no_session_state.py::test_tracker_rules_pinned
отложено: К3.3 → pytest tests/test_no_session_state.py::test_next_ticket_rule
отложено: К3.4 → pytest tests/test_skill_ship.py::test_ticket_status_line_written
отложено: К3.5 → pytest tests/test_skill_ship.py::test_sync_gap_goes_to_ticket
отложено: К3.6 → pytest tests/test_no_session_state.py::test_unit_state_field
отложено: К3.8 → pytest tests/test_skill_ship.py::test_continuation_norms_have_homes
отложено: К4.1 → pytest tests/test_skill_deliver.py::test_cleanup_step_contract
отложено: К4.2 → pytest tests/test_skill_deliver.py::test_cleanup_absent_file_branch

## Покрытие

| пункт | критерии |
|---|---|
| Г1 | К2.1, К2.2 |
| Г2 | К2.3 |
| Г3 | К3.1, К3.2, К3.3, К3.6 |
| Г4 | К3.4, К3.5 |
| Г5 | К1.1, К1.2, К1.3, К1.4, К1.5 |
| Г6 | К4.1, К4.2, К4.3 |
| Г7 | К2.4, К2.5, К2.10 |
| Г8 | К2.6, К2.9 |
| Г9 | К2.7 |
| Г10 | К5.1, К5.2, К5.3, К5.4 |
| Г11 | К3.7, К3.8 |
| Г12 | К2.8 |
