# Т6 — живые пробы: init и три спавна ролей

Блокеры: 01, 04.
Статус: open.

Зачем: покрытие девяти ролей и живость новых ролей доказываются только
живьём: `roles_check` показывает набор, но не проверяет каталог, а
`init` исполняют агентные сессии, не тесты.

## Демо-путь

Сессия с плагином в профиле `web` прогоняет `init` в temp-проекте:
шаг 4 печатает девять ролей и `gaps: none`. В пачке стартуют три
`spawn_role` — `worker`, `mechanic`, `scout`; журнал получает три строки
с маршрутами `cash`, `cash`, `q38`.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К6.1 | Г6 | `tickets/delegation-roles/06-evidence/init.log` | `probe tickets/delegation-roles/06-evidence/init.log` | шаг 4 `init` в temp-проекте печатает девять ролей и `gaps: none`; отчёт шага 7 сохранён в папку юнита |
| К6.2 | Г6 | `tickets/delegation-roles/06-evidence/init-gap.log` | `probe tickets/delegation-roles/06-evidence/init-gap.log` | файл без роли `mechanic` даёт отказ шага 4.2 самого `init` с именем роли; `ROLES_GAPS` в этом сценарии не выдаётся |
| К6.3 | Г7 | `tickets/delegation-roles/06-evidence/routes.log` | `probe tickets/delegation-roles/06-evidence/routes.log` | журнал `~/.dsh/ontoship/routes.log` до и после: три новые строки — `role=worker, route=cash`, `role=mechanic, route=cash`, `role=scout, route=q38` |
| К6.4 | Г7 | `tickets/delegation-roles/06-evidence/spend.log` | `probe tickets/delegation-roles/06-evidence/spend.log` | цена трёх проб названа из отчёта расхода сессии (не из журнала) и не больше 0,10 USD |

## Что не входит

Прогон по парку проектов; платные прогоны сверх трёх детей.