# 05 — Регламент переноса, проверенный на двух проектах

Блокеры: 04.
Статус: влит 2026-12-10

Зачем: снятие реестра из проекта — разовый акт деплоя, который будет
повторять другой агент в одиннадцати проектах. Ему нужен регламент с
порядком «экспорт → засев → `roles_check` → удаление» и откатом, а не
устная договорённость. Сам перенос парка — вне этого юнита.

## Демо-путь

Открыть `docs/ops/registry-migration.md` — шаги, проверки и откат; затем
отчёт `tickets/delegation-presets/05-evidence/` с двумя прогонами: этот
проект (реестр уже снят тикетом 04; проверка идемпотентности) и
`/home/prog7/home/dev/work/erp-demo` (полный цикл со снятием файла).

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К5.1 | Г11 | `tickets/delegation-presets/05-evidence/regulation-review.md` | `probe tickets/delegation-presets/05-evidence/regulation-review.md` | регламент несёт порядок «экспорт → засев → `roles_check` → удаление», примат матрицы продюсера, откат предыдущей версией файла раскладки и перезагрузкой профиля; ручных правок маршрутов нет |
| К5.2 | Г11 | `tickets/delegation-presets/05-evidence/ontoship.md` | `probe tickets/delegation-presets/05-evidence/ontoship.md` | на этом проекте реестра нет, `roles_check` без пробелов; повторный прогон по регламенту ничего не меняет (идемпотентность) |
| К5.3 | Г11 | `tickets/delegation-presets/05-evidence/erp-demo.md` | `probe tickets/delegation-presets/05-evidence/erp-demo.md` | полный цикл: раскладка засеяна по матрице продюсера, расхождения сняты, `roles_check` в проекте без пробелов, `.agents/config.toml` снят актом деплоя; роль пака заведена вручную по «Ограничениям» |
| К5.4 | Г11 | `tickets/delegation-presets/05-evidence/erp-demo-rollback.md` | `probe tickets/delegation-presets/05-evidence/erp-demo-rollback.md` | откат именованной копией файла раскладки из акта и перезагрузкой профиля испытан и возвращает рабочее состояние; каждый шаг назван с выводом команды |
| К5.5 | Г10 | `tickets/delegation-presets/05-evidence/full-suite.log` | `probe tickets/delegation-presets/05-evidence/full-suite.log` | `python3 -m pytest -q` зелёный |

## Что не входит

Прогон по одиннадцати проектам парка — вне юнита, другой агент по этому
регламенту. Учёт баланса, автоматическое переключение раскладок,
проектные переопределения маршрутов.
