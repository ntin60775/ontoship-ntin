# 00-obligations — валидатор критериев (--check)

спека: docs/plans/orchestrator-supervision.md
тикеты: tickets/orchestrator-supervision

## Нарушения

нарушений нет

## Отложенные тест-иды

отложено: К1.1 → pytest tests/test_skill_orchestrator.py::test_worker_watch_contract
отложено: К1.2 → pytest tests/test_skill_orchestrator.py::test_deviation_and_correction_contract
отложено: К1.3 → pytest tests/test_skill_orchestrator.py::test_worker_restart_contract
отложено: К1.4 → pytest tests/test_skill_orchestrator.py::test_supervision_stops_and_tools_contract
отложено: К1.5 → pytest tests/test_skill_orchestrator.py::test_supervision_revises_old_contract
отложено: К1.7 → pytest tests/test_skill_orchestrator.py::test_supervision_evals_fields_contract

## Покрытие

| пункт | критерии |
|---|---|
| Г1 | К1.1 |
| Г2 | К1.2 |
| Г3 | К1.3 |
| Г4 | К1.4 |
| Г5 | К1.5, К1.6 |
| Г6 | К1.7 |
| Г7 | К2.1, К2.2, К2.3 |
