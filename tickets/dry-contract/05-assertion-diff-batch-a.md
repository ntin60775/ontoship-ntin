# Тикет 05 — инструмент сохранности контракта + вычистка партии A

Блокеры: 02, 03.
Спека: docs/plans/dry-contract.md, пункт «Готово» Г7 (партия A).

Обозначения: Г<n> — пункт «Готово» спеки; К<n>.<m> — критерий приёмки.

## Демо-путь

Инструмент assertion-diff доказывает сохранность контракта при вычистке;
первая партия закрытых спек (с приписками) вычищена: хроника ушла,
контракт цел. Показать: assertion-diff по партии A зелёный + сеяные пробы
(потеря краснеет, переформулировка без потери проходит) + pytest.

## Скоуп

- Инструмент assertion-diff (skills/to-tickets/assertion_diff.py +
  tests/test_assertion_diff.py): базис «до» = эффективный контракт
  (Готово+Решения+Рамки+Ограничения + применённые приписки, минус
  суперсесированные клаузы решения 8); «после» = действующий текст;
  единица — поведенческое утверждение (придатки «Носитель/Доказательство/
  даты» исключены); базис фиксируется коммитом; исполнитель — не делавший
  вычистку (иной маршрут); сеяная негативная проба (потеря краснеет) и
  позитивная (переформулировка без потери проходит); классификация
  удалённых пунктов — таблица с решением оператора.
- Вычистка партии A (спеки с приписками): review-output, deliver,
  harness-agnostic, review-config, standards-autoship, dsh-adaptation,
  formal-convergence, evidence-verification, critic-canon,
  continue-removal, review-loose-ends. Частичные ревизии слиты в текст;
  хроника → git/ишью/tickets/<slug>/<NN>-evidence/; процессные состояния
  убраны; пометки вытеснения сохранены; клаузы «не переписывать»
  суперсесированы (решение 8).
- Тесты формы приписки переписаны на слитый текст или сняты с названным
  пунктом: test_review_roles.py (test_fallback_cleanup_is_recorded_and_live_plans_are_clean),
  test_install.py (маркеры приписки legacy), test_skill_init.py
  (приписка 2026-11-02).
- Приписки, снятые позднейшими юнитами (harness-agnostic 2026-11-02) —
  решение оператора по каждой; не воскресить недействующий контракт.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К5.1 | Г7 | вывод pytest | pytest tests/test_assertion_diff.py::test_extract_and_compare_contract | инструмент извлекает утверждения и сравнивает базис до/после; на базе красный |
| К5.2 | Г7 | tickets/dry-contract/05-evidence/probes.md | probe tickets/dry-contract/05-evidence/probes.md | потеря утверждения краснеет; переформулировка без потери проходит |
| К5.3 | Г7 | tickets/dry-contract/05-evidence/batch-a-diff.md | probe tickets/dry-contract/05-evidence/batch-a-diff.md | контракт партии A сохранён, хроника удалена, клаузы решения 8 выведены из базиса |
| К5.4 | Г7 | вывод pytest | pytest tests/test_review_roles.py::test_fallback_cleanup_is_recorded_and_live_plans_are_clean | тест формы приписки переписан на слитый текст, зелёный |
| К5.5 | Г7 | tickets/dry-contract/05-evidence/batch-a-no-chronicle.md | probe tickets/dry-contract/05-evidence/batch-a-no-chronicle.md | нет датированных приписок/нарративов/процессных состояний |