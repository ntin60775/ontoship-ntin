# Тикет 03 — Ссылки обзора, ревью до слияния, чистка и ручные гейты

Блокеры: 02.
Статус: влит 2026-12-23.

Зачем: после сноса worktree и ветки дифф тикета остаётся доступным по
ссылкам. Проект с флагом ревью останавливает проход перед слиянием.
Канон и закрытые спеки знают новый ручной гейт.

## Демо-путь

Временный git-репозиторий сохраняет `base` и `tip` по именам ссылок.
`git diff <base>..<tip>` читается после удаления ветки и worktree. Проход
с `review_before_merge: true` в режиме одного тикета показывает «готово к
ревью» и спрашивает «вливать?». Режим «весь юнит» вопрос не задаёт.
Основная сессия удаляет ссылки после записи `unit: done`. Канон и
закрытые спеки несут четыре ручных гейта.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К3.1 | Г4, Г6 | `tickets/post-merge-review/03-evidence/refs.log` | `pytest tests/test_skill_ship.py::test_review_refs_and_report_contract` | Ссылки создаются для каждого тикета, именуются `refs/ontoship/review/<unit>/<ticket>/base` и `.../tip`, `base` и `tip` — последние коммиты, ссылки локальные; отчёт и файл тикета называют диапазон и путь артефакта из вывода шага или пробел; тест зелёный; вывод в логе |
| К3.2 | Г4, Г5 | `tickets/post-merge-review/03-evidence/review-mode.log` | `pytest tests/test_skill_orchestrator.py::test_review_stop_and_modes_contract` | Флаг действует в режиме одного тикета: остановка после автоприёмки и до слияния, вопрос в том же проходе, работа остаётся живой, ответ «нет» возвращает работу и не входит в счётчик; «весь юнит» заранее разрешает слияние; прерывание оставляет следы; тест зелёный; вывод в логе |
| К3.3 | Г4 | `tickets/post-merge-review/03-evidence/cleanup.log` | `pytest tests/test_skill_ship.py::test_cleanup_review_refs_contract` | Чистку ведёт основная сессия после успешной записи `unit: done`; команда идёт по списку `git for-each-ref` и удаляет `git update-ref -d`; очистка идемпотентна; правило есть в зеркале методов и каноне; тест зелёный; вывод в логе |
| К3.4 | Г9 | `tickets/post-merge-review/03-evidence/closed-contracts.log` | `pytest tests/test_canon_sync.py::test_manual_gates_and_closed_specs_contract` | Канон, зеркало и закрытые спеки называют четыре ручных гейта, шаг после слияния, автоприёмку до слияния и три причины доработок; якоря обновлены; мутационная проба ловит возврат старого перечня; вывод в логе |
| К3.5 | Г7 | `tickets/post-merge-review/03-evidence/live-probe.md` | `probe tickets/post-merge-review/03-evidence/live-probe.md` | Проба показывает скрытые ссылки `base`/`tip`, чтение диффа после сноса worktree и ветки, удаление ссылок после записи `unit: done` и прежний порядок без объявления; команды и вывод записаны |

## Что не входит

Сводная проба, полный контур и выпуск — тикет 04. Проектный
review-worktree и 1С-команды — 1C-DSH.

## Разбор расхождений

Расхождений ожидание/факт не было. Замечания панели разобраны в разделе
«Панель» и закрыты в этом проходе. Исполнение шло в основной сессии по
команде оператора, без воркера.

## Панель

Панель: reviewer-spec → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-tests → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-code → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-kb → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high.

Обязательные замечания панели исправлены в этом проходе: шаг Merge и схема
оркестратора остановлены вопросом ревью; живая проба показывает команду
удаления ссылок. Необязательные замечания исправлены все: порядок ship в
каноне и зеркале, дубль `base` и `tip`, сохранение ссылок при отказе
ревью, переносы строк, нормы закрытых спек без хроники, перечень ручных
гейтов в `plan-format.md`. Отчёт панели — `03-evidence/panel-report.md`.

## Проверки

- `python3 -m pytest tests/test_skill_ship.py::test_review_refs_and_report_contract tests/test_skill_orchestrator.py::test_review_stop_and_modes_contract tests/test_skill_ship.py::test_cleanup_review_refs_contract tests/test_canon_sync.py::test_manual_gates_and_closed_specs_contract -q` — 4 passed.
- `python3 -m pytest tests/ -q` — 1275 passed.
- `python3 skills/kb-search/gitmark.py index`, `lint --strict` — чисто.
- Краснота новых тестов на базовом коммите `0e4c364` — 4 failed,
  `03-evidence/base-red.log`.
- Живая проба — `03-evidence/live-probe.md`: локальные ссылки `base`/`tip`,
  дифф после сноса worktree и ветки, чистка после `unit: done`, прежний
  порядок без объявления шага после слияния.
- Доказательства К3.1–К3.4 — `03-evidence/refs.log`,
  `03-evidence/review-mode.log`, `03-evidence/cleanup.log`,
  `03-evidence/closed-contracts.log`.
- Механические гейты паков — паков нет (`.agents/packs` отсутствует),
  названный пробел.
- `sync`: main отправлен в origin вместе с веткой тикета.

## Метрики

Метрики: осмотров — 0, поправок — 0, перезапусков воркера — 0, доработок — 1, запусков ролей — 4. Пойманных отклонений нет.
