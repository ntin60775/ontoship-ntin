# 00-obligations — валидатор критериев (--check)

спека: docs/plans/dry-contract.md
тикеты: tickets/dry-contract

## Нарушения

нарушений нет

## Отложенные тест-иды

отложено: К1.1 → pytest tests/test_skill_grilling.py::test_spec_genre_contract_and_records_zones
отложено: К1.2 → pytest tests/test_skill_kb_curate.py::test_plan_genre_ontology_parity
отложено: К1.3 → pytest tests/test_ticket_criteria.py::test_process_state_in_gotovo_reds
отложено: К1.4 → pytest tests/test_traceability.py::test_single_source_rule_and_gate_link
отложено: К2.1 → pytest tests/test_canon_sync.py::test_canon_genre_and_mirror_parity
отложено: К3.2 → pytest tests/test_traceability.py::test_spec_markers_use_gotovo_id
отложено: К3.4 → pytest tests/test_traceability.py::test_invariant_target_canon_markers_unchanged
отложено: К4.1 → pytest tests/test_skill_ship.py::test_executor_input_slice
отложено: К4.2 → pytest tests/test_review_roles.py::test_role_input_domain_per_review_output
отложено: К4.3 → pytest tests/test_skill_critic.py::test_first_pass_reads_whole_spec
отложено: К4.4 → pytest tests/test_skill_ship.py::test_invariant_source_delivered
отложено: К5.1 → pytest tests/test_assertion_diff.py::test_extract_and_compare_contract
отложено: К7.1 → pytest tests/test_skill_critic.py::test_critic_reads_current_truth_no_addenda
отложено: К7.2 → pytest tests/test_skill_critic.py::test_supersession_marks_preserved_and_distinguished
отложено: К9.1 → pytest tests/test_skill_ship.py::test_issue_filed_locally
отложено: К9.2 → pytest tests/test_scope.py::test_issues_excluded_from_corpus
отложено: К9.5 → pytest tests/test_skill_ship.py::test_no_remote_invariant_guard

## Покрытие

| пункт | критерии |
|---|---|
| Г1 | К1.1, К1.2, К1.5, К2.1, К2.2, К2.3, К2.4 |
| Г2 | К7.1, К7.2, К7.3, К7.4 |
| Г3 | К3.1, К3.2, К3.3, К3.4 |
| Г4 | К4.1, К4.2, К4.3, К4.4 |
| Г5 | К1.3, К1.5 |
| Г6 | К1.4 |
| Г7 | К5.1, К5.2, К5.3, К5.4, К5.5, К6.1, К6.2, К6.3, К6.4, К6.5 |
| Г8 | К8.1, К8.2, К8.3, К8.4, К8.5 |
| Г9 | К9.1, К9.2, К9.3, К9.4, К9.5 |
