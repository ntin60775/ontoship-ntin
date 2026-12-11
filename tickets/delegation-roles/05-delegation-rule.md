# Т5 — правило делегирования в управляемом блоке и в ship

Блокеры: 04.
Статус: open.

Зачем: инцидент 8.12 случился в сессии, которая не читала скилл `ship`.
Норма «делегируешь только ролью; роли нет — стоп; маршрут выбирает
`spawn_role`» должна стоять там, где её видит каждая основная сессия, —
в управляемом блоке `AGENTS.md`, который пишет `init`.

## Демо-путь

Новая сессия в проекте с `init` видит правило в блоке «Вход в работу»;
`skills/ship` повторяет его для своих спавнов. Мутация «маршрут
выбираешь сам» краснит тесты.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К5.1 | Г5 | `tickets/delegation-roles/05-evidence/block.log` | `probe tickets/delegation-roles/05-evidence/block.log` | блок «Вход в работу» в `skills/init/SKILL.md` и в `AGENTS.md` проекта несёт правило дословно одинаково; `grep` находит норму в обоих файлах |
| К5.2 | Г5 | `tickets/delegation-roles/05-evidence/carriers.log` | `probe tickets/delegation-roles/05-evidence/carriers.log` | `skills/ship/SKILL.md` несёт правило; в `docs/reference/harnesses.md` и `skills/ship/references/review-panel.md` правила нет — носителей ровно два |
| К5.3 | Г5 | `tickets/delegation-roles/05-evidence/tests.log` | `pytest tests/test_skill_init.py::test_entry_section_rules_are_pinned_and_mutation_reddens` | зелёный; мутация «маршрут выбираешь сам» краснит названный тест |

## Что не входит

Доставка блока в проекты парка — при следующем `init`/`upgrade`;
глобальный `~/.agents/AGENTS.md`.