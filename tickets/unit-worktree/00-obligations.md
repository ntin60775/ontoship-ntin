# 00-obligations — валидатор критериев (--check)

спека: docs/plans/unit-worktree.md
тикеты: tickets/unit-worktree

## Нарушения

нарушений нет

## Отложенные тест-иды

отложено: К1.1 → pytest tests/test_skill_ship.py::test_unit_worktree_lifecycle_contract
отложено: К1.2 → pytest tests/test_skill_orchestrator.py::test_unit_worktree_status_and_next_ticket
отложено: К1.3 → pytest tests/test_skill_ship.py::test_unit_worktree_session_and_gate_paths
отложено: К1.4 → pytest tests/test_skill_orchestrator.py::test_unit_worktree_lock_contract
отложено: К1.5 → pytest tests/test_unit_worktree_paths.py::test_symlink_entries_clean_and_removal
отложено: К1.6 → pytest tests/test_no_session_state.py::test_next_ticket_status_rule_sync
отложено: К2.1 → pytest tests/test_canon_sync.py::test_unit_worktree_order_and_ticket_refs
отложено: К2.2 → pytest tests/test_pack_gates.py::test_unit_postmerge_env_and_project_root
отложено: К2.3 → pytest tests/test_skill_ship.py::test_unit_merge_once_and_review_ask
отложено: К2.4 → pytest tests/test_unit_worktree_cycle.py::test_full_unit_merge_rollback_and_lock_cycle
отложено: К2.5 → pytest tests/test_skill_orchestrator.py::test_unit_modes_postmerge_limit_and_no_branch
отложено: К2.7 → pytest tests/test_skill_ship.py::test_unit_closed_specs_pack_and_digest
отложено: К3.1 → pytest tests/test_unit_worktree_probe_evidence.py::test_live_probe_flow_protocol
отложено: К3.2 → pytest tests/test_unit_worktree_probe_evidence.py::test_live_probe_environment_and_cleanup
отложено: К4.1 → pytest tests/test_upgrade_unit_worktree.py::test_unit_worktree_package_gate_contract
отложено: К4.2 → pytest tests/test_upgrade_unit_worktree.py::test_unit_worktree_package_manifest_and_text
отложено: К4.4 → pytest tests/test_upgrade_unit_worktree.py::test_ledger_major_entry_for_unit_worktree

## Покрытие

| пункт | критерии |
|---|---|
| Г1 | К1.1, К1.5 |
| Г2 | К1.2, К1.7 |
| Г3 | К2.1, К2.2, К2.3 |
| Г4 | К2.4, К2.5 |
| Г5 | К1.1, К1.3, К1.5 |
| Г6 | К1.4, К2.3, К2.5, К2.6 |
| Г7 | К4.1, К4.2, К4.3, К4.4 |
| Г8 | К3.1, К3.2 |
| Г9 | К1.6, К2.7 |
