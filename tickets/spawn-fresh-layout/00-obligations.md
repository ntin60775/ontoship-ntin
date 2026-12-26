# 00-obligations — валидатор критериев (--check)

спека: docs/plans/spawn-fresh-layout.md
тикеты: tickets/spawn-fresh-layout

## Нарушения

нарушений нет

## Отложенные тест-иды

отложено: К2.1 → pytest tests/test_skill_init.py::test_init_requires_exact_plugin_tools_and_reload
отложено: К2.2 → pytest tests/test_skill_deliver.py::test_deliver_requires_two_tools_and_plugin_reload
отложено: К3.1 → pytest tests/test_canon_sync.py::test_spawn_batch_revision_in_closed_specs
отложено: К3.2 → pytest tests/test_skill_orchestrator.py::test_orchestrator_spawns_roles_without_batches
отложено: К4.1 → pytest tests/test_upgrade_spawn_fresh_layout.py::test_spawn_fresh_package_check

## Покрытие

| пункт | критерии |
|---|---|
| Г1 | К1.1 |
| Г2 | К1.2 |
| Г3 | К1.3 |
| Г4 | К1.4 |
| Г5 | К2.1, К2.2, К2.3, К2.4, К3.1, К3.2, К3.3, К3.4 |
| Г6 | К4.1, К4.2, К4.3, К4.4 |
