# Ишью 40 — invariant-маркеры тестов ведут на вытесненные спеки

Статус: open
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

Решить и выполнить одно из двух:

1. Перевести маркеры на живые носители нормы: канон, справочник или скилл.
2. Оставить исторический адрес и назвать причину в тесте.

После решения синхронизировать поиск `invariant:` по тестам и проверку
корпуса критика. Юнит post-merge-review это расхождение не правит.
