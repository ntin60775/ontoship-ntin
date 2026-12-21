# Тикет 03 — Закрытые спеки, отчёты и model-bench

Блокеры: 02.
Статус: влит 2026-12-21.

Зачем: убрать из действующих контрактов старые формы речи и личные
исключения, чтобы УТР не спорил с закрытыми спеками. Правила отчётов в
скиллах перестают тащить внутренние метрики, исторические отчёты и
evidence не трогаются.

## Демо-путь

Закрытые `operator-text`, `orchestrator-role`, `deliver`,
`orchestrator-supervision` и `upgrade-engine` переписаны без старых
фрагментов; правила отчётов в `skills/orchestrator` и `skills/deliver`
не содержат внутренних счётчиков и названий; model-bench не тронут;
тесты контрактов и поиск старых фрагментов зелёные.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К3.1 | Г6 | `tickets/utr-adoption/03-evidence/contracts.log` | `pytest tests/test_utr_contracts.py::test_closed_specs_revised` | Спеки `operator-text`, `orchestrator-role`, `deliver`, `orchestrator-supervision` и `upgrade-engine` не содержат старых фрагментов, противоречащих УТР и решениям 13–16; пометки «Заменено.» у ask-спек сохранены; `deliver` сохраняет смысл предупреждения до «поставлено»; якоря тестов, читающих спеки, обновлены; тест зелёный |
| К3.2 | Г6 | `tickets/utr-adoption/03-evidence/reports.log` | `pytest tests/test_utr_contracts.py::test_reports_hide_internal_metrics` | Правила и шаблоны отчётов в `skills/orchestrator/SKILL.md` и `skills/deliver/SKILL.md` не требуют внутренних счётчиков и названий; метрики остаются в evidence и файле тикета; негативный якорь краснит на возврате внутреннего ярлыка; исторические отчёты и evidence не изменены; тест зелёный |
| К3.3 | Г6 | `tickets/utr-adoption/03-evidence/bench.md` | `probe tickets/utr-adoption/03-evidence/bench.md` | Промпты `tests/model-bench/**` не изменены, проектные правила и 1C-DSH не тронуты, ссылка на ишью 37 записана; вывод поиска и `git diff --name-only` в evidence |

## Что не входит

Ask-вопрос и его гейт — тикет 02. Живые носители вне отчётов и закрытых
спек — тикет 04. Выпуск и потребители — тикет 05.

## Разбор расхождений

не было

## Панель

Панель: reviewer-spec → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-tests → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-code → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-kb → minimax-high (minimax-deepseek/DeepSeek-Flash), high.

Правки прохода по находкам панели. В `operator-text` удалён старый
фрагмент об ask-плане: спека уже переписана по УТР. Для метрик добавлена
строка `Метрики:` в правилах трекера: живой счётчик остаётся в сеансе,
итог прогона идёт в evidence и файл тикета. Решение 7 `orchestrator-role`
разделяет живой счётчик и итог. В `deliver` термин `warning` заменён на
предупреждение установщика. Проверки отчётов теперь смотрят все абзацы и
шаги, учитывают падежи и каждый ярлык отдельно; красные пробы живут в
тестах скиллов. Evidence пересобрано воспроизводимыми командами;
добавлены проверки model-bench, проектных правил и 1C-DSH. Форма УТР в
изменённых фрагментах поправлена.
