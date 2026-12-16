# T1 — скилл-оркестратор, команда, старт и остановка

Блокеры: нет.
Статус: влит 2026-12-16.

Зачем: в ядре нет поставляемого скилла-оркестратора. После среза фраза
запуска приводит в скилл: он читает состояние юнита, даёт сводку и
останавливается, если следующий шаг — не исполнение. Роли, изоляция,
петля и схемы — следующие срезы.

## Демо-путь

`scripts/install.sh` в temp-проекте ставит бандл `orchestrator`;
`scripts/install.sh --check` его видит. `AGENTS.md` и
`skills/init/SKILL.md` несут команду «онтошип оркестр, юнит <slug>».
`python3 -m pytest tests/test_skill_orchestrator.py -q` зелёный на якорях
старта, сводки и стопов; полный `python3 -m pytest -q` зелёный.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г1 | `tickets/orchestrator-role/01-evidence/bundle.log` | `pytest tests/test_skill_orchestrator.py::test_skill_bundle_is_registered` | В `skills/orchestrator/SKILL.md` есть frontmatter `name`, описание и строка применения с фразой «онтошип оркестр, юнит <slug>»; бандл есть в `SKILLS`, usage `scripts/install.sh`, `skills/README.md`, пинах `tests/test_install.py` и `tests/test_pack_channel.py`; `scripts/install.sh --check` в temp-проекте его видит; тест зелёный |
| К1.2 | Г1 | `tickets/orchestrator-role/01-evidence/command.log` | `pytest tests/test_skill_orchestrator.py::test_start_command_is_named` | `skills/init/SKILL.md` и управляемый блок живого `AGENTS.md` несут команду «онтошип оркестр, юнит <slug>»; установка обновляет блок; тест зелёный |
| К1.3 | Г1 | `tickets/orchestrator-role/01-evidence/ship-diff.log` | `probe tickets/orchestrator-role/01-evidence/ship-diff.log` | `git diff --name-only <база>..HEAD` не содержит путей `skills/ship`; в evidence — diff и grep носителей команды |
| К1.4 | Г2 | `tickets/orchestrator-role/01-evidence/start.log` | `pytest tests/test_skill_orchestrator.py::test_start_reads_state_and_stops` | Скилл на старте разбирает slug, читает `unit:` спеки, тикеты (`Статус:`, `Блокеры:`), записи `00-*`; сводка называет состояние юнита, последнюю запись гейта, последний влитый тикет, следующий тикет, что дальше и пробелы ролей; при отсутствии спеки, `unit: done`/`cancelled`, неисполнимом шаге (нарезка, критик, закрытие) или отсутствии `00-logic-report.md`/`00-obligations.md`/`00-projection-report.md` — сводка и стоп, роли не зовутся; тест зелёный |
| К1.5 | Г2 | `tickets/orchestrator-role/01-evidence/roles.log` | `pytest tests/test_skill_orchestrator.py::test_expected_roles_and_hard_stops` | Скилл читает `roles_check` и ожидаемый набор (`worker`, `mechanic`, роли панели ядра и установленных паков); пробел ожидаемой роли, плагина, `roles_check` или worktree-инструментов — названный пробел и стоп; занятое имя worktree или ветки при тикете без `Статус:` — вопрос оператору; тест зелёный |
| К1.6 | Г1, Г2 | `tickets/orchestrator-role/01-evidence/suite.log` | `probe tickets/orchestrator-role/01-evidence/suite.log` | Полный `python3 -m pytest -q` зелёный; `scripts/install.sh --check` в temp-проекте называет все бандлы |

## Что не входит

Роли, изоляция, петля, отчёт, блок-схемы, живая проба, версия и закрытие
— срезы 02–04. `skills/ship` не меняется.


## Разбор расхождений

не было

## Панель

Панель: reviewer-spec → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-tests → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-code → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-kb → q38 (qwen-token-plan/qwen3.8-flash), xhigh.

P2 закрыты правками прохода: разбор frontmatter переиспользует парсер `test_skill_init`; строка применения проверяется отдельно от описания; лог красной базы — `01-evidence/red-base.log`; раздел «Разбор расхождений» и строка «не было» добавлены; дата в `skills/README.md` обновлена. P3: словарь «влит», описание индекса без петли, лишний инвариант в тесте снят; проверка пина чтением текста чужого теста оставлена сознательно — критерий называет пин, а не поведение; diff-лог пересобран после коммита evidence. P1 нет.
