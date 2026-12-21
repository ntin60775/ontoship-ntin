# T1 — наблюдение за воркером оркестратора

Блокеры: нет.
Статус: влит 2026-12-21.

Зачем: оркестратор не ждёт молча завершения длинной работы воркера —
периодически смотрит артефакты, поправляет воркера в той же сессии и
перезапускает его после неисправленного отклонения. Тот же срез
фиксирует поля пассивной оценки, чтобы потом ответить, стоил ли механизм
своей цены.

## Демо-путь

`python3 -m pytest tests/test_skill_orchestrator.py -q` зелёный на новых
якорях наблюдения, поправки, перезапуска и evals; в
`skills/orchestrator/SKILL.md` есть раздел «Наблюдение за воркером» и узел
схемы; закрытая `docs/plans/orchestrator-role.md` явно ревизована;
полный `python3 -m pytest -q` зелёный.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г1 | `tickets/orchestrator-supervision/01-evidence/watch.log` | `pytest tests/test_skill_orchestrator.py::test_worker_watch_contract` | В скилле есть раздел «Наблюдение за воркером» и узел основной схемы; шаг — `wait_agent` с `timeout_ms: 300000`; ранний возврат не плановый осмотр; осмотр читает `git log`, `git status`, `git diff --stat` и голову целевой ветки; движение — новый коммит или изменённый файл; наблюдение только за воркером; тест зелёный |
| К1.2 | Г2 | `tickets/orchestrator-supervision/01-evidence/correction.log` | `pytest tests/test_skill_orchestrator.py::test_deviation_and_correction_contract` | Отклонение — закрытый перечень из четырёх признаков; статус `running` не даёт ложного застоя; поправка — `send_message` в ту же сессию с привязкой к артефакту; поправка вне счётчика доработок, не больше двух на запуск, третья — путь перезапуска; проверка после закрытия хода, в который она доставлена; изменение целевой ветки — стоп и вопрос; тест зелёный |
| К1.3 | Г3 | `tickets/orchestrator-supervision/01-evidence/restart.log` | `pytest tests/test_skill_orchestrator.py::test_worker_restart_contract` | Перезапуск ждёт статуса не `running` по `list_agents`, не шлёт старой сессии сообщений, снимает голову, дифф и неотслеживаемые файлы в evidence, сбрасывает ветку и рабочее дерево к последнему чистому коммиту, сохраняет `.agents/skills`, даёт новое имя и новую пачку, передаёт перечень проваленного; не больше одного перезапуска на запуск; отчёт воркера не доказательство; тест зелёный |
| К1.4 | Г4 | `tickets/orchestrator-supervision/01-evidence/stops.log` | `pytest tests/test_skill_orchestrator.py::test_supervision_stops_and_tools_contract` | INIT проверяет `wait_agent` до спавна; нет `interrupt_agent` при нужде — стоп и вопрос оператору, старый воркер остаётся живым и новых поправок ему не слать; плагин и ключ настройки названы; второго цикла ревью и новых ролей нет; тест зелёный |
| К1.5 | Г5 | `tickets/orchestrator-supervision/01-evidence/old-spec.log` | `pytest tests/test_skill_orchestrator.py::test_supervision_revises_old_contract` | Закрытая `docs/plans/orchestrator-role.md` ревизована: норма одной сессии получила исключение, фраза «не сквозь перезапуски» заменена на «не сквозь новые запуски»; тест-якорь обновлён; текущий текст старой спеки — правда; тест зелёный |
| К1.6 | Г5 | `tickets/orchestrator-supervision/01-evidence/scope-diff.log` | `probe tickets/orchestrator-supervision/01-evidence/scope-diff.log` | `git diff --name-only <база>..HEAD` меняет скилл оркестратора, его старую спеку и тест-якоря; путей `skills/ship` и `skills/critic` в диффе нет |
| К1.7 | Г6 | `tickets/orchestrator-supervision/01-evidence/evals.log` | `pytest tests/test_skill_orchestrator.py::test_supervision_evals_fields_contract` | В сжатом отчёте и evidence фиксируются осмотры, поправки, перезапуски, доработки, запуски ролей, пойманные отклонения и исход; `baseline` и `evals` определены; отдельных модельных прогонов, синтетических сценариев и пилотов нет; поле перезапусков — «недоступно» в штатных пресетах; длительности из логов; сводка не раньше трёх прогонов; тест зелёный |

## Что не входит

Выпуск версии, тег и закрытие юнита — срез 02. Изменения `skills/ship`,
`skills/critic`, новых ролей и файлов состояния нет.

## Разбор расхождений

- Краснота новых тестов на базовом коммите — `01-evidence/red-base.log`,
  шесть новых тестов на базе падают.
- К1.6: `01-evidence/scope-diff.log` не был снят в первом проходе; снят
  после правок, путей `skills/ship` и `skills/critic` в диффе нет.
- Полный набор тестов в `01-evidence/suite.log` был помечен критерием
  К1.6, хотя К1.6 — срез scope-diff; заголовок лога исправлен на демо-путь
  тикета.

## Панель

Панель: reviewer-spec → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-tests → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-code → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-kb → minimax-high (minimax-deepseek/DeepSeek-Flash), high.

Критичная и обязательные находки панели закрыты правками прохода: снят
`01-evidence/scope-diff.log` (К1.6); в `test_worker_restart_contract`
добавлены якорь и мутационная проверка стопа при неподтверждённой
остановке; заголовок `suite.log` исправлен. Необязательные: поднят
`updated` в `docs/plans/orchestrator-role.md`, шапка тестов называет новый
юнит, заголовок раздела отчёта возвращён к `## Отчёт`. После правок
критичных и обязательных находок не осталось.
