# Тикет 01 — УТР-скилл, глоссарий и глобальное правило

Блокеры: нет.
Статус: влит 2026-12-21.

Зачем: дать ядру УТР один поставляемый источник — закреплённую копию
скилла с глоссарием и линтером — и довести его до глобального правила и
управляемого блока `init`. После тикета установщик ставит скилл
потребителю, а агент получает ядро правила в новой сессии.

## Демо-путь

`install.sh` в temp-проекте ставит скилл `simplified-technical-russian`;
`utr_lint.py --lexicon` читает глоссарий; глобальный `AGENTS.md` и
управляемый блок `init` несут ядро УТР; тесты состава, шаблона и
глобального правила зелёные.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г1 | `tickets/utr-adoption/01-evidence/install.log` | `pytest tests/test_utr_core.py::test_vendored_skill_and_install_composition` | В `skills/simplified-technical-russian/` лежит вендоренная копия скилла на закреплённом коммите; `LICENSE` и примечание о ГОСТ на месте; `scripts/install.sh`, `skills/README.md`, `tests/test_install.py` и `tests/test_pack_channel.py` знают новый бандл; установка в temp-проект ставит его; тест зелёный |
| К1.2 | Г1 | `tickets/utr-adoption/01-evidence/lint.log` | `pytest tests/test_utr_core.py::test_glossary_and_lint_in_bundle` | В бандле лежат `glossary.json` и `scripts/utr_lint.py`; глоссарий читается линтером с `--lexicon`; текст upstream-скилла не изменён; глобальный `~/.agents/glossary.json` ведёт на глоссарий бандла; тест и вывод линтера зелёные |
| К1.3 | Г1 | `tickets/utr-adoption/01-evidence/non-git.md` | `probe tickets/utr-adoption/01-evidence/non-git.md` | Созданы личный клон upstream на закреплённом коммите, симлинк `~/.agents/skills/simplified-technical-russian` на вендоренную копию; вывод `git rev-parse HEAD`, `ls -l` симлинков и копии глобального `AGENTS.md` до правки записан в evidence |
| К1.4 | Г2 | `tickets/utr-adoption/01-evidence/global-rule.log` | `pytest tests/test_utr_core.py::test_global_rule_and_init_core` | В `~/.agents/AGENTS.md` и шаблоне `skills/init/SKILL.md` есть раздел УТР с ядром скилла: область, исключения, форма, термины, приоритет, точность; противоречащие пункты убраны; проектное правило не отменяет УТР; копия глобального файла снята; тест и поиск старых пунктов зелёные |
| К1.5 | Г2 | `tickets/utr-adoption/01-evidence/init.log` | `pytest tests/test_utr_core.py::test_global_rule_and_init_core` | Повторный `init` на temp-проекте не меняет управляемый блок; блок содержит ядро УТР и указатель на установленный скилл; вывод `init` и diff записаны в evidence |

## Что не входит

Ask-вопрос, маркер и гейт — тикет 02. Закрытые спеки, отчёты и
model-bench — тикет 03. Перечень живых носителей и якорей — тикет 04.
Выпуск, тег и потребители — тикет 05.

## Разбор расхождений

не было

## Панель

Панель: reviewer-spec → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-tests → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-code → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-kb → minimax-high (minimax-deepseek/DeepSeek-Flash), high.

P1 закрыт правкой прохода: тест идемпотентности init проверял собственный
helper, helper убран, повторный прогон init доказан evidence `init.log`.
P2 закрыты: проверка `~/.agents` перенесена из тестов в evidence; `allow` в
`glossary.json` опустошён; раздел «Разбор расхождений» добавлен; `init.log`
воспроизводим без функции `apply_block`; `README.md` и `VENDOR.md` бандла
связаны из индекса скиллов. P3 закрыты: ядро УТР заменено дословными
выдержками `SKILL.md`; `updated` обновлён; код возврата линтера в логе
исправлен; глобальные ссылки указывают на корневой чекаут. Полный контур
Python — 1190 passed.
