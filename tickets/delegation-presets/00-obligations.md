# 00-obligations — валидатор критериев (--check)

спека: docs/plans/delegation-presets.md
тикеты: tickets/delegation-presets

## Нарушения

нарушений нет

## Отложенные тест-иды

отложено: К4.2 → pytest tests/test_skill_init.py::test_init_refuses_without_the_plugin
отложено: К4.3 → pytest tests/test_skill_deliver.py::test_deliver_checks_the_plugin_and_names_the_profile

## Покрытие

| пункт | критерии |
|---|---|
| Г1 | К1.1, К1.2, К1.5 |
| Г2 | К001.1, К001.2, К001.3, К001.4, К001.5, К1.5 |
| Г3 | К2.1, К2.10, К4.6 |
| Г4 | К2.2, К2.3, К2.11, К6.5 |
| Г5 | К2.4, К2.5, К2.6, К2.7, К2.8, К2.10 |
| Г6 | К3.1, К3.2, К3.3, К3.4, К6.1, К6.2, К6.3, К6.4 |
| Г7 | К4.1, К4.2, К4.3 |
| Г8 | К4.4 |
| Г9 | К1.4 |
| Г10 | К2.9, К3.5, К4.5, К5.5, К6.6 |
| Г11 | К5.1, К5.2, К5.3, К5.4 |
