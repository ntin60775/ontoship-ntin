# Тикет 01 — Контракт пака и фазы гейтов

Блокеры: нет.
Статус: влит 2026-12-22.

Зачем: проект объявляет фазу гейта, время и флаг ревью в манифесте пака.
Ядро исполняет гейты выбранной фазы и передаёт команде контекст тикета.
После тикета временный пак показывает работу до слияния и после слияния.

## Демо-путь

Временный проект получает пак в `.agents/packs/probe/manifest.json` с
гейтами фаз `pre-merge` и `post-merge`. Валидатор пака принимает поля и
отвергает неверные значения. `python3 skills/pack/run_gates.py <tmp>
--stage post-merge` запускает только гейты после слияния и передаёт
переменные окружения. Вывод и код фазы `pre-merge` прежние.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г1 | `tickets/post-merge-review/01-evidence/schema.log` | `pytest tests/test_pack_validator.py::test_manifest_phase_timeout_and_review_flag` | Валидатор принимает `stage`, `timeout_s` и `review_before_merge`; эталонный манифест без новых полей валиден; неизвестный ключ, чужое значение фазы, небулев флаг, нулевое и отрицательное время отвергаются; вывод теста в логе |
| К1.2 | Г1, Г2 | `tickets/post-merge-review/01-evidence/gate-run.log` | `pytest tests/test_pack_gates.py::test_stage_filter_order_and_phase_zero` | `--stage` запускает только выбранную фазу в порядке имён паков и манифестов; пустая фаза даёт строку о нуле гейтов и код 0; «паков нет» и «пак без гейтов» различаются; вывод и коды `pre-merge` не меняются; вывод теста в логе |
| К1.3 | Г1, Г2 | `tickets/post-merge-review/01-evidence/timeout-env.log` | `pytest tests/test_pack_gates.py::test_gate_timeout_process_group_and_env` | Время берётся из `timeout_s`; таймаут завершает группу процессов и ждёт выхода; команда получает `ONTOSHIP_UNIT`, `ONTOSHIP_TICKET`, а фаза `post-merge` ещё `ONTOSHIP_REVIEW_BASE` и `ONTOSHIP_REVIEW_TIP`; неизвестная фаза даёт код 2; невалидный манифест отвергается до запуска; вывод теста в логе |
| К1.4 | Г1 | `tickets/post-merge-review/01-evidence/contract.log` | `pytest tests/test_canon_sync.py::test_pack_phase_contract_anchors` | Оба носителя контракта пака и скилл `pack` называют поля, фазы, время, окружение и правило пустой фазы; тест зелёный; вывод в логе |

## Что не входит

Слияние, шаг после слияния и откат — тикет 02. Ссылки обзора, ревью и
ручные гейты — тикет 03. Полная проба, контур и выпуск — тикет 04.

## Разбор расхождений

не было

## Панель

Панель: reviewer-spec → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-tests → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-code → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-kb → minimax-high (minimax-deepseek/DeepSeek-Flash), high.

Обязательные замечания панели исправлены в этом проходе: трассировка
`test_stage_filter_order_and_phase_zero` переведена на Г2; огромный
`timeout_s` больше не даёт traceback. Необязательные замечания тоже
исправлены: трассировки разделены по Г1/Г2, ожидания валидатора ослаблены
до контрактных фактов, docstring переведён, дубли контракта убраны,
описаны хвост таймаута, наследование окружения и условие `exit 0`,
добавлена проба неподтверждённого завершения группы. Отчёт панели —
`01-evidence/panel-report.md`.

## Проверки

- `python3 -m pytest tests/test_pack_validator.py tests/test_pack_gates.py tests/test_canon_sync.py -q` — 188 passed.
- `python3 -m pytest tests/ -q` — 1207 passed.
- `python3 skills/kb-search/gitmark.py index`, `lint --strict` — чисто.
- Краснота новых тестов на базовом коммите `275502c` — 4 failed,
  `01-evidence/base-red.log`.
- Механические гейты паков — паков нет (`.agents/packs` отсутствует),
  названный пробел.
- Доказательства К1.1–К1.4 — `01-evidence/schema.log`,
  `01-evidence/gate-run.log`, `01-evidence/timeout-env.log`,
  `01-evidence/contract.log`.
- `sync`: main отправлен в origin вместе с веткой тикета.

## Метрики

Метрики: осмотров — 1, поправок — 0, перезапусков воркера — 0, доработок — 1, запусков ролей — 6. Пойманных отклонений нет.
