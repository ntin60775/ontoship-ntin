# 04 — Скиллы и поставка: `spawn_role`, снятие реестра

Блокеры: тикет 02 (`spawn_role`, `roles_check`).

Зачем: маршрут роли больше не лежит в проекте. Скиллы зовут
`spawn_role`, `init` и `deliver` проверяют плагин и покрытие ролей
активной раскладкой, `.agents/config.toml` и его код уходят.

Демо-путь: `init` без плагина отказывает и называет причину; в скиллах
нет `config.toml` и `sync_config.py`; `grep -rn "config.toml" skills/`
пуст; pytest зелёный.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К4.1 | Г7 | `.agents/config.toml`, `skills/init/sync_config.py`, `skills/init/roles.py` | `test ! -e .agents/config.toml` и `grep -rn "sync_config\|ROLE_ROUTES\|POOL_ROUTES" skills/ tests/` | файла и кода нет; `test_role_registry` остаётся сторожем перечня ролей, матричные парити-тесты с invariant-маркерами сняты |
| К4.2 | Г7 | `tests/test_skill_init.py` | `pytest tests/test_skill_init.py` | `init` без установленного плагина отказывает; `init` не пишет реестр; непокрытая роль пака — отказ, не молчание |
| К4.3 | Г7 | `tests/test_skill_ship.py` | `pytest tests/test_skill_ship.py` | `deliver` проверяет плагин и покрытие ролей активной раскладкой и называет активный профиль в акте поставки |
| К4.4 | Г8 | `skills/ship/SKILL.md`, `skills/ship/references/review-panel.md`, `skills/critic/SKILL.md`, `skills/onto-doc/SKILL.md`, `skills/onto-doc/references/ontodoc-run.md`, `skills/init/SKILL.md`, `docs/reference/harnesses.md` | `tests/test_skill_*.py`, `tests/test_kb_flow.py` | говорят «маршрут отдаёт `spawn_role`» и «проекция»; нет `config.toml`, `sync_config.py` и «трёх членов»; таблица `init` — таблица поставки |
| К4.5 | Г10 | весь контур | `python3 -m pytest -q` и `python3 .agents/skills/kb-search/gitmark.py lint --strict` | зелёные |

## Что не входит

Панель (тикет 03), перенос парка (тикет 05).
