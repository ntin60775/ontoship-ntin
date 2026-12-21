# Тикет 05 — Аудит гейтов, выпуск и потребители

Блокеры: 04.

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
