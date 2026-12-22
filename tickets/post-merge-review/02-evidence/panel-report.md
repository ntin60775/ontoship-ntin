# Отчёт панели — post-merge-review, тикет 02

- Прогон: один; база — `cacd215`, ревью — `git diff cacd215..cbd5c19`.
- Активный профиль `web`, раскладка `fresh-minimax`; `roles_check` — `gaps: none`.
- Все четыре роли стартовали в одном сообщении после `roles_check`;
  рассрочки по ёмкости не было, ролей с пустой областью нет.
- Панель: `reviewer-spec → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-tests → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-code → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-kb → minimax-high (minimax-deepseek/DeepSeek-Flash), high`.

## Выводы ролей

- `reviewer-spec`: вернуть.
  - P1 `tickets/post-merge-review/02-evidence/live-probe.md:31` — откат, защита, прерывание без команд и вывода.
  - P2 `skills/pack/run_gates.py:110` — правка исполнителя гейтов вне критериев тикета 02.
  - P2 `tests/test_skill_ship.py:1767` — требуют правил обзора из тикета 03.
  - P2 `docs/decisions/ontoship-core.md:159` — «отказ ревью» при «других ручных гейтов нет».
  - P3 `skills/ship/references/method-phases.md:48` — порядок фазы без шага после слияния.
- `reviewer-tests`: вернуть.
  - P2 `tests/test_skill_ship.py:1777` — `unica` ловит `communicate`, правка `run_gates` вне тикета.
  - P2 `tickets/post-merge-review/02-evidence/live-probe.md:31` — сценарии 2–5 без команд.
  - P2 `tickets/post-merge-review/02-evidence/live-probe.md:55` — остановка после прерывания не показана.
  - P2 `tickets/post-merge-review/02-evidence/base-red.log:4` — нет теста 1С-команд, краснота не показана.
  - P3 `tests/test_skill_orchestrator.py:352` — узлы схемы не из спеки.
- `reviewer-code`: принять с находками.
  - P2 `skills/pack/run_gates.py:157` — `join` без таймаута вешает проход при фоновом потомке.
  - P2 `skills/ship/SKILL.md:182` — автоприёмка требует push до слияния.
  - P3 `skills/pack/run_gates.py:144` — обработка `OverflowError` недостижима.
  - P3 `skills/pack/run_gates.py:113` — ошибка чтения теряет вывод.
  - P3 `skills/pack/run_gates.py:132` — сбор вывода переписан без пробы.
  - P3 `tests/test_pack_gates.py:484` — нет пробы на потомка с открытой трубой.
  - P3 `tests/test_skill_orchestrator.py:880` — сбитый отступ тела цикла.
  - P3 `docs/decisions/ontoship-core.md:120` — обзорный порядок фаз без шага после слияния.
- `reviewer-kb`: вернуть.
  - P2 `docs/decisions/ontoship-core.md:120` — сводная цепочка пропускает шаг после слияния.
  - P3 `docs/decisions/ontoship-core.md:6` — поле `updated` не обновлено.
  - P3 `docs/decisions/ontoship-core.md:148` — термины `base` и `tip` не определены.

## Триаж и правки

Всё исправлено в этом проходе коммитом `cbd5c19`, кроме двух снятых замечаний.

- P1 и P2 по живой пробе: проба переписана, сценарии 2–5 показывают
  команды `git rev-parse`, `git merge-base --is-ancestor`,
  `git status --porcelain`, `git reset --hard` и их вывод; остановка после
  прерывания показана отдельной командой.
- P2 о правке `run_gates.py` и тесте `unica|1[cс]-` снят: правка нужна для
  доказательства Г6, которое входит в тикет 02.
- P2 о правилах обзора в тесте: якоря сужены до К2.4; диапазон обзора и
  путь проектного артефакта доказывает тикет 03 (К3.1).
- P2 о противоречии канона: фраза «при отказе ревью остаются» убрана из
  канона и зеркала; правило сохранения ссылок осталось в `ship` и
  `orchestrator`. Перечень ручных гейтов не менялся: подтверждение ревью
  вводит тикет 03 (Г9).
- P2 о зависании `join`: сбор вывода переведён на ожидание с общим сроком
  `timeout_s`; фоновый потомок с открытой трубой даёт красный гейт;
  добавлены пробы потомка и таймаута.
- P2 о push в автоприёмке: требование синхронизации убрано, синхронизация
  после зелёного шага.
- P2 о базовой красноте: `base-red.log` теперь содержит пять тестов,
  включая `test_core_bundles_have_no_1c_commands`; на базе 5 failed.
- P3 исправлены все: `updated`, определения `base` и `tip`, порядок фаз
  зеркала, отступ теста, схема оркестратора, пробы `run_gates`.

Открытых P1/P2/P3 нет, открытых ишью нет.
