# 00-obligations — валидатор критериев (--check)

спека: docs/plans/ask-question-readability.md
тикеты: tickets/ask-question-readability

## Нарушения

нарушений нет

## Отложенные тест-иды

отложено: К1.1 → pytest tests/test_ask_form_sync.py::test_genre_section_and_old_limits
отложено: К1.3 → pytest tests/test_ask_form_sync.py::test_six_skill_blocks_and_pointers
отложено: К1.4 → pytest tests/test_ask_form_sync.py::test_blocks_have_no_docs_paths
отложено: К1.5 → pytest tests/test_ask_form_sync.py::test_agents_digest_line
отложено: К1.6 → pytest tests/test_ask_form_sync.py::test_old_limits_gone_and_core_anchors_kept

## Покрытие

| пункт | критерии |
|---|---|
| Г1 | К1.1, К1.2 |
| Г2 | К1.3, К1.4 |
| Г3 | К1.5 |
| Г4 | К1.6, К1.7, К1.8 |
| Г5 | К1.9 |
| Г6 | К1.10 |
