---
node_type: runbook
title: Продолжение разработки из этого репозитория
service: _platform
status: active
updated: 2026-11-20
tags: [runbook, start, handoff]
links:
  part_of: [README.md]
  relates_to:
    - ../plans/legacy-unit.md
    - ../plans/open-unit.md
    - ../../tickets/README.md
---

# Продолжение разработки

Канонический старт сессии. Карта состояний — этот файл: что открыто, что
влито, где доказательства.

## Где мы

**Юнит `legacy-unit` закрыт 2026-11-02.** Переход на новый жанр отложен:
хроника живёт здесь, спека — [legacy-unit](../plans/legacy-unit.md).

**Открыт юнит `open-unit`** (`unit: open`): см.
[open-unit](../plans/open-unit.md).

**Юнит `stale-unit` закрыт 2026-11-10.** Тикет
`tickets/stale-unit/01-stale-step.md` влит той же датой; файл плана и
тикет отстали от карты — это контроль переноса состояний.

## Влитые тикеты

- `tickets/legacy-unit/01-legacy-step.md` — Статус: влит 2026-11-02.
- `tickets/stale-unit/01-stale-step.md` — Статус: влит 2026-11-10.

## Факты окружения

- DSH: `~/.dsh`; проект живёт на этой машине.
