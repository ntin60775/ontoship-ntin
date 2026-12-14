---
node_type: index
title: Ops
service: _platform
status: active
updated: 2026-12-15
links:
  part_of: [../README.md]
  relates_to: [../plans/README.md, ../../tickets/README.md]
---

# Ops

Дом операционных runbook'ов: документов `node_type: runbook` — процедура
непрерывности, которую выполняет оператор.

Файла состояния сессии здесь нет и не будет: состояние выводится из файлов.
Что в работе — план с `unit: open`; что дальше — минимальный тикет без
строки `Статус:`, все `Блокеры:` которого влиты; где стоим — последняя
запись гейта и последний влитый тикет. Правила ведения — `tickets/README.md`.

- [migration-dry-contract.md](migration-dry-contract.md) — миграция KB
  потребителя на жанр dry-contract: история, установка, вычистка
  закрытых спек, трассировка, `--check`, акт; исполнитель — скилл
  `migrate`.
- [upgrade.md](upgrade.md) — вход оператора в обновление движком
  `upgrade`: запуск, ask и бриф; ссылка на регламент версий.
- [registry-migration.md](registry-migration.md) — перенос реестра ролей
  из проекта в раскладку DSH: экспорт, засев по матрице продюсера,
  `roles_check`, снятие реестра актом деплоя и откат.

Новый runbook добавляй строкой в этот индекс.
