---
node_type: index
title: Документация — главный индекс
service: _platform
status: active
updated: 2026-11-12
links:
  relates_to: [../AGENTS.md, decisions/README.md, plans/README.md, ops/README.md, reference/README.md]
---

# Документация

База знаний ядра OntoShip. Она намеренно мала: канон, источники, из которых он вырос,
и решения, которые из них следуют. История процесса и строгий профиль живут в
репозитории `ontoship-zcode`, не здесь.

- [decisions/](decisions/README.md) — решения записи. Начни с
  [ontoship-core.md](decisions/ontoship-core.md), канона.
- [plans/](plans/README.md) — durable-контракты планов: строка на план, без
  статусов. Состояние юнита — поле `unit:` в самой спеке; где стоим,
  выводится из `unit:` и тикетов, а не из этого индекса.
- [ops/](ops/README.md) — операционные runbook'и: процедуры непрерывности,
  которые выполняет оператор. Состояния сессии среди них нет: где стоим,
  выводится из спек и тикетов.
- [reference/](reference/README.md) — сквозные справочники.
  [sources.md](reference/sources.md) — три источника и что из каждого взято;
  [testing.md](reference/testing.md) — spec-, инвариантные и target-тесты;
  [harnesses.md](reference/harnesses.md) — совместимость zcode, DSH и Qoder;
  панель, онто-док, цепочка и проекции на DSH-рельсах, ZCode-канал снят;
  [review-roles.md](reference/review-roles.md) — контракты ревью-ролей и регламент паков;
  [pack-contract.md](reference/pack-contract.md) — контракт паков стандартов,
  проектный носитель;
  [text-style.md](reference/text-style.md) — канон текстов: скиллы, правила,
  справочники, сообщения гейтов.
- [ontology.md](ontology.md) — словарь типов, frontmatter, типизированные ссылки и
  инварианты, которые проверяет lint; I2 читает его таблицу `node_type`.
