# T2 — выпуск MINOR, тег и закрытие юнита

Блокеры: 01.
Статус: влит 2026-12-21.

Зачем: наблюдение за воркером меняет поставляемый скилл оркестратора —
нужны запись версии, зелёный гейт выпуска и закрытие юнита после
финальной приёмки оператора. Тег и push — отдельная команда оператора.

## Демо-путь

`upgrade/ledger.yaml` несёт запись MINOR с причиной для наблюдения за
воркером; `upgrade verify --release` зелёный; тег MINOR стоит на tip и
отправлен — по команде оператора; после финальной приёмки оператора спека
получает `unit: done`, в папке юнита есть `00-closure.md`, проверка
закрытия без нарушений.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К2.1 | Г7 | `tickets/orchestrator-supervision/02-evidence/ledger.log` | `probe tickets/orchestrator-supervision/02-evidence/ledger.log` | В `upgrade/ledger.yaml` есть запись MINOR с непустой причиной для наблюдения за воркером; версия и причина видны в логе |
| К2.2 | Г7 | `tickets/orchestrator-supervision/02-evidence/release.log` | `probe tickets/orchestrator-supervision/02-evidence/release.log` | `upgrade verify --release` зелёный, выход 0; вывод гейта выпуска сохранён; до появления тега красный прогон и отсутствие тега названы |
| К2.3 | Г7 | `tickets/orchestrator-supervision/02-evidence/tag.log` | `probe tickets/orchestrator-supervision/02-evidence/tag.log` | Тег MINOR стоит на tip и отправлен; `git rev-parse` и `ls-remote --tags` подтверждают; тег поставлен командой оператора `release`, не оркестратором |

## После финишной приёмки

После финальной приёмки оператора юнит получает `unit: done`;
`validate_criteria.py --closure` пишет `00-closure.md` и проверяет закрытие
без нарушений. Это unit-level закрытие, а не критерий приёмки тикета; его
доказательство — diff закрытия и запись `00-closure.md`.

## Порядок выпуска

Ожидаемая версия — следующая MINOR после `v3.2.0` (`v3.3.0`), точную
версию подтверждает оператор при выпуске. Запись версии входит в этот
тикет. Тег ставит оператор командой `release` на tip `main` после merge
тикета; `02-evidence/release.log` и `02-evidence/tag.log` снимаются с
дерева тега и фиксируются следующим docs-коммитом. До merge тега нет;
красный прогон гейта до тега хранится в `release.log`, зелёный добавляется
после тега.

## Разбор расхождений

- До merge тега `v3.3.0` нет: `02-evidence/release.log` нёс красный прогон
  гейта и отсутствие тега. После команды оператора `release` тег поставлен
  на tip `main`, зелёный прогон и `02-evidence/tag.log` добавлены
  docs-коммитом.
- Проба `git archive` без `.git` даёт шесть падений тестам, которым нужны
  git-метаданные; чистый клон тега `v3.3.0` зелёный (`install --check: ok`,
  1187 тестов, KB lint чист). Логи — `02-evidence/tag-probe.log` и
  `02-evidence/archive-probe.log`. Тег не переносился.

## Панель

Панель: reviewer-spec → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-tests → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-kb → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-code — пропуск (пустая область, кода в срезе нет).

Обязательная находка панели закрыта правкой прохода: раздел «Разбор
расхождений» называл «не было», хотя зелёный гейт и тег идут после merge
и команды оператора `release`; расхождение описано. Критичных и
обязательных находок после правки не осталось.

## Что не входит

Изменение скилла и тестов — срез 01. Перенос тега и запуск релиза
оркестратором, правки `skills/ship`, `skills/critic` и `review-roles` не
входят.
