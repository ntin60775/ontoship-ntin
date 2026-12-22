# Тикет 02 — Слияние, шаг после слияния, откат и отчёт

Блокеры: 01.
Статус: влит 2026-12-22.

Зачем: `ship` и `orchestrator` исполняют объявленную фазу после слияния до
записи статуса. Красный шаг откатывает целевую ветку с защитой от чужих
коммитов. Отчёт называет шаг, код и причину.

## Демо-путь

Временный git-репозиторий с паком из тикета 01. Зелёный гейт после
слияния разрешает статус и снос. Красный гейт возвращает целевую ветку к
`base`, а worktree и ветка тикета остаются. Грязная или сдвинутая целевая
ветка останавливает проход. Контрактные тесты `ship` и `orchestrator`
называют этот порядок, отчёт и лимит доработок.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К2.1 | Г3 | `tickets/post-merge-review/02-evidence/ship-contract.log` | `pytest tests/test_skill_ship.py::test_post_merge_step_and_rollback_contract` | Скилл `ship`, канон и зеркало методов описывают: автоприёмка до слияния, шаг после слияния до статуса, зелёный порядок, красный сброс с проверкой последнего коммита, `base` и чистоты, worktree целевой ветки, прерывание и прежний порядок без объявления; тест зелёный; вывод в логе |
| К2.2 | Г3 | `tickets/post-merge-review/02-evidence/orchestrator-contract.log` | `pytest tests/test_skill_orchestrator.py::test_orchestrator_post_merge_and_rollback_contract` | `orchestrator` несёт тот же порядок, откат, сохранение worktree и прерывание; тест зелёный; вывод в логе |
| К2.3 | Г5 | `tickets/post-merge-review/02-evidence/refinement.log` | `pytest tests/test_skill_orchestrator.py::test_post_merge_red_gate_refinement_limit` | Красный шаг после слияния считается красным гейтом и доработкой; лимит три; четвёртая доработка — стоп и вопрос; ручной `ship` без воркера останавливается с вопросом; неподтверждённое завершение процесса и смена целевой ветки останавливают проход без сброса; вывод теста в логе |
| К2.4 | Г6 | `tickets/post-merge-review/02-evidence/report.log` | `pytest tests/test_skill_ship.py::test_post_merge_report_and_cycle_contract` | Отчёт и файл тикета называют имена шагов, код выхода и причину; цикл закрыт после зелёного шага, статуса и синхронизации или названного sync-пробела; вывод в логе |
| К2.5 | Г7 | `tickets/post-merge-review/02-evidence/live-probe.md` | `probe tickets/post-merge-review/02-evidence/live-probe.md` | Проба во временном git-репозитории показывает зелёный шаг, красный шаг с откатом, защиту от грязной и сдвинутой ветки и остановку после прерывания; команды и вывод записаны |

## Что не входит

Ссылки обзора, ревью до слияния, чистка и ручные гейты — тикет 03.
Сводная проба, полный контур и выпуск — тикет 04.

## Разбор расхождений

Расхождений ожидание/факт не было. Замечания панели разобраны в разделе
«Панель»: два сняты с обоснованием, остальные исправлены.

## Панель

Панель: reviewer-spec → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-tests → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-code → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-kb → minimax-high (minimax-deepseek/DeepSeek-Flash), high.

Обязательные замечания панели исправлены в этом проходе: живая проба
показывает команды и вывод отката, защиты и прерывания; `run_gates.py` не
зависает на потомке с открытой трубой; автоприёмка не требует push;
канон не называет шаг обзора раньше тикета 03; тесты тикета 02 не требуют
критериев обзора из тикета 03. Два замечания сняты: правка `run_gates.py`
нужна для доказательства Г6, снятие противоречия «отказ ревью» и
«других ручных гейтов нет» сделано минимально, перечень ручных гейтов
оставлен тикету 03. Необязательные замечания исправлены все. Отчёт
панели — `02-evidence/panel-report.md`.

## Проверки

- `python3 -m pytest tests/test_skill_ship.py::test_post_merge_step_and_rollback_contract tests/test_skill_orchestrator.py::test_orchestrator_post_merge_and_rollback_contract tests/test_skill_orchestrator.py::test_post_merge_red_gate_refinement_limit tests/test_skill_ship.py::test_post_merge_report_and_cycle_contract -q` — 4 passed.
- `python3 -m pytest tests/ -q` — 1242 passed.
- `grep -RniE 'unica|1[cс]-' skills/ship skills/orchestrator skills/pack` — вывод пуст, код 1, `02-evidence/bundles-grep.log`.
- `python3 skills/kb-search/gitmark.py index`, `lint --strict` — чисто.
- Краснота новых тестов на базовом коммите `cacd215` — 5 failed, `02-evidence/base-red.log`.
- Живая проба — `02-evidence/live-probe.md`: зелёный шаг, красный шаг с откатом, защита от грязной и сдвинутой ветки, остановка после прерывания, фаза без объявления, прежний порядок pre-merge.
- Доказательства К2.1–К2.4 — `02-evidence/ship-contract.log`, `orchestrator-contract.log`, `refinement.log`, `report.log`.
- Механические гейты паков — паков нет (`.agents/packs` отсутствует), названный пробел.
- `sync`: main отправлен в origin вместе с веткой тикета.

## Метрики

Метрики: осмотров — 5, поправок — 0, перезапусков воркера — 0, доработок — 1, запусков ролей — 6. Пойманных отклонений нет.
