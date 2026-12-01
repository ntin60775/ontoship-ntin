# Тикет 02 — механическая проверка вердикта в to-tickets

Юнит: critic-canon. Спека: [docs/plans/critic-canon.md](../../docs/plans/critic-canon.md).
Блокеры: 01 (литерал вердикта определён в critic/SKILL.md).
Статус: влит 2026-12-01

## Демо-путь

`pytest tests/test_skill_to_tickets.py -q` зелёный на новом дереве; пины
вердикта красны на базовом коммите; мутации «задеты без решения»,
«принят риск при задеты», «вердикт отсутствует» краснят; кросс-паритет
литерала с critic/SKILL.md зелёный. Показываю вывод набора, красную базу,
логи мутаций и дифф to-tickets/SKILL.md.

## Что делает

- `skills/to-tickets/SKILL.md` шаг 1: проверяет не только наличие
  `00-projection-report.md`, но строку вердикта — «инварианты сохранены»
  → нарезка идёт; «инварианты задеты» без записанного решения оператора
  названной формы → стоп вопросом; строки вердикта нет → стоп вопросом.
- Вид решения различается: «принять риск» при «задеты» не является
  снятием; снятие — «изменение инварианта» / «правка спеки».
- Литерал вердикта — в кросс-паритете с `critic/SKILL.md` (тест читает
  оба носителя).
- Тесты: `tests/test_skill_to_tickets.py` — пины веток, мутации
  (задеты без решения, принят риск при задеты, отсутствие вердикта,
  потеря ветки «сохранены»), кросс-паритет литерала.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К2.1 | Г3 | `tickets/critic-canon/02-evidence/pytest-tt.txt` | `pytest tests/test_skill_to_tickets.py::test_verdict_gate_branches` | шаг 1 проверяет строку вердикта: сохранены → идёт, задеты без решения → стоп, вердикта нет → стоп; пины красны на базе |
| К2.2 | Г3 | `tickets/critic-canon/02-evidence/mutation-resolution.log` | `probe tickets/critic-canon/02-evidence/mutation-resolution.log` | мутация «принят риск при задеты» краснит — вид решения различается |
| К2.3 | Г3 | `tickets/critic-canon/02-evidence/mutation-absent.log` | `probe tickets/critic-canon/02-evidence/mutation-absent.log` | мутация удаления ветки «вердикт отсутствует» краснит |
| К2.4 | Г3 | `tickets/critic-canon/02-evidence/parity.txt` | `pytest tests/test_skill_to_tickets.py::test_verdict_literal_parity` | литерал вердикта совпадает с critic/SKILL.md (кросс-паритет) |
| К2.5 | Г3 | `tickets/critic-canon/02-evidence/red-base.txt` | `probe tickets/critic-canon/02-evidence/red-base.txt` | на базовом коммите пины вердикта красны |
| К2.6 | Г3 | `tickets/critic-canon/02-evidence/mutation-no-resolution.log` | `probe tickets/critic-canon/02-evidence/mutation-no-resolution.log` | мутация «задеты без решения» (снято требование записи решения оператора) краснит |
| К2.7 | Г3 | `tickets/critic-canon/02-evidence/mutation-saved.log` | `probe tickets/critic-canon/02-evidence/mutation-saved.log` | мутация потери ветки «сохранены» краснит |