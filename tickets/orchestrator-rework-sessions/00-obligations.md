# 00-obligations — валидатор критериев (--check)

спека: docs/plans/orchestrator-rework-sessions.md
тикеты: tickets/orchestrator-rework-sessions

## Нарушения

нарушений нет

## Отложенные тест-иды

отложено: К1.2 → pytest tests/test_skill_orchestrator.py::test_session_per_round_contract
отложено: К1.3 → pytest tests/test_skill_orchestrator.py::test_starter_packet_contract
отложено: К1.4 → pytest tests/test_skill_orchestrator.py::test_restart_and_retry_common_packet
отложено: К2.2 → pytest tests/test_skill_orchestrator.py::test_panel_full_batch_and_sources
отложено: К2.3 → pytest tests/test_skill_orchestrator.py::test_p3_outcomes_and_orchestrator_verification
отложено: К2.4 → pytest tests/test_skill_orchestrator.py::test_p3_only_round_once_outside_counter
отложено: К2.5 → pytest tests/test_skill_orchestrator.py::test_p3_and_panel_mutations_redden
отложено: К3.2 → pytest tests/test_skill_orchestrator.py::test_review_refusal_new_session_loop
отложено: К3.3 → pytest tests/test_skill_orchestrator.py::test_separate_limits_scopes_and_sum

## Покрытие

| пункт | критерии |
|---|---|
| Г1 | К1.1, К1.2, К1.4, К1.5, К4.2, К4.4 |
| Г2 | К1.3, К1.4, К4.3, К4.4 |
| Г3 | К2.1, К2.2, К2.3, К2.4, К2.5, К2.6 |
| Г4 | К2.4, К3.1, К3.2, К3.3 |
| Г5 | К1.5, К1.6, К2.6, К3.4, К3.5 |
| Г6 | К4.1, К4.2, К4.3, К4.4, К4.5 |
| Г7 | К4.6 |
