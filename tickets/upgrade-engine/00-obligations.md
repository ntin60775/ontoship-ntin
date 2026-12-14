# 00-obligations — валидатор критериев (--check)

спека: docs/plans/upgrade-engine.md
тикеты: tickets/upgrade-engine

## Нарушения

нарушений нет

## Отложенные тест-иды

отложено: К1.1 → pytest tests/test_versioning.py::test_versioning_names_semver_meaning_and_unit
отложено: К1.2 → pytest tests/test_versioning.py::test_upgrade_ops_skeleton_links_regulation
отложено: К1.3 → pytest tests/test_upgrade_ledger.py::test_ledger_shape_and_base
отложено: К1.4 → pytest tests/test_upgrade_ledger.py::test_ledger_red_fixtures
отложено: К3.5 → pytest tests/test_upgrade_cli.py::test_upgrade_cli_json_contract
отложено: К4.1 → pytest tests/test_install.py::test_install_writes_stamp_once
отложено: К8.4 → pytest tests/test_retired_skills.py::test_retired_migrate_bundle_is_gone
отложено: К9.2 → pytest tests/test_skill_deliver.py::test_deliver_update_calls_engine

## Покрытие

| пункт | критерии |
|---|---|
| Г1 | К1.1, К1.2 |
| Г2 | К1.3, К1.4 |
| Г3 | К2.1, К2.2, К2.3 |
| Г4 | К3.1, К3.2, К3.3, К3.4, К3.5, К3.6 |
| Г5 | К4.1, К4.2, К4.3, К4.4 |
| Г6 | К5.1, К5.2, К5.3, К5.4 |
| Г7 | К6.1, К6.2, К6.3, К7.1, К7.2, К7.3, К8.1, К8.2, К8.3, К8.4, К8.5 |
| Г8 | К9.1, К9.2, К9.3, К9.4, К9.5 |
| Г9 | К11.1, К11.2, К11.3 |
| Г10 | К10.1, К10.2 |
