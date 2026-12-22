# Тикет 04 — Живая проба, полный контур и выпуск

Блокеры: 03.

Зачем: собрать доказательства всего юнита, проверить полный контур и
выпустить изменённую поставляемую поверхность записью MINOR. Тег и
отправка идут по регламенту версий.

## Демо-путь

Сводная живая проба проходит все сценарии тикетов 01–03. Полный
`python3 -m pytest tests/ -q` и `python3 skills/kb-search/gitmark.py lint
--strict` зелёные. В `upgrade/ledger.yaml` стоит запись MINOR с `packages:
[]` и непустой причиной. Гейт `upgrade verify --release` зелёный.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К4.1 | Г7 | `tickets/post-merge-review/04-evidence/live-probe.md` | `probe tickets/post-merge-review/04-evidence/live-probe.md` | Сводная проба во временном git-репозитории показывает зелёный и красный шаг, откат с защитой, ссылки и чтение диффа после сноса, чистку после `unit: done` и прежний порядок без объявления; поведение агента отнесено к контрактным тестам и названным пробелом; команды и вывод записаны |
| К4.2 | Г8 | `tickets/post-merge-review/04-evidence/contour.log` | `probe tickets/post-merge-review/04-evidence/contour.log` | Полный pytest и линт базы знаний зелёные; лог с командами и выводом записан |
| К4.3 | Г8 | `tickets/post-merge-review/04-evidence/release.log` | `pytest tests/test_post_merge_release.py::test_release_record_minor_no_packages` | В `upgrade/ledger.yaml` есть запись MINOR с пустым `packages` и непустой причиной; тест и мутация на пакет в записи зелёные; вывод в логе |
| К4.4 | Г8 | `tickets/post-merge-review/04-evidence/release-gate.log` | `probe tickets/post-merge-review/04-evidence/release-gate.log` | Тег записи стоит на tip целевой ветки после слияния тикета; `upgrade verify --release` зелёный; вывод команды записан |

## Что не входит

Массовая миграция потребителей и 1C-DSH. Тег и push — отдельный шаг
оператора по регламенту версий.

## Разбор расхождений

не было
