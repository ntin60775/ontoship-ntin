# Тикет 04 — Живая проба, полный контур и выпуск

Блокеры: 03.
Статус: влит 2026-12-23.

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

- Тест выпуска на базовом коммите `3c84ad9` красный: записи `v3.5.0` нет.
  Тест зелёный после записи в реестр; мутация `packages` краснит.
- Гейт `upgrade verify --release` до тега красный: поставляемая поверхность
  изменена после тега `v3.4.0`, записи версии выше нет. После merge тикета
  тег `v3.5.0` ставится на tip main; гейт зелёный, вывод —
  `04-evidence/release-gate.log` следующим docs-коммитом.
- К4.4 проверяет тег после merge; раздел «Что не входит» называет тег и push
  шагом регламента версий. По команде оператора выпуск выполнен в этом
  проходе: коммит записи → тег → `upgrade verify --release` → push.

## Панель

Панель: reviewer-spec → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-tests → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-code → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-kb → пропуск: пустая область (документов KB в срезе нет).

Обязательные замечания панели закрываются порядком выпуска: до merge тега
нет, поэтому `release-gate.log` и тег добавляются после merge в этом же
проходе. Необязательные замечания исправлены: неиспользуемая константа
теста убрана, повтор пробела в живой пробе убран. Отчёт панели —
`04-evidence/panel-report.md`.

## Проверки

- `python3 -m pytest tests/test_post_merge_release.py::test_release_record_minor_no_packages -q` — 1 passed.
- `python3 -m pytest tests/ -q` — 1276 passed, `04-evidence/contour.log`.
- `python3 skills/kb-search/gitmark.py index`, `lint --strict` — чисто,
  `04-evidence/contour.log`.
- Краснота теста выпуска на базовом коммите `3c84ad9` — 1 failed,
  `04-evidence/base-red.log`.
- Сводная живая проба — `04-evidence/live-probe.md`: зелёный и красный шаг,
  откат с защитой, ссылки и дифф после сноса, чистка после `unit: done`,
  прежний порядок без объявления.
- Доказательства К4.1–К4.4 — `04-evidence/live-probe.md`,
  `04-evidence/contour.log`, `04-evidence/release.log`,
  `04-evidence/release-gate.log`.
- Механические гейты паков — паков нет (`.agents/packs` отсутствует),
  названный пробел.
- `sync`: main и тег v3.5.0 отправлены в origin.

## Выпуск

- Версия — MINOR `v3.5.0`: новая поставляемая поверхность без обязательного
  перехода потребителей. Запись в `upgrade/ledger.yaml` с `packages: []`.
- Тег `v3.5.0` аннотированный, стоит на tip main `a1b973e`; локальный и
  удалённый SHA совпадают, ветка main отправлена.
- Гейт `upgrade verify --release` зелёный: `verify: ok`,
  `04-evidence/release-gate.log`.
- Проба с дерева тега: клон тега, `install.sh --copy` и `--check: ok`,
  полный pytest 1276 passed, линт KB чист — `04-evidence/tag-probe.log`.
- Тег не переносился; временное дерево пробы и worktree тикета снесены.

## Метрики

Метрики: осмотров — 0, поправок — 0, перезапусков воркера — 0, доработок — 1, запусков ролей — 3. Пойманных отклонений нет.
