# Ишью 40 — invariant-маркеры тестов ведут на вытесненные спеки

Статус: closed
Метки: documentation, tests
Источник: гейт проекций юнита post-merge-review
Проекция: —

## Контекст

Тесты ссылаются в `invariant:`-маркерах на спеки, которые выведены из
корпуса закрытых контрактов. Нормы при этом живут и охраняются тестами.
Расхождение касается адреса, а не самого правила.

Найдены места:

- `tests/test_install.py`, `tests/test_skill_critic.py`,
  `tests/test_skill_grilling.py`, `tests/test_skill_init.py`,
  `tests/test_skill_onto_doc.py`, `tests/test_skill_pack.py`,
  `tests/test_skill_ship.py`, `tests/test_skill_testing.py`,
  `tests/test_skill_to_tickets.py` —
  `docs/plans/harness-agnostic.md#критерии-готовности` (статус `archived`);
- `tests/test_install.py` — `docs/plans/core-team-boundaries.md#готово`
  (полный съём).

## Что сделать

Цель — перевод всех `invariant:`-маркеров на живые носители нормы: канон,
справочник, скилл или существующий тест. Исторический адрес не оставлять,
даже с пояснением причины.

1. Найти все маркеры, ведущие на вытесненные спеки.
2. Для каждого назвать живой носитель того же правила.
3. Заменить адрес и проверить, что поиск `invariant:` по тестам не находит
   вытесненных спек.
4. Синхронизировать проверку корпуса критика.

Юнит post-merge-review это расхождение не правит.
