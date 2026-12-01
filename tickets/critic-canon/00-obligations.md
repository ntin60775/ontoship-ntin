# 00-obligations — валидатор критериев (--check)

спека: docs/plans/critic-canon.md
тикеты: tickets/critic-canon

## Нарушения

нарушений нет

## Отложенные тест-иды

отложено: К1.1 → pytest tests/test_canon_sync.py::test_critic_invariant_priority_clause
отложено: К1.2 → pytest tests/test_skill_critic.py::test_first_pass_norm
отложено: К1.4 → pytest tests/test_kb_flow.py::test_dsh_first_pass_block
отложено: К2.1 → pytest tests/test_skill_to_tickets.py::test_verdict_gate_branches
отложено: К2.4 → pytest tests/test_skill_to_tickets.py::test_verdict_literal_parity

## Покрытие

| пункт | критерии |
|---|---|
| Г1 | К1.1, К1.3, К1.5 |
| Г2 | К1.2, К1.3, К1.4, К1.5 |
| Г3 | К2.1, К2.2, К2.3, К2.4, К2.5 |
| Г4 | К3.1, К3.2, К3.3, К3.5 |
| Г5 | К3.4, К3.5 |
