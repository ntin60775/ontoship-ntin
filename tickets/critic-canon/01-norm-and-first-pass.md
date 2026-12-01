# Тикет 01 — норма приоритета и первый проход в скилле critic

Юнит: critic-canon. Спека: [docs/plans/critic-canon.md](../../docs/plans/critic-canon.md).
Блокеры: нет (базовый коммит `14fd5b0`).
Статус: влит 2026-12-01

## Демо-путь

`pytest tests/test_canon_sync.py tests/test_skill_critic.py tests/test_kb_flow.py -q`
зелёный на новом дереве; якоря первого прохода красны на базовом коммите
(клаузы и фраз нет); мутация клаузы на новом дереве краснит. Показываю
вывод набора, красную пробу базы, лог мутации и диффы канона, зеркала,
critic/SKILL.md и harnesses.md.

## Что делает

- Канон `docs/decisions/ontoship-core.md` §«Три фазы»: клауза приоритета
  (первый проход защищает инварианты, нарушение — P1 по определению,
  снятие — решением оператора об изменении инварианта либо правкой спеки).
- Зеркало `skills/ship/references/method-phases.md` тем же изменением.
- `skills/critic/SKILL.md`: первый проход — корпус из четырёх источников
  с локатором через документ-переопределение, diff утверждений (единица —
  «Термины» спеки), правило расхождения корпуса, приоритет P1 и запрет
  «принять риск», форма решения снятия, единый литерал вердикта, секция
  первого прохода в отчёте гейта, правило отказа (одна проба → стоп),
  последовательный запуск до членов и предполётная сверка `[agents.critic]`,
  повторный проход по требованию оператора, запрет хардкод-списка
  содержимого корпуса, чтение закрытых спек с приписками, расширение
  §«Ручная проба».
- `docs/reference/harnesses.md`: DSH-блок — первый проход на
  `[agents.critic]` до членов.
- Тесты: `tests/test_canon_sync.py` (якорь + паритет),
  `tests/test_skill_critic.py` (якоря первого прохода, формата отчёта,
  отказа, запрета хардкода + мутации), `tests/test_kb_flow.py` (DSH-блок).

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г1 | `tickets/critic-canon/01-evidence/pytest-canon.txt` | `pytest tests/test_canon_sync.py::test_critic_invariant_priority_clause` | канон §«Три фазы» несёт клаузу приоритета, зеркало в паритете; якорь красный на базе по отсутствию |
| К1.2 | Г2 | `tickets/critic-canon/01-evidence/pytest-critic.txt` | `pytest tests/test_skill_critic.py::test_first_pass_norm` | critic/SKILL.md несёт первый проход (корпус, diff, P1, вердикт, отказ, секция отчёта, запрет хардкода); якоря красны на базе |
| К1.3 | Г1, Г2 | `tickets/critic-canon/01-evidence/mutation.log` | `probe tickets/critic-canon/01-evidence/mutation.log` | мутация клаузы/фразы на новом дереве краснит (чувствительность), исход — артефакт evidence |
| К1.4 | Г2 | `tickets/critic-canon/01-evidence/pytest-kbflow.txt` | `pytest tests/test_kb_flow.py::test_dsh_first_pass_block` | harnesses.md DSH-блок называет первый проход на `[agents.critic]` до членов |
| К1.5 | Г1, Г2 | `tickets/critic-canon/01-evidence/red-base.txt` | `probe tickets/critic-canon/01-evidence/red-base.txt` | на базовом коммите якоря первого прохода красны (клаузы и фраз нет) |