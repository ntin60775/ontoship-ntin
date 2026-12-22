# 00-obligations — валидатор критериев (--check)

спека: docs/plans/post-merge-review.md
тикеты: tickets/post-merge-review

## Нарушения

нарушений нет

## Отложенные тест-иды

отложено: К1.1 → pytest tests/test_pack_validator.py::test_manifest_phase_timeout_and_review_flag
отложено: К1.2 → pytest tests/test_pack_gates.py::test_stage_filter_order_and_phase_zero
отложено: К1.3 → pytest tests/test_pack_gates.py::test_gate_timeout_process_group_and_env
отложено: К1.4 → pytest tests/test_canon_sync.py::test_pack_phase_contract_anchors
отложено: К2.1 → pytest tests/test_skill_ship.py::test_post_merge_step_and_rollback_contract
отложено: К2.2 → pytest tests/test_skill_orchestrator.py::test_orchestrator_post_merge_and_rollback_contract
отложено: К2.3 → pytest tests/test_skill_orchestrator.py::test_post_merge_red_gate_refinement_limit
отложено: К2.4 → pytest tests/test_skill_ship.py::test_post_merge_report_and_cycle_contract
отложено: К3.1 → pytest tests/test_skill_ship.py::test_review_refs_and_report_contract
отложено: К3.2 → pytest tests/test_skill_orchestrator.py::test_review_stop_and_modes_contract
отложено: К3.3 → pytest tests/test_skill_ship.py::test_cleanup_review_refs_contract
отложено: К3.4 → pytest tests/test_canon_sync.py::test_manual_gates_and_closed_specs_contract
отложено: К4.3 → pytest tests/test_post_merge_release.py::test_release_record_minor_no_packages

## Покрытие

| пункт | критерии |
|---|---|
| Г1 | К1.1, К1.2, К1.3, К1.4 |
| Г2 | К1.2, К1.3 |
| Г3 | К2.1, К2.2 |
| Г4 | К3.1, К3.2, К3.3 |
| Г5 | К2.3, К3.2 |
| Г6 | К2.4, К3.1 |
| Г7 | К2.5, К3.5, К4.1 |
| Г8 | К4.2, К4.3, К4.4 |
| Г9 | К3.4 |
