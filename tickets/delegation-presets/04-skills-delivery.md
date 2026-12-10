# 04 — Скиллы и поставка: `spawn_role`, снятие реестра

Блокеры: 02.
Статус: влит 2026-12-10

Зачем: маршрут роли больше не лежит в проекте. Скиллы зовут
`spawn_role`, `init` и `deliver` проверяют плагин и покрытие ролей
активной раскладкой, `.agents/config.toml` и его код уходят.

## Демо-путь

`init` без плагина отказывает и называет причину; в скиллах нет
`config.toml` и `sync_config.py`; `grep -rn "config.toml" skills/` пуст;
pytest зелёный.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К4.1 | Г7 | `tickets/delegation-presets/04-evidence/registry-removed.log` | `probe tickets/delegation-presets/04-evidence/registry-removed.log` | `.agents/config.toml`, `sync_config.py`, `ROLE_ROUTES` и `POOL_ROUTES` отсутствуют; `test_role_registry` остаётся сторожем перечня ролей; матричные парити-тесты с invariant-маркерами сняты |
| К4.2 | Г7 | `tickets/delegation-presets/04-evidence/init-refusal.log` | `pytest tests/test_skill_init.py::test_init_refuses_without_the_plugin` | `init` без установленного плагина отказывает; реестр не пишется; непокрытая роль пака — отказ, не молчание |
| К4.3 | Г7 | `tickets/delegation-presets/04-evidence/deliver.log` | `pytest tests/test_skill_deliver.py::test_deliver_checks_the_plugin_and_names_the_profile` | `deliver` проверяет плагин и покрытие ролей активной раскладкой и называет активный профиль в акте поставки |
| К4.4 | Г8 | `tickets/delegation-presets/04-evidence/skills-grep.log` | `probe tickets/delegation-presets/04-evidence/skills-grep.log` | семь носителей говорят «маршрут отдаёт `spawn_role`» и «проекция»; нет `config.toml`, `sync_config.py` и «трёх членов»; таблица `init` — таблица поставки |
| К4.6 | Г3 | `tickets/delegation-presets/04-evidence/family-rule.log` | `probe tickets/delegation-presets/04-evidence/family-rule.log` | скилл `critic` и тест пула считают семейство объявленным полем маршрута `family`, а не идентификатором модели: два разных id одной модели — одно семейство, `glm-5.3` и `glm-5.4` — разные |
| К4.5 | Г10 | `tickets/delegation-presets/04-evidence/full-suite.log` | `probe tickets/delegation-presets/04-evidence/full-suite.log` | `python3 -m pytest -q` зелёный; `gitmark lint --strict` чисто |

## Что не входит

Панель (тикет 03), перенос парка (тикет 05).
