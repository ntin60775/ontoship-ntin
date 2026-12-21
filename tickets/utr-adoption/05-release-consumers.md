# Тикет 05 — Аудит гейтов, выпуск и потребители

Блокеры: 04.
Статус: влит 2026-12-21.

Зачем: зафиксировать аудит остальных гейтов, выпустить изменённую
поверхность записью MINOR с зелёным гейтом и передать результат
потребителям через штатный `init`. Тег и push идут после зелёной проверки.

## Демо-путь

Аудит гейтов записан; в `upgrade/ledger.yaml` стоит запись MINOR с пустым
`packages`; `upgrade verify --release` зелёный; полный контур Python, Go,
TS, `gitmark` и `utr_lint` зелёный; тег стоит на tip, ишью 37 знает
список потребителей.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К5.1 | Г7 | `tickets/utr-adoption/05-evidence/gates.log` | `probe tickets/utr-adoption/05-evidence/gates.log` | Перечень механических гейтов, красные пробы, слабые якоря и исправленный список корпуса записаны; внешний `verify-md-wrap` назван вне аудита; `utr_lint.py` и поиск старых формулировок включены; протокол зелёный |
| К5.2 | Г8 | `tickets/utr-adoption/05-evidence/release.log` | `pytest tests/test_utr_release.py::test_release_record_minor_no_packages` | В `upgrade/ledger.yaml` есть запись MINOR с пустым `packages` и причиной УТР; `upgrade verify --release` зелёный; тест зелёный |
| К5.3 | Г8 | `tickets/utr-adoption/05-evidence/contour.log` | `probe tickets/utr-adoption/05-evidence/contour.log` | Полный контур: Python-тесты, Go-тесты движка, TS-тесты плагина, `gitmark index`, `lint --strict`, `map`, `utr_lint`; все зелёные |
| К5.4 | Г8 | `tickets/utr-adoption/05-evidence/tag.md` | `probe tickets/utr-adoption/05-evidence/tag.md` | Тег MINOR стоит на tip целевой ветки, `git ls-remote` показывает его; ишью 37 обновлено списком потребителей и followups; массовой миграции нет |

## Что не входит

Массовая миграция проектов-потребителей и 1C-DSH — работа по ишью 37.
Внешний гейт хоста `verify-md-wrap` — отдельный репозиторий. Перевод
носителей — тикет 04.

## Порядок выпуска

Ожидаемая версия — следующая MINOR после `v3.3.0`: `v3.4.0`. Решение 9
спеки называет запись MINOR и тег после проверок. Запись версии входит в
этот тикет. Тег ставится на tip `main` после merge. `release.log` и
`tag.md` снимаются с дерева тега. Зелёную часть добавляет следующий
docs-коммит. До merge тега нет: красный прогон гейта хранится в
`release.log`. Тест `test_utr_release.py` красный на базовом коммите:
записи `v3.4.0` нет.

Тег на tip `main` невозможен до merge. Это порядок регламента версий
(`docs/reference/versioning.md`, «Порядок выпуска»): коммит записи →
локальный тег → `upgrade verify --release` → push. Критерий K5.4
проверяется после тега в этом же проходе.

## После финишной приёмки

После финальной приёмки оператора юнит получает `unit: done`.
`validate_criteria.py --closure` пишет `00-closure.md` и проверяет
закрытие без нарушений. Это unit-level закрытие, а не критерий приёмки
тикета; его доказательство — diff закрытия и запись `00-closure.md`.

## Разбор расхождений

- Тест `test_utr_release.py` на базовом коммите `71d24ac` красный:
  записи `v3.4.0` нет. Тест зелёный после записи в реестр.
- Гейт `upgrade verify --release` до тега красный: «запись v3.4.0:
  тега v3.4.0 нет в git». После тега гейт зелёный; вывод — в
  `release.log`.
- После merge тег `v3.4.0` поставлен на tip `main`. Гейт
  `verify --release` зелёный. `tag.md`, `tag-probe.log` и зелёный прогон
  гейта вошли в следующий docs-коммит; тег не переносился.

## Панель

Панель: reviewer-spec → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-tests → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-code → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-kb — пропуск (пустая область: документов KB в срезе нет).

Проверка нашла: до merge тег `v3.4.0` не поставлен, поэтому K5.4 и
зелёный `upgrade verify --release` ещё не записаны. Это порядок выпуска
регламента версий: тег ставится на tip `main` после merge, доказательства
добавляются docs-коммитом. Критерий K5.4 не переносится; выпуск входит в
этот тикет по решению 9 спеки. После merge тег поставлен, гейт зелёный:
зацепки о теге сняты. Три необязательных замечания исправлены в проходе.
Якорь перечисления через `;` добавлен в `tests/test_operator_text_rule.py`.
Якорь «Строка через запятую — дефект» добавлен в
`tests/test_skill_init.py`. Проверки MINOR и сообщение о разметке в
`tests/test_utr_release.py` переписаны. Обязательных находок после правки
не осталось.
