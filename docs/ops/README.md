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
Что в работе — план с `unit: open`. Что дальше — минимальный тикет без
строки `Статус:`, все `Блокеры:` которого влиты. Где стоим — последняя
запись гейта и последний влитый тикет. Правила ведения — `tickets/README.md`.

Живой вход обновления один — [upgrade.md](upgrade.md). Две из трёх
записей ниже выведены: текст остаётся историей, процедура исполняется
пакетами движка.

- [upgrade.md](upgrade.md) — вход оператора в обновление движком
  `upgrade`: запуск, ask и бриф; ссылка на регламент версий.
- [migration-dry-contract.md](migration-dry-contract.md) — выведен:
  миграция KB потребителя на жанр dry-contract исполняется пакетом
  `kb-dry-contract`.
- [registry-migration.md](registry-migration.md) — выведен: перенос
  реестра ролей в раскладку DSH исполняется пакетом `roles-layout`.

Добавляйте новый runbook строкой в этот индекс.
