---
node_type: index
title: Справочники
service: _platform
status: active
updated: 2026-12-25
tags: [reference]
links:
  part_of: [../README.md]
  relates_to: [harnesses.md, dsh-session-probe.md, review-roles.md, flow-roles.md, sources.md, testing.md, text-style.md, baseline-standards.md, pack-contract.md, model-comparison.md, spec-kit-comparison.md, versioning.md, ../decisions/ontoship-core.md]
---

# Справочники

- [sources.md](sources.md) — три источника основной идеи, что было взято и что
  оставлено.
- [testing.md](testing.md) — spec-, инвариантные и target-тесты; артефакт
  доказательства и разбор расхождений; доказательство ESEM 2026, планка
  качества и агентный цикл.
- [harnesses.md](harnesses.md) — DSH — единственный харнесс: project-local
  корень `.agents/skills` (установщик), хост-плагин `dsh-ontoship`,
  ранги, `AGENTS.md`, панель, онто-док и проекции; доказательства из
  исходников.
- [dsh-session-probe.md](dsh-session-probe.md) — ведение сессий DSH через
  API без GUI: изолированный хост (копия DSH_HOME), авторизация
  launch-токен/cookie, unary-методы и ответ на ask. Legacy-режим ask идёт
  через WS-мост `$events/result`, timed — через unary answer. Документ
  описывает чтение хода и дизайн пробы (distribution-only чекаут, поколения,
  уборка). Код драйвера — evidence deliver/03.
- [review-roles.md](review-roles.md) — контракты ревью-ролей базового набора,
  вход и выход роли, регламент паков контуров.
- [flow-roles.md](flow-roles.md) — роли потока `architect` и `ui-tester`:
  вход, выход, остановки, границы полномочий и протокол UI-прохода.
- [pack-contract.md](pack-contract.md) — контракт паков стандартов API v1:
  манифест, стандарты, чек-листы ролей, гейты как данные; проектный
  носитель, валидация и исполнение гейтов ядром.
- [text-style.md](text-style.md) — канон текстов: скиллы, правила, справочники,
  сообщения гейтов.
- [baseline-standards.md](baseline-standards.md) — базовые стандарты инженерии
  и стека из знаний модели; нижний приоритет норм, утверждён оператором.
- [model-comparison.md](model-comparison.md) — сравнение моделей на одной
  задаче (SemVer-пакет, 92 скрытые проверки): качество, токены и время;
  qwen4-max против qwen3.8-max и glm-5.4.
- [spec-kit-comparison.md](spec-kit-comparison.md) — сравнительное
  исследование Spec Kit и OntoShip на задаче cli-utf8: миграция,
  реализация, независимая панель, токены и ограничения.
- [versioning.md](versioning.md) — регламент версий: SemVer и его смысл для
  метода, единица версии — юнит, реестр версий и гейт выпуска.
