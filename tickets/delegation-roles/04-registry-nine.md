# Т4 — реестр из девяти и ревизия закрытой спеки

Блокеры: 01.
Статус: open.

Зачем: `init` сверяет роли ядра с отчётом раскладки; пока реестр
шестирольный, три рабочие роли не обязательны ни в одном проекте. И
закрытая спека `role-registry` продолжает утверждать «ядро — шесть»,
то есть действующая правда противоречит поставке.

## Демо-путь

`skills/init/SKILL.md` в шаге 4 перечисляет девять имён без
числительного, таблица поставки несёт девять строк с моделями и
уровнями; `role-registry.md` читается как «ядро — девять».

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К4.1 | Г1 | `tickets/delegation-roles/04-evidence/registry.log` | `pytest tests/test_role_registry.py::test_registry_holds_two_way_parity_now` | зелёный; мутация пропавшей роли краснит паритет (штатный мутационный прогон набора) |
| К4.2 | Г1 | `tickets/delegation-roles/04-evidence/table.log` | `probe tickets/delegation-roles/04-evidence/table.log` | таблица поставки — девять строк: `deepseek-account/deepseek-flash` с `max` у `worker` и `mechanic`, `qwen-token-plan/qwen3.8-flash` с `xhigh` у `scout`; строка сверки перечисляет имена без числительного |
| К4.3 | Г9 | `tickets/delegation-roles/04-evidence/role-registry.diff` | `probe tickets/delegation-roles/04-evidence/role-registry.diff` | `git diff docs/plans/role-registry.md`: «ядро — девять», новые имена названы, «шесть» в Цели, Г1 и Рамках нет |
| К4.4 | Г9 | `tickets/delegation-roles/04-evidence/pins.log` | `probe tickets/delegation-roles/04-evidence/pins.log` | `grep` по `docs/plans` находит вторичные пины «шесть» только в названном списке отчёта гейта; их правка — отдельным решением оператора |

## Что не входит

Правка вторичных пинов (`review-config`, `dsh-adaptation`,
`registry-source`) — объём называет оператор; правило делегирования
(Т5).