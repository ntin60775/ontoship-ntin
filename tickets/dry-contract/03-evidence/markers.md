# 03-evidence — конверсия spec:-маркеров на планы

Карта всех 417 plan-маркеров базы: номер, тест-функция, было → стало.
Порядок — по файлу теста и позиции в файле. Адрес — `#Г<n>`; пункт
«Готово» с этим ID существует в спеке (валидатор
`test_spec_markers_use_gotovo_id`). Один маркер (`test_skill_init.py::
test_block_is_verbatim_and_has_one_marker_pair`) нёс два адреса планов и
раздвоен на два маркера; другой (`test_gitignore_set_is_five_lines`)
нёс второй адрес прозой — сведён к одному адресу. Плюс два новых
гейта тикета несут по одному маркеру `#Г3` (не конверсия).

## Расхождения с замером спеки

Замер спеки (Context): 425 spec: (407 на планы, 18 канон/reference),
223 invariant:, 27 target:, 51 не-Готово. Живой замер базы 5d83bcd —
435 spec: (417 на планы), 223 invariant:, 28 target:, 52 не-Готово.
Причины:

- +10 plan-маркеров — тикеты 01 и 02 (по два маркера в каждом файле:
  `test_canon_sync.py`, `test_skill_grilling.py`, `test_skill_kb_curate.py`,
  `test_ticket_criteria.py`, `test_traceability.py`; все — на
  `dry-contract.md` Г1/Г5/Г6);
- +1 target: — `target: 01 review P2 — пустая строка внутри пункта
  «Готово» не рвёт` в `test_ticket_criteria.py` (тикет 01);
- 51 → 52 не-Готово — критерий `#готово,` (опечатка с запятой,
  `harness-agnostic`) замер спеки счёл Готово-маркером;
- invariant: 223 и канон 18 — без изменений.

| # | тест | было | стало |
|---|---|---|---|
| 1 | test_baseline_standards.py::модуль | standards-autoship#готово | standards-autoship#Г4 |
| 2 | test_baseline_standards.py::модуль | standards-autoship#решения | standards-autoship#Г4 |
| 3 | test_baseline_standards.py::test_step_is_described_in_the_pack_skill | standards-autoship#готово | standards-autoship#Г4 |
| 4 | test_baseline_standards.py::test_document_exists_and_is_approved | standards-autoship#готово | standards-autoship#Г4 |
| 5 | test_baseline_standards.py::test_document_is_linked_from_the_folder_index | standards-autoship#готово | standards-autoship#Г4 |
| 6 | test_baseline_standards.py::test_init_three_file_contract_is_untouched | continue-removal#готово | continue-removal#Г5 |
| 7 | test_bundle_references.py::модуль | bundle-references#готово | bundle-references#Г1 |
| 8 | test_bundle_references.py::модуль | bundle-references#рамки | bundle-references#Г1 |
| 9 | test_bundle_references.py::test_six_references_point_at_existing_bundle_files | bundle-references#готово | bundle-references#Г1 |
| 10 | test_bundle_references.py::test_every_referencing_step_carries_the_guard | bundle-references#готово | bundle-references#Г2 |
| 11 | test_bundle_references.py::test_old_kb_carriers_left_the_skill_bodies | bundle-references#готово | bundle-references#Г1 |
| 12 | test_bundle_references.py::test_old_kb_carriers_left_the_skill_bodies | canon-section-in-bundles#готово | canon-section-in-bundles#Г2 |
| 13 | test_bundle_references.py::test_canon_path_left_the_reference_files | canon-section-in-bundles#готово | canon-section-in-bundles#Г1 |
| 14 | test_bundle_references.py::test_order_step_crosslinks_the_bundle_section | canon-section-in-bundles#готово | canon-section-in-bundles#Г2 |
| 15 | test_bundle_references.py::test_method_section_guard_can_fail_per_skill | canon-section-in-bundles#готово | canon-section-in-bundles#Г3 |
| 16 | test_bundle_references.py::test_bundle_reference_links_resolve | bundle-references#готово | bundle-references#Г1 |
| 17 | test_bundle_references.py::test_bundle_files_carry_no_repo_paths | bundle-references#рамки | bundle-references#Г1 |
| 18 | test_bundle_references.py::test_bundle_files_carry_no_repo_paths | dsh-adaptation#готово | dsh-adaptation#Г5 |
| 19 | test_bundle_references.py::test_run_reference_carries_the_dsh_procedure | dsh-adaptation#готово | dsh-adaptation#Г5 |
| 20 | test_canon_sync.py::модуль | bundle-references#готово | bundle-references#Г3 |
| 21 | test_canon_sync.py::модуль | critic-consilium#готово | critic-consilium#Г4 |
| 22 | test_canon_sync.py::модуль | canon-section-in-bundles#готово | canon-section-in-bundles#Г1 |
| 23 | test_canon_sync.py::модуль | standards-autoship#готово | standards-autoship#Г10 |
| 24 | test_canon_sync.py::модуль | core-team-boundaries#готово | core-team-boundaries#Г1 |
| 25 | test_canon_sync.py::test_canon_genre_and_mirror_parity | dry-contract#готово | dry-contract#Г1 |
| 26 | test_canon_sync.py::test_canon_genre_and_mirror_parity_can_fail | dry-contract#готово | dry-contract#Г1 |
| 27 | test_canon_sync.py::test_kb_page_names_its_bundle_carrier | bundle-references#готово | bundle-references#Г3 |
| 28 | test_canon_sync.py::test_manual_gates_shape | standards-autoship#готово | standards-autoship#Г10 |
| 29 | test_canon_sync.py::test_manual_gates_shape | core-team-boundaries#готово | core-team-boundaries#Г1 |
| 30 | test_canon_sync.py::test_boundaries_anchors_can_fail | core-team-boundaries#готово | core-team-boundaries#Г1 |
| 31 | test_canon_sync.py::test_dsh_boundaries_anchors_can_fail | core-team-boundaries#готово | core-team-boundaries#Г1 |
| 32 | test_canon_sync.py::test_gate_anchors_in_canon_and_mirror | formal-convergence#готово | formal-convergence#Г1 |
| 33 | test_canon_sync.py::test_critic_invariant_priority_clause | critic-canon#готово | critic-canon#Г1 |
| 34 | test_engine.py::test_engine_is_one_auditable_file | core-kb#готово-4 | core-kb#Г4 |
| 35 | test_engine.py::test_cmd_lint_is_short_and_orchestrates_helpers | core-kb#готово-4 | core-kb#Г4 |
| 36 | test_engine.py::test_engine_length_stays_within_the_measured_cap | kb-scope#готово-8 | kb-scope#Г8 |
| 37 | test_engine.py::test_package_root_in_this_repo | core-kb#готово-4 | core-kb#Г4 |
| 38 | test_engine.py::test_package_root_in_an_install_copy | core-kb#готово-4 | core-kb#Г4 |
| 39 | test_engine.py::test_removed_commands_and_registry_symbols_are_gone | core-kb#готово-4 | core-kb#Г4 |
| 40 | test_engine.py::test_lint_never_emits_i7 | core-kb#готово-4 | core-kb#Г4 |
| 41 | test_engine.py::test_version_cli | core-kb#готово-2 | core-kb#Г2 |
| 42 | test_engine.py::test_index_search_and_stat | core-kb#готово-2 | core-kb#Г2 |
| 43 | test_engine.py::test_search_before_index_is_a_named_refusal | core-kb#готово-2 | core-kb#Г2 |
| 44 | test_engine.py::test_cli_clean_kb_lint_strict_exit0 | core-kb#готово-3 | core-kb#Г3 |
| 45 | test_engine.py::test_demo_flow_red_green | core-kb#готово-2 | core-kb#Г2 |
| 46 | test_engine.py::test_stat_json_contract | core-kb#готово-2 | core-kb#Г2 |
| 47 | test_engine.py::test_map_writes_self_contained_html | core-kb#готово-2 | core-kb#Г2 |
| 48 | test_install.py::модуль | workflow-skills#готово | workflow-skills#Г5 |
| 49 | test_install.py::модуль | onto-doc#готово | onto-doc#Г3 |
| 50 | test_install.py::модуль | review-loose-ends#готово | review-loose-ends#Г1 |
| 51 | test_install.py::модуль | canon-section-in-bundles#готово | canon-section-in-bundles#Г2 |
| 52 | test_install.py::модуль | standards-autoship#готово | standards-autoship#Г7 |
| 53 | test_install.py::модуль | core-team-boundaries#готово | core-team-boundaries#Г1 |
| 54 | test_install.py::модуль | core-team-boundaries#готово | core-team-boundaries#Г3 |
| 55 | test_install.py::test_installer_is_executable | harness-agnostic#готово | harness-agnostic#Г1 |
| 56 | test_install.py::test_bundle_carriers_stay_in_parity_with_the_installer | review-loose-ends#готово | review-loose-ends#Г1 |
| 57 | test_install.py::test_harnesses_carries_no_bundle_count | review-loose-ends#готово | review-loose-ends#Г3 |
| 58 | test_install.py::test_bundle_count_is_derived_from_skills | core-team-boundaries#готово | core-team-boundaries#Г1 |
| 59 | test_install.py::test_onto_doc_joins_the_install_channel | onto-doc#готово | onto-doc#Г3 |
| 60 | test_install.py::test_fresh_install_links_every_bundle_and_writes_nothing_else | onto-doc#готово | onto-doc#Г3 |
| 61 | test_install.py::test_second_install_is_idempotent | workflow-skills#готово | workflow-skills#Г5 |
| 62 | test_install.py::test_check_is_clean_and_read_only | workflow-skills#готово | workflow-skills#Г5 |
| 63 | test_install.py::test_check_on_a_fresh_project_names_every_missing_skill_without_writing | workflow-skills#готово | workflow-skills#Г5 |
| 64 | test_install.py::test_check_names_each_missing_or_wrong_link | workflow-skills#готово | workflow-skills#Г5 |
| 65 | test_install.py::test_check_warns_about_legacy_entries_without_deleting_them | harness-agnostic#готово | harness-agnostic#Г2 |
| 66 | test_install.py::test_copy_install_removes_legacy_symlinks | harness-agnostic#готово | harness-agnostic#Г1 |
| 67 | test_install.py::test_install_archives_and_removes_real_legacy_copies | harness-agnostic#готово | harness-agnostic#Г1 |
| 68 | test_install.py::test_install_refuses_when_archive_cannot_be_written | harness-agnostic#готово | harness-agnostic#Г1 |
| 69 | test_install.py::test_check_names_real_legacy_copies_without_touching_them | harness-agnostic#готово | harness-agnostic#Г2 |
| 70 | test_install.py::test_chain_is_retired_from_the_core | core-team-boundaries#готово | core-team-boundaries#Г3 |
| 71 | test_install.py::test_check_names_a_retired_bundle_without_deleting_it | core-team-boundaries#готово | core-team-boundaries#Г3 |
| 72 | test_install.py::test_check_names_a_retired_bundle_in_legacy_roots | core-team-boundaries#готово | core-team-boundaries#Г3 |
| 73 | test_install.py::test_copy_install_is_detached | workflow-skills#готово | workflow-skills#Г5 |
| 74 | test_install.py::test_second_copy_run_is_idempotent_and_detects_drift | workflow-skills#готово | workflow-skills#Г5 |
| 75 | test_install.py::test_dry_run_plans_a_link_install_without_writing | install-dry-run#готово | install-dry-run#Г1 |
| 76 | test_install.py::test_dry_run_reports_a_complete_link_install_as_unchanged | install-dry-run#готово | install-dry-run#Г1 |
| 77 | test_install.py::test_dry_run_runs_preflight_and_refuses_like_a_real_install | install-dry-run#готово | install-dry-run#Г2 |
| 78 | test_install.py::test_dry_run_refuses_a_blocked_install_root | install-dry-run#готово | install-dry-run#Г2 |
| 79 | test_install.py::test_dry_run_rejects_check | install-dry-run#готово | install-dry-run#Г2 |
| 80 | test_install.py::test_dry_run_plans_a_copy_install_without_writing | install-dry-run#готово | install-dry-run#Г3 |
| 81 | test_install.py::test_dry_run_reports_a_complete_copy_install_as_unchanged | install-dry-run#готово | install-dry-run#Г3 |
| 82 | test_install.py::test_dry_run_copy_refuses_a_drifted_copy_like_a_real_install | install-dry-run#готово | install-dry-run#Г3 |
| 83 | test_install.py::test_usage_names_dry_run | install-dry-run#готово | install-dry-run#Г4 |
| 84 | test_install.py::test_install_carries_bundle_references | bundle-references#готово | bundle-references#Г4 |
| 85 | test_install.py::test_method_section_references_resolve_after_install | canon-section-in-bundles#готово | canon-section-in-bundles#Г2 |
| 86 | test_install.py::test_copy_install_carries_the_role_registry | role-registry#готово-4 | role-registry#Г4 |
| 87 | test_kb_flow.py::модуль | standards-autoship#готово | standards-autoship#Г13 |
| 88 | test_kb_flow.py::модуль | core-team-boundaries#готово | core-team-boundaries#Г1 |
| 89 | test_kb_flow.py::test_harnesses_carry_the_chain_and_projections | standards-autoship#готово | standards-autoship#Г13 |
| 90 | test_kb_flow.py::test_harnesses_carry_the_chain_and_projections | core-team-boundaries#готово | core-team-boundaries#Г1 |
| 91 | test_kb_flow.py::test_pack_reference_exists_and_is_linked | standards-autoship#готово | standards-autoship#Г13 |
| 92 | test_kb_flow.py::test_skills_index_describes_projection_validation | standards-autoship#готово | standards-autoship#Г13 |
| 93 | test_kb_flow.py::test_dsh_first_pass_block | critic-canon#готово | critic-canon#Г2 |
| 94 | test_lint_paths.py::test_existing_but_unselectable_path_refuses | core-kb#готово-3 | core-kb#Г3 |
| 95 | test_lint_paths.py::test_canonical_path_does_not_refuse | core-kb#готово-3 | core-kb#Г3 |
| 96 | test_lint_paths.py::test_selection_narrows_only_per_file_checks | core-kb#готово-3 | core-kb#Г3 |
| 97 | test_lint_paths.py::test_full_run_reports_all_per_file_issues | core-kb#готово-3 | core-kb#Г3 |
| 98 | test_lint_paths.py::test_cli_refusal_exit2_stderr_stdout_empty | core-kb#готово-3 | core-kb#Г3 |
| 99 | test_lint_paths.py::test_cli_refusal_without_strict_is_still_exit2 | core-kb#готово-3 | core-kb#Г3 |
| 100 | test_lint_paths.py::test_cli_dir_argument_refuses_instead_of_silent_clean | core-kb#готово-3 | core-kb#Г3 |
| 101 | test_lint_paths.py::test_cli_mixed_paths_exit2 | core-kb#готово-3 | core-kb#Г3 |
| 102 | test_lint_paths.py::test_cli_existing_path_keeps_previous_exit_and_channels | core-kb#готово-3 | core-kb#Г3 |
| 103 | test_lint_paths.py::test_cli_without_strict_dirty_kb_still_exit0 | core-kb#готово-3 | core-kb#Г3 |
| 104 | test_method_contract.py::модуль | core-team-boundaries#готово | core-team-boundaries#Г2 |
| 105 | test_method_contract.py::test_reference_file_carries_contract_3 | core-team-boundaries#готово | core-team-boundaries#Г2 |
| 106 | test_no_session_state.py::модуль | continue-removal#готово | continue-removal#Г1 |
| 107 | test_no_session_state.py::модуль | continue-removal#готово | continue-removal#Г2 |
| 108 | test_no_session_state.py::модуль | continue-removal#готово | continue-removal#Г3 |
| 109 | test_no_session_state.py::модуль | continue-removal#готово | continue-removal#Г7 |
| 110 | test_no_session_state.py::модуль | continue-removal#готово | continue-removal#Г12 |
| 111 | test_no_session_state.py::test_artifact_is_gone | continue-removal#готово | continue-removal#Г1 |
| 112 | test_no_session_state.py::test_facts_inventory_needles | continue-removal#готово | continue-removal#Г1 |
| 113 | test_no_session_state.py::test_plans_index_shape | continue-removal#готово | continue-removal#Г2 |
| 114 | test_no_session_state.py::test_live_carriers_clean | continue-removal#готово | continue-removal#Г7 |
| 115 | test_no_session_state.py::test_deliver_mentions_file_once | continue-removal#готово | continue-removal#Г7 |
| 116 | test_no_session_state.py::test_plugin_removed | continue-removal#готово | continue-removal#Г12 |
| 117 | test_no_session_state.py::test_tickets_readme_budget | continue-removal#готово | continue-removal#Г3 |
| 118 | test_no_session_state.py::test_tracker_rules_pinned | continue-removal#готово | continue-removal#Г3 |
| 119 | test_no_session_state.py::test_next_ticket_rule | continue-removal#готово | continue-removal#Г3 |
| 120 | test_no_session_state.py::test_unit_state_field | continue-removal#готово | continue-removal#Г3 |
| 121 | test_pack_channel.py::модуль | standards-autoship#готово | standards-autoship#Г2 |
| 122 | test_pack_channel.py::модуль | standards-autoship#готово | standards-autoship#Г2 |
| 123 | test_pack_channel.py::test_pack_link_install_and_idempotence | standards-autoship#готово | standards-autoship#Г2 |
| 124 | test_pack_channel.py::test_pack_copy_install_is_detached | standards-autoship#готово | standards-autoship#Г2 |
| 125 | test_pack_channel.py::test_installed_pack_dir_matches_manifest_name | standards-autoship#готово | standards-autoship#Г2 |
| 126 | test_pack_channel.py::test_invalid_source_installs_nothing | standards-autoship#готово | standards-autoship#Г2 |
| 127 | test_pack_channel.py::test_pack_channel_does_not_install_skills | standards-autoship#готово | standards-autoship#Г2 |
| 128 | test_pack_channel.py::test_dry_run_pack_writes_nothing | standards-autoship#готово | standards-autoship#Г2 |
| 129 | test_pack_channel.py::test_pack_usage_errors | standards-autoship#готово | standards-autoship#Г2 |
| 130 | test_pack_channel.py::test_check_names_a_non_directory_packs_root | standards-autoship#готово | standards-autoship#Г2 |
| 131 | test_pack_channel.py::test_check_report_stays_line_based_for_wild_names | standards-autoship#готово | standards-autoship#Г2 |
| 132 | test_pack_channel.py::test_link_refuses_to_replace_a_copy | standards-autoship#готово | standards-autoship#Г2 |
| 133 | test_pack_channel.py::test_check_validates_installed_packs | standards-autoship#готово | standards-autoship#Г2 |
| 134 | test_pack_channel.py::test_check_names_a_broken_pack | standards-autoship#готово | standards-autoship#Г2 |
| 135 | test_pack_channel.py::test_check_without_packs_stays_ok | standards-autoship#готово | standards-autoship#Г2 |
| 136 | test_pack_channel.py::test_skills_array_unchanged_by_pack_channel | standards-autoship#готово | standards-autoship#Г2 |
| 137 | test_pack_gates.py::модуль | standards-autoship#готово | standards-autoship#Г8 |
| 138 | test_pack_gates.py::модуль | standards-autoship#ограничения | standards-autoship#Г8 |
| 139 | test_pack_gates.py::test_runner_is_a_stdlib_bundle_file | standards-autoship#готово | standards-autoship#Г8 |
| 140 | test_pack_gates.py::test_usage_refusals_are_named | standards-autoship#ограничения | standards-autoship#Г8 |
| 141 | test_pack_gates.py::test_no_packs_is_a_named_zero | standards-autoship#готово | standards-autoship#Г8 |
| 142 | test_pack_gates.py::test_reference_pack_gate_runs_green | standards-autoship#готово | standards-autoship#Г8 |
| 143 | test_pack_gates.py::test_expect_exit_is_compared_not_assumed | standards-autoship#готово | standards-autoship#Г8 |
| 144 | test_pack_gates.py::test_command_runs_without_shell_interpretation | standards-autoship#ограничения | standards-autoship#Г8 |
| 145 | test_pack_gates.py::test_command_runs_in_the_project_environment | standards-autoship#готово | standards-autoship#Г8 |
| 146 | test_pack_gates.py::test_missing_command_is_a_red_gate_not_a_crash | standards-autoship#готово | standards-autoship#Г8 |
| 147 | test_pack_gates.py::test_invalid_manifest_is_the_validator_refusal | standards-autoship#ограничения | standards-autoship#Г8 |
| 148 | test_pack_gates.py::test_mixed_packs_refuse_before_any_gate_runs | standards-autoship#ограничения | standards-autoship#Г8 |
| 149 | test_pack_gates.py::test_non_executable_command_is_a_red_gate_not_a_crash | standards-autoship#готово | standards-autoship#Г8 |
| 150 | test_pack_gates.py::test_packs_root_is_a_file_is_a_named_refusal | standards-autoship#готово | standards-autoship#Г8 |
| 151 | test_pack_gates.py::test_timeout_is_a_red_gate_with_a_named_reason | standards-autoship#готово | standards-autoship#Г8 |
| 152 | test_pack_gates.py::test_two_packs_one_red_names_both_and_the_count | standards-autoship#готово | standards-autoship#Г8 |
| 153 | test_pack_gates.py::test_gate_stderr_is_shown_on_red | standards-autoship#готово | standards-autoship#Г8 |
| 154 | test_pack_validator.py::модуль | standards-autoship#готово | standards-autoship#Г1 |
| 155 | test_pack_validator.py::test_reference_pack_is_valid | standards-autoship#готово | standards-autoship#Г1 |
| 156 | test_pack_validator.py::test_minimal_manifest_without_optional_keys | standards-autoship#готово | standards-autoship#Г1 |
| 157 | test_pack_validator.py::test_gate_without_expect_exit_is_valid | standards-autoship#готово | standards-autoship#Г1 |
| 158 | test_pack_validator.py::test_contract_mutations_are_named_refusals | standards-autoship#готово | standards-autoship#Г1 |
| 159 | test_pack_validator.py::test_symlink_out_of_pack_is_a_named_refusal | standards-autoship#готово | standards-autoship#Г1 |
| 160 | test_pack_validator.py::test_missing_manifest_is_a_named_refusal | standards-autoship#готово | standards-autoship#Г1 |
| 161 | test_pack_validator.py::test_broken_json_is_a_named_refusal | standards-autoship#готово | standards-autoship#Г1 |
| 162 | test_pack_validator.py::test_non_object_manifest_is_a_named_refusal | standards-autoship#готово | standards-autoship#Г1 |
| 163 | test_pack_validator.py::test_unreadable_manifest_is_a_named_refusal | standards-autoship#готово | standards-autoship#Г1 |
| 164 | test_pack_validator.py::test_directory_name_mismatch_is_a_named_refusal | standards-autoship#готово | standards-autoship#Г1 |
| 165 | test_pack_validator.py::test_refusal_redacts_untrusted_text | standards-autoship#готово | standards-autoship#Г1 |
| 166 | test_pack_validator.py::test_usage_errors_share_the_refusal_contour | standards-autoship#готово | standards-autoship#Г1 |
| 167 | test_redact.py::test_lint_stdout_redacted | core-kb#готово-2 | core-kb#Г2 |
| 168 | test_review_roles.py::модуль | review-config#готово | review-config#Г8 |
| 169 | test_review_roles.py::модуль | standards-autoship#решения | standards-autoship#Г13 |
| 170 | test_review_roles.py::модуль | dsh-adaptation#готово | dsh-adaptation#Г1 |
| 171 | test_review_roles.py::модуль | review-config#решения | review-config#Г8 |
| 172 | test_review_roles.py::модуль | evidence-verification#готово | evidence-verification#Г3 |
| 173 | test_review_roles.py::test_reference_exists_with_sound_frontmatter | review-config#готово | review-config#Г8 |
| 174 | test_review_roles.py::test_reference_carries_the_base_set_role_contracts | review-config#решения | review-config#Г8 |
| 175 | test_review_roles.py::test_reference_states_input_output_and_independence | review-output#готово | review-output#Г1 |
| 176 | test_review_roles.py::test_panel_output_contract_lives_in_the_preamble_of_both_carriers | review-output#готово | review-output#Г1 |
| 177 | test_review_roles.py::test_fallback_cleanup_is_recorded_and_live_plans_are_clean | review-output#готово | review-output#Г5 |
| 178 | test_review_roles.py::test_live_panel_carriers_carry_no_fallback | review-output#готово | review-output#Г5 |
| 179 | test_review_roles.py::test_reference_carries_the_pack_rules | standards-autoship#решения | standards-autoship#Г13 |
| 180 | test_review_roles.py::test_reference_names_the_core_pack_assembly_and_route_stop | standards-autoship#готово | standards-autoship#Г3 |
| 181 | test_review_roles.py::test_reviewer_tests_checks_artifact_expectation_and_discrepancies | evidence-verification#готово | evidence-verification#Г3 |
| 182 | test_review_roles.py::test_harnesses_describe_the_review_way_and_keep_the_qoder_gap | dsh-adaptation#готово | dsh-adaptation#Г1 |
| 183 | test_review_roles.py::test_retired_dsh_gap_phrases_left_the_carriers | dsh-adaptation#готово | dsh-adaptation#Г1 |
| 184 | test_review_roles.py::test_reference_is_linked_from_the_folder_index | review-config#готово | review-config#Г8 |
| 185 | test_role_registry.py::модуль | role-registry#готово | role-registry#Г2 |
| 186 | test_role_registry.py::модуль | registry-source#готово | registry-source#Г2 |
| 187 | test_role_registry.py::test_registry_carries_data_with_the_two_tuples | role-registry#готово-1 | role-registry#Г1 |
| 188 | test_role_registry.py::test_registry_holds_two_way_parity_now | role-registry#готово-2 | role-registry#Г2 |
| 189 | test_role_registry.py::test_a_mutated_carrier_is_named_by_the_probe | role-registry#готово-2 | role-registry#Г2 |
| 190 | test_role_registry.py::test_init_pool_carries_the_invariant | registry-source#готово | registry-source#Г4 |
| 191 | test_role_registry.py::test_committed_registry_carries_roles_and_the_pool | registry-source#готово | registry-source#Г1 |
| 192 | test_role_registry.py::test_a_structurally_valid_route_change_is_green | registry-source#готово | registry-source#Г7 |
| 193 | test_sa08_unfreeze.py::модуль | core-team-boundaries#готово | core-team-boundaries#Г7 |
| 194 | test_sa08_unfreeze.py::test_sa08_text_carries_the_smoke_contract | core-team-boundaries#готово | core-team-boundaries#Г7 |
| 195 | test_scope.py::test_scope_cuts_lint_corpus | kb-scope#готово-1 | kb-scope#Г1 |
| 196 | test_scope.py::test_scope_cuts_index_stat_search_map | kb-scope#готово-1 | kb-scope#Г1 |
| 197 | test_scope.py::test_slashed_prefix_cuts_subtree_only | kb-scope#готово-1 | kb-scope#Г1 |
| 198 | test_scope.py::test_prefix_naming_a_file_works | kb-scope#готово-3 | kb-scope#Г3 |
| 199 | test_scope.py::test_invalid_scope_refuses | kb-scope#готово-3 | kb-scope#Г3 |
| 200 | test_scope.py::test_scope_line_appears_with_exclusions | kb-scope#готово-4 | kb-scope#Г4 |
| 201 | test_scope.py::test_empty_scope_list_still_prints_no_counts | kb-scope#готово-4 | kb-scope#Г4 |
| 202 | test_scope.py::test_dead_prefix_still_reports_zero | kb-scope#готово-4 | kb-scope#Г4 |
| 203 | test_scope.py::test_scope_file_replacing_folder_refuses | kb-scope#готово-3 | kb-scope#Г3 |
| 204 | test_scope.py::test_json_scalar_instead_of_object_refuses | kb-scope#готово-3 | kb-scope#Г3 |
| 205 | test_scope.py::test_selection_prints_two_lines | kb-scope#готово-5 | kb-scope#Г5 |
| 206 | test_scope.py::test_dir_finding_stays_outside_selection | kb-scope#готово-5 | kb-scope#Г5 |
| 207 | test_scope.py::test_stat_json_carries_scope | kb-scope#готово-7 | kb-scope#Г7 |
| 208 | test_scope.py::test_stat_json_scope_is_zero_without_file | kb-scope#готово-7 | kb-scope#Г7 |
| 209 | test_scope.py::test_i10_cut_subtree_silences_the_parent | kb-scope#готово-1 | kb-scope#Г1 |
| 210 | test_scope.py::test_i10_cut_index_makes_no_finding_on_itself | kb-scope#готово-1 | kb-scope#Г1 |
| 211 | test_scope.py::test_i10_chain_needs_the_root_index_in_the_corpus | kb-scope#готово-1 | kb-scope#Г1 |
| 212 | test_scope.py::test_edge_to_an_excluded_target_is_not_an_orphan | kb-scope#готово-1 | kb-scope#Г1 |
| 213 | test_skill_critic.py::модуль | critic-consilium#готово | critic-consilium#Г1 |
| 214 | test_skill_critic.py::test_skill_is_a_discoverable_directory_bundle | critic-consilium#готово | critic-consilium#Г1 |
| 215 | test_skill_critic.py::test_skill_is_model_invoked_before_slicing | critic-consilium#готово | critic-consilium#Г1 |
| 216 | test_skill_critic.py::test_members_read_the_whole_spec_with_three_two_three_focuses | critic-consilium#готово | critic-consilium#Г1 |
| 217 | test_skill_critic.py::test_members_are_isolated_and_write_raw_reports | critic-consilium#готово | critic-consilium#Г1 |
| 218 | test_skill_critic.py::test_pool_routes_are_distinct_and_dead_routes_do_not_substitute | critic-consilium#готово | critic-consilium#Г2 |
| 219 | test_skill_critic.py::test_quorum_and_chairman_failure_stop_the_pass | critic-consilium#готово | critic-consilium#Г1 |
| 220 | test_skill_critic.py::test_chairman_merges_without_findings_or_verdicts | critic-consilium#готово | critic-consilium#Г1 |
| 221 | test_skill_critic.py::test_triage_keeps_operator_decisions_and_plan_gate | critic-consilium#готово | critic-consilium#Г1 |
| 222 | test_skill_critic.py::test_gate_report_is_the_file_to_tickets_reads | critic-consilium#готово | critic-consilium#Г7 |
| 223 | test_skill_critic.py::test_manual_probe_is_an_exception_not_a_gate | critic-consilium#готово | critic-consilium#Г10 |
| 224 | test_skill_critic.py::test_skill_hardcodes_no_pool_route | registry-source#готово | registry-source#Г3 |
| 225 | test_skill_critic.py::test_skill_hardcodes_no_corpus_content | critic-canon#готово | critic-canon#Г2 |
| 226 | test_skill_critic.py::test_catalog_names_the_first_pass | critic-canon#готово | critic-canon#Г2 |
| 227 | test_skill_critic.py::test_first_pass_norm | critic-canon#готово | critic-canon#Г2 |
| 228 | test_skill_critic.py::test_pool_routes_come_from_config_and_are_distinct | registry-source#готово | registry-source#Г3 |
| 229 | test_skill_critic.py::test_critic_anchors_to_the_bundle_section | canon-section-in-bundles#готово | canon-section-in-bundles#Г2 |
| 230 | test_skill_deliver.py::модуль | deliver#готово | deliver#Г1 |
| 231 | test_skill_deliver.py::модуль | deliver#протокол-deliver | deliver#Г1 |
| 232 | test_skill_deliver.py::модуль | continue-removal#готово | continue-removal#Г6 |
| 233 | test_skill_deliver.py::модуль | deliver#контракт-акта | deliver#Г1 |
| 234 | test_skill_deliver.py::модуль | deliver#решения | deliver#Г1 |
| 235 | test_skill_deliver.py::test_bundle_carries_the_protocol_and_the_act_contract | deliver#готово | deliver#Г1 |
| 236 | test_skill_deliver.py::test_description_carries_intent_without_paraphrase_literals | deliver#готово | deliver#Г1 |
| 237 | test_skill_deliver.py::test_cleanup_step_contract | continue-removal#готово | continue-removal#Г6 |
| 238 | test_skill_deliver.py::test_cleanup_absent_file_branch | continue-removal#готово | continue-removal#Г6 |
| 239 | test_skill_grilling.py::модуль | workflow-skills#готово | workflow-skills#Г1 |
| 240 | test_skill_grilling.py::модуль | workflow-skills#ограничения | workflow-skills#Г1 |
| 241 | test_skill_grilling.py::модуль | evidence-verification#готово | evidence-verification#Г5 |
| 242 | test_skill_grilling.py::модуль | evidence-verification#готово | evidence-verification#Г7 |
| 243 | test_skill_grilling.py::модуль | plan-gate-ask#готово | plan-gate-ask#Г1 |
| 244 | test_skill_grilling.py::модуль | standards-autoship#готово | standards-autoship#Г5 |
| 245 | test_skill_grilling.py::модуль | dry-contract#готово | dry-contract#Г1 |
| 246 | test_skill_grilling.py::test_skill_is_a_discoverable_directory_bundle | workflow-skills#готово | workflow-skills#Г1 |
| 247 | test_skill_grilling.py::test_skill_carries_the_interview_mechanism | workflow-skills#готово | workflow-skills#Г1 |
| 248 | test_skill_grilling.py::test_autonomous_flag_is_out_of_scope_for_v1 | workflow-skills#решения | workflow-skills#Г1 |
| 249 | test_skill_grilling.py::test_frontier_asks_the_price_of_evidence | evidence-verification#готово | evidence-verification#Г5 |
| 250 | test_skill_grilling.py::test_spec_gets_a_control_read_before_the_plan_gate | evidence-verification#готово | evidence-verification#Г7 |
| 251 | test_skill_grilling.py::test_plan_gate_carries_the_ask_form | plan-gate-ask#готово | plan-gate-ask#Г1 |
| 252 | test_skill_grilling.py::test_autonomy_fence_follows_the_silence_rule | plan-gate-ask#готово | plan-gate-ask#Г2 |
| 253 | test_skill_grilling.py::test_exit_names_projections_as_the_next_step | standards-autoship#готово | standards-autoship#Г5 |
| 254 | test_skill_grilling.py::test_spec_genre_contract_and_records_zones | dry-contract#готово | dry-contract#Г1 |
| 255 | test_skill_grilling.py::test_spec_items_carry_gotovo_ids | formal-convergence#готово | formal-convergence#Г2 |
| 256 | test_skill_init.py::модуль | harness-agnostic#готово | harness-agnostic#Г5 |
| 257 | test_skill_init.py::модуль | continue-removal#готово | continue-removal#Г5 |
| 258 | test_skill_init.py::модуль | continue-removal#готово | continue-removal#Г7 |
| 259 | test_skill_init.py::модуль | review-config#готово | review-config#Г3 |
| 260 | test_skill_init.py::модуль | dsh-adaptation#готово | dsh-adaptation#Г2 |
| 261 | test_skill_init.py::модуль | standards-autoship#готово | standards-autoship#Г9 |
| 262 | test_skill_init.py::модуль | core-team-boundaries#готово | core-team-boundaries#Г3 |
| 263 | test_skill_init.py::модуль | deliver#готово | deliver#Г2 |
| 264 | test_skill_init.py::test_skill_is_a_discoverable_directory_bundle | core-kb#рамки | core-kb#Г5 |
| 265 | test_skill_init.py::test_block_is_verbatim_and_has_one_marker_pair | harness-agnostic#готово, | harness-agnostic#Г5 |
| 266 | test_skill_init.py::test_entry_section_rules_are_pinned_and_mutation_reddens | entry-and-continuity#готово | entry-and-continuity#Г1 |
| 267 | test_skill_init.py::test_block_carries_no_chain_vocabulary | core-team-boundaries#готово | core-team-boundaries#Г3 |
| 268 | test_skill_init.py::test_gitignore_set_is_five_lines | harness-agnostic#готово | harness-agnostic#Г5 |
| 269 | test_skill_init.py::test_harness_is_dsh_only | dsh-adaptation#решения | dsh-adaptation#Г2 |
| 270 | test_skill_init.py::test_bootstrap_carries_the_standard_layout | dsh-adaptation#решения | dsh-adaptation#Г2 |
| 271 | test_skill_init.py::test_bootstrap_writes_the_validation_pool | registry-source#готово | registry-source#Г4 |
| 272 | test_skill_init.py::test_init_owns_exactly_three_files | continue-removal#готово | continue-removal#Г5 |
| 273 | test_skill_init.py::test_init_has_no_skeleton | continue-removal#готово | continue-removal#Г5 |
| 274 | test_skill_init.py::test_insertion_separator_is_named_not_contradicted | entry-and-continuity#готово | entry-and-continuity#Г1 |
| 275 | test_skill_init.py::test_bootstrap_names_core_roles_and_their_routes | review-config#готово | review-config#Г3 |
| 276 | test_skill_init.py::test_model_distinctness_is_not_required | review-config#готово | review-config#Г3 |
| 277 | test_skill_init.py::test_existing_config_is_untouched_and_a_new_role_is_a_named_gap | review-config#ограничения | review-config#Г3 |
| 278 | test_skill_init.py::test_no_model_source_stops_with_a_named_gap | review-config#готово | review-config#Г3 |
| 279 | test_skill_init.py::test_bootstrap_discovers_and_registers_packs | standards-autoship#готово | standards-autoship#Г3 |
| 280 | test_skill_init.py::test_pack_discovery_contract_can_fail | standards-autoship#готово | standards-autoship#Г3 |
| 281 | test_skill_init.py::test_team_bundle_is_named_by_reference | core-team-boundaries#готово | core-team-boundaries#Г3 |
| 282 | test_skill_init.py::test_team_reference_contract_can_fail | core-team-boundaries#готово | core-team-boundaries#Г3 |
| 283 | test_skill_init.py::test_new_file_newline_rule_is_pinned_and_mutation_reddens | entry-and-continuity#готово | entry-and-continuity#Г2 |
| 284 | test_skill_kb_curate.py::модуль | core-kb#рамки | `invariant: I2` (решение оператора) |
| 285 | test_skill_kb_curate.py::модуль | dry-contract#готово | dry-contract#Г1 |
| 286 | test_skill_kb_curate.py::test_skill_is_a_discoverable_directory_bundle | core-kb#рамки | core-kb#Г5 |
| 287 | test_skill_kb_curate.py::test_kb_curate_links_the_scope_rule_without_retelling_it | kb-scope#готово-8 | kb-scope#Г8 |
| 288 | test_skill_kb_curate.py::test_plan_genre_ontology_parity | dry-contract#готово | dry-contract#Г1 |
| 289 | test_skill_kb_curate.py::test_invariant_table_is_exactly_the_core_set | core-kb#рамки | core-kb#Г4 |
| 290 | test_skill_kb_curate.py::test_ontology_resolves_overlapping_types_and_named_sources | core-kb#рамки | `invariant: I2` (решение оператора) |
| 291 | test_skill_kb_curate.py::test_repository_kb_passes_lint_without_errors | core-kb#готово-6 | core-kb#Г6 |
| 292 | test_skill_kb_curate.py::test_demo_doc_passes_then_i1_and_i4_fail_strict | core-kb#готово-3 | core-kb#Г3 |
| 293 | test_skill_kb_search.py::модуль | core-kb#рамки | core-kb#Г5 |
| 294 | test_skill_kb_search.py::модуль | core-kb#ограничения | core-kb#Г4 |
| 295 | test_skill_kb_search.py::test_skill_is_a_discoverable_directory_bundle | core-kb#рамки | core-kb#Г5 |
| 296 | test_skill_kb_search.py::test_skill_names_the_kb_search_commands_and_json_contract | core-kb#цель | core-kb#Г2 |
| 297 | test_skill_kb_search.py::test_skill_names_no_harness_root | harness-agnostic#готово | harness-agnostic#Г3 |
| 298 | test_skill_kb_search.py::test_skill_omits_a_forbidden_entity | core-kb#ограничения | core-kb#Г4 |
| 299 | test_skill_kb_search.py::test_skill_carries_the_full_scope_rule | kb-scope#готово-8 | kb-scope#Г8 |
| 300 | test_skill_kb_search.py::test_reindex_after_scope_edit_is_obliged_by_both_carriers | kb-scope#готово-8 | kb-scope#Г8 |
| 301 | test_skill_kb_search.py::test_stat_json_is_honest_about_the_scope_refusal | core-kb#рамки | core-kb#Г2 |
| 302 | test_skill_onto_doc.py::модуль | onto-doc#готово | onto-doc#Г2 |
| 303 | test_skill_onto_doc.py::модуль | onto-doc#готово | onto-doc#Г3 |
| 304 | test_skill_onto_doc.py::модуль | onto-doc#ограничения | onto-doc#Г2 |
| 305 | test_skill_onto_doc.py::модуль | dsh-adaptation#готово | dsh-adaptation#Г5 |
| 306 | test_skill_onto_doc.py::модуль | dsh-adaptation#готово | dsh-adaptation#Г5 |
| 307 | test_skill_onto_doc.py::test_dsh_run_procedure_is_named | dsh-adaptation#готово | dsh-adaptation#Г5 |
| 308 | test_skill_onto_doc.py::test_dsh_skill_branch_is_named | dsh-adaptation#готово | dsh-adaptation#Г5 |
| 309 | test_skill_onto_doc.py::test_skill_is_a_discoverable_directory_bundle | onto-doc#готово | onto-doc#Г2 |
| 310 | test_skill_onto_doc.py::test_description_carries_triggers_and_the_kb_curate_boundary | onto-doc#готово | onto-doc#Г2 |
| 311 | test_skill_onto_doc.py::test_six_steps_of_the_original_in_the_original_order | onto-doc#ограничения | onto-doc#Г2 |
| 312 | test_skill_onto_doc.py::test_adaptations_are_limited_to_decision_two | onto-doc#решения-план-гейта | onto-doc#Г2 |
| 313 | test_skill_onto_doc.py::test_launch_procedure_verifies_model_and_level | onto-doc#готово | onto-doc#Г3 |
| 314 | test_skill_onto_doc.py::test_derived_commands_run_in_the_kb_curate_order | core-kb#готово-3 | core-kb#Г3 |
| 315 | test_skill_onto_doc.py::test_principle_is_word_for_word | onto-doc#ограничения | onto-doc#Г2 |
| 316 | test_skill_pack.py::модуль | standards-autoship#готово | standards-autoship#Г1 |
| 317 | test_skill_pack.py::test_skill_is_a_model_invoked_pack_contract | standards-autoship#готово | standards-autoship#Г1 |
| 318 | test_skill_pack.py::test_contract_reference_is_portable | standards-autoship#готово | standards-autoship#Г1 |
| 319 | test_skill_pack.py::test_contract_carriers_keep_one_definition | standards-autoship#готово | standards-autoship#Г1 |
| 320 | test_skill_pack.py::test_reference_pack_passes_the_validator | standards-autoship#готово | standards-autoship#Г1 |
| 321 | test_skill_pack.py::test_gate_execution_contract_is_named | standards-autoship#готово | standards-autoship#Г8 |
| 322 | test_skill_pack.py::test_channel_gap_wording_is_gone | standards-autoship#готово | standards-autoship#Г2 |
| 323 | test_skill_pack.py::test_skill_contract_can_fail | standards-autoship#готово | standards-autoship#Г1 |
| 324 | test_skill_ship.py::модуль | workflow-skills#готово | workflow-skills#Г3 |
| 325 | test_skill_ship.py::модуль | standards-autoship#готово | standards-autoship#Г3 |
| 326 | test_skill_ship.py::модуль | standards-autoship#решения | standards-autoship#Г8 |
| 327 | test_skill_ship.py::модуль | core-team-boundaries#готово | core-team-boundaries#Г3 |
| 328 | test_skill_ship.py::модуль | review-config#готово | review-config#Г4 |
| 329 | test_skill_ship.py::модуль | review-config#ограничения | review-config#Г4 |
| 330 | test_skill_ship.py::модуль | ship-isolation#готово | ship-isolation#Г1 |
| 331 | test_skill_ship.py::модуль | canon-section-in-bundles#готово | canon-section-in-bundles#Г2 |
| 332 | test_skill_ship.py::test_skill_is_a_discoverable_directory_bundle | workflow-skills#готово | workflow-skills#Г3 |
| 333 | test_skill_ship.py::test_manual_ship_is_the_core_channel | core-team-boundaries#готово | core-team-boundaries#Г3 |
| 334 | test_skill_ship.py::test_skill_carries_the_single_pass | standards-autoship#готово | standards-autoship#Г8 |
| 335 | test_skill_ship.py::test_step_one_demands_an_isolated_worktree | ship-isolation#готово | ship-isolation#Г1 |
| 336 | test_skill_ship.py::test_stop_points_come_from_the_spec | workflow-skills#готово | workflow-skills#Г3 |
| 337 | test_skill_ship.py::test_stop_points_come_from_the_spec | standards-autoship#готово | standards-autoship#Г8 |
| 338 | test_skill_ship.py::test_sync_without_remote_is_honest | workflow-skills#ревизия-2026-11-23 | workflow-skills#Г3 |
| 339 | test_skill_ship.py::test_remote_appearing_later_is_caught_up | workflow-skills#ревизия-2026-11-23 | workflow-skills#Г3 |
| 340 | test_skill_ship.py::test_ticket_status_line_written | continue-removal#готово | continue-removal#Г4 |
| 341 | test_skill_ship.py::test_sync_gap_goes_to_ticket | continue-removal#готово | continue-removal#Г4 |
| 342 | test_skill_ship.py::test_continuation_norms_have_homes | continue-removal#готово | continue-removal#Г11 |
| 343 | test_skill_ship.py::test_auto_acceptance_on_the_green_contour | standards-autoship#решения | standards-autoship#Г8 |
| 344 | test_skill_ship.py::test_question_form_survives_for_the_operator | standards-autoship#решения | standards-autoship#Г8 |
| 345 | test_skill_ship.py::test_pass_carries_the_pack_gate_step | standards-autoship#готово | standards-autoship#Г8 |
| 346 | test_skill_ship.py::test_panel_assembles_core_and_pack_roles | standards-autoship#готово | standards-autoship#Г3 |
| 347 | test_skill_ship.py::test_reviewer_code_gets_standards_in_priority_order | standards-autoship#решения | standards-autoship#Г3 |
| 348 | test_skill_ship.py::test_unavailable_route_stops_the_pass | standards-autoship#решения | standards-autoship#Г8 |
| 349 | test_skill_ship.py::test_projection_gate_holds_before_the_units_first_ship | standards-autoship#решения | standards-autoship#Г8 |
| 350 | test_skill_ship.py::test_skill_anchors_to_the_bundle_section | canon-section-in-bundles#готово | canon-section-in-bundles#Г2 |
| 351 | test_skill_ship.py::test_panel_runs_roles_from_config_in_one_pass | review-config#готово | review-config#Г4 |
| 352 | test_skill_ship.py::test_panel_role_input_output_and_independence | review-output#готово | review-output#Г2 |
| 353 | test_skill_ship.py::test_panel_capacity_refusal_waits_for_a_slot | review-output#ограничения | review-output#Г4 |
| 354 | test_skill_ship.py::test_panel_aggregate_is_dry_and_verdict_stays_with_role | review-output#решения | review-output#Г2 |
| 355 | test_skill_ship.py::test_panel_aggregate_is_dry_and_verdict_stays_with_role | review-output#готово | review-output#Г2 |
| 356 | test_skill_ship.py::test_panel_checks_routes_and_levels_before_launch | review-config#готово | review-config#Г4 |
| 357 | test_skill_ship.py::test_panel_checks_routes_and_levels_before_launch | onto-doc#готово | onto-doc#Г3 |
| 358 | test_skill_ship.py::test_panel_names_missing_roles | review-config#ограничения | review-config#Г4 |
| 359 | test_skill_ship.py::test_panel_names_missing_roles | standards-autoship#готово | standards-autoship#Г3 |
| 360 | test_skill_ship.py::test_panel_references_come_from_the_bundle | bundle-references#готово | bundle-references#Г1 |
| 361 | test_skill_ship.py::test_reference_guard_can_fail | dsh-adaptation#готово | dsh-adaptation#Г3 |
| 362 | test_skill_ship.py::test_dsh_panel_procedure_is_named | dsh-adaptation#готово | dsh-adaptation#Г3 |
| 363 | test_skill_ship.py::test_dsh_ship_branch_is_named | dsh-adaptation#готово | dsh-adaptation#Г3 |
| 364 | test_skill_ship.py::test_gate_records_before_worktree | formal-convergence#готово | formal-convergence#Г3 |
| 365 | test_skill_testing.py::модуль | workflow-skills#готово | workflow-skills#Г4 |
| 366 | test_skill_testing.py::модуль | canon-section-in-bundles#готово | canon-section-in-bundles#Г2 |
| 367 | test_skill_testing.py::test_skill_is_a_discoverable_directory_bundle | workflow-skills#готово | workflow-skills#Г4 |
| 368 | test_skill_testing.py::test_skill_carries_the_three_classes | workflow-skills#готово | workflow-skills#Г4 |
| 369 | test_skill_testing.py::test_target_bar_is_complete | workflow-skills#готово | workflow-skills#Г4 |
| 370 | test_skill_testing.py::test_agent_cycle_has_seven_steps_in_order | workflow-skills#готово | workflow-skills#Г4 |
| 371 | test_skill_testing.py::test_metrics_count_spec_items_invariants_and_defects | workflow-skills#готово | workflow-skills#Г4 |
| 372 | test_skill_testing.py::test_skill_anchors_to_the_bundle_section | canon-section-in-bundles#готово | canon-section-in-bundles#Г2 |
| 373 | test_skill_testing.py::test_skill_anchors_to_the_bundle_section | bundle-references#готово | bundle-references#Г1 |
| 374 | test_skill_to_tickets.py::модуль | workflow-skills#готово | workflow-skills#Г2 |
| 375 | test_skill_to_tickets.py::модуль | to-tickets-agent#готово | to-tickets-agent#Г3 |
| 376 | test_skill_to_tickets.py::модуль | evidence-verification#готово | evidence-verification#Г1 |
| 377 | test_skill_to_tickets.py::модуль | critic-consilium#готово | critic-consilium#Г6 |
| 378 | test_skill_to_tickets.py::модуль | standards-autoship#готово | standards-autoship#Г6 |
| 379 | test_skill_to_tickets.py::модуль | understanding-check#готово | understanding-check#Г1 |
| 380 | test_skill_to_tickets.py::модуль | core-team-boundaries#готово | core-team-boundaries#Г3 |
| 381 | test_skill_to_tickets.py::модуль | critic-canon#готово | critic-canon#Г3 |
| 382 | test_skill_to_tickets.py::test_skill_is_a_discoverable_directory_bundle | workflow-skills#готово | workflow-skills#Г2 |
| 383 | test_skill_to_tickets.py::test_skill_is_agent_invoked | to-tickets-agent#готово | to-tickets-agent#Г3 |
| 384 | test_skill_to_tickets.py::test_skill_carries_the_slicing_mechanism | workflow-skills#готово | workflow-skills#Г2 |
| 385 | test_skill_to_tickets.py::test_skill_carries_the_slicing_mechanism | understanding-check#готово | understanding-check#Г1 |
| 386 | test_skill_to_tickets.py::test_tickets_publish_location | workflow-skills#готово | workflow-skills#Г2 |
| 387 | test_skill_to_tickets.py::test_criteria_carry_artifact_and_expectation | evidence-verification#готово | evidence-verification#Г1 |
| 388 | test_skill_to_tickets.py::test_step_three_is_a_comprehension_check | understanding-check#готово | understanding-check#Г1 |
| 389 | test_skill_to_tickets.py::test_projection_gate_is_checked_before_slicing | standards-autoship#готово | standards-autoship#Г6 |
| 390 | test_skill_to_tickets.py::test_slicing_carries_the_self_check | standards-autoship#готово | standards-autoship#Г6 |
| 391 | test_skill_to_tickets.py::test_slicing_ends_with_the_self_check | core-team-boundaries#готово | core-team-boundaries#Г3 |
| 392 | test_skill_to_tickets.py::test_artifact_rule_comes_from_the_testing_bundle | bundle-references#готово | bundle-references#Г1 |
| 393 | test_skill_to_tickets.py::test_criteria_table_shape | formal-convergence#готово | formal-convergence#Г3 |
| 394 | test_skill_to_tickets.py::test_runbook_checklist_lines | continue-removal#готово | continue-removal#Г9 |
| 395 | test_skill_to_tickets.py::test_verdict_gate_branches | critic-canon#готово | critic-canon#Г3 |
| 396 | test_skill_to_tickets.py::test_verdict_literal_parity | critic-canon#готово | critic-canon#Г3 |
| 397 | test_team_literals.py::модуль | core-team-boundaries#готово | core-team-boundaries#Г3 |
| 398 | test_team_literals.py::test_core_skills_carry_no_team_literals | core-team-boundaries#готово | core-team-boundaries#Г3 |
| 399 | test_ticket_criteria.py::модуль | formal-convergence#готово | formal-convergence#Г4 |
| 400 | test_ticket_criteria.py::модуль | formal-convergence#ограничения | formal-convergence#Г4 |
| 401 | test_ticket_criteria.py::модуль | dry-contract#готово | dry-contract#Г5 |
| 402 | test_ticket_criteria.py::test_validator_is_a_stdlib_bundle_file | formal-convergence#готово | formal-convergence#Г4 |
| 403 | test_ticket_criteria.py::test_violation_categories | formal-convergence#готово | formal-convergence#Г5 |
| 404 | test_ticket_criteria.py::test_check_clean_writes_obligations | formal-convergence#готово | formal-convergence#Г4 |
| 405 | test_ticket_criteria.py::test_deferred_test_node_does_not_redden_check | formal-convergence#готово | formal-convergence#Г4 |
| 406 | test_ticket_criteria.py::test_closure_without_artifact_names_zakrytie | formal-convergence#определения | formal-convergence#Г9 |
| 407 | test_ticket_criteria.py::test_closure_without_test_node_names_test_id | formal-convergence#определения | formal-convergence#Г4 |
| 408 | test_ticket_criteria.py::test_closure_full_fixture_writes_closure_table | formal-convergence#готово | formal-convergence#Г9 |
| 409 | test_ticket_criteria.py::test_contract_refusals_exit_2 | formal-convergence#готово | formal-convergence#Г4 |
| 410 | test_ticket_criteria.py::test_process_state_in_gotovo_reds | dry-contract#готово | dry-contract#Г5 |
| 411 | test_ticket_criteria.py::test_blockers_word_with_comment_is_no_edge | formal-convergence#определения | formal-convergence#Г4 |
| 412 | test_ticket_criteria.py::test_spec_item_without_id_reddens_form | formal-convergence#готово | formal-convergence#Г4 |
| 413 | test_ticket_criteria.py::test_foreign_slug_artifact_reddens_artifact | formal-convergence#готово | formal-convergence#Г4 |
| 414 | test_ticket_criteria.py::test_named_output_fails_closure_evidence | formal-convergence#готово | formal-convergence#Г9 |
| 415 | test_ticket_criteria.py::test_malformed_criterion_id_reddens_form | formal-convergence#готово | formal-convergence#Г4 |
| 416 | test_traceability.py::модуль | dry-contract#готово | dry-contract#Г6 |
| 417 | test_traceability.py::test_single_source_rule_and_gate_link | dry-contract#готово | dry-contract#Г6 |

Итого: 417 маркеров базы (407 замера + 10 тикетов 01/02) закрыты —
415 plan-адресов и 2 маркера, переклассифицированных в `invariant: I2`
решением оператора 2026-12-08 (строки 284 и 290); несогласованных (не-Г)
среди plan-адресов — ноль. Живой счёт после тикета: 418 plan-маркеров
(417 базы + 1 от раздвоения + 2 у новых гейтов − 2 переклассифицированных)
и 225 `invariant:`.

## Вне `tests/`: поставляемые валидаторы

Те же адреса приведены в docstring'ах поставляемых валидаторов (вне
корпуса гейта — он читает `tests/`; в замер спеки не входили):

| файл | было | стало | основание |
|---|---|---|---|
| skills/pack/validate_pack.py | standards-autoship#готово | standards-autoship#Г1 | бандл pack: валидатор — Г1 |
| skills/pack/run_gates.py | standards-autoship#готово | standards-autoship#Г8 | шаг механических гейтов — Г8 |
| skills/pack/run_gates.py | standards-autoship#ограничения | standards-autoship#Г8 | контур отказа исполнителя гейтов — Г8 (та же база, что строка 4 таблицы `reattribution.md`) |
| skills/to-tickets/validate_criteria.py | formal-convergence#готово | formal-convergence#Г4 | валидатор формы — Г4 |
| skills/to-tickets/validate_criteria.py | formal-convergence#определения | formal-convergence#Г4 | разрешимость тест-ида — Г4 (та же база, что строка 51 таблицы `reattribution.md`) |
| skills/to-tickets/validate_criteria.py | dry-contract#готово | dry-contract#Г5 | гигиена «Готово» — Г5 |

`invariant:`-маркеры в этих файлах (3, на `core-kb.md#готово`) не
трогались: форма `invariant:` по Г3 неприкосновенна.
