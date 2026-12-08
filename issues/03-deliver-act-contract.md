# Ишью 03 — Контракт акта deliver: from без прежней записи, followup на свежей поставке

Статус: closed
Метки: —
Источник: GitHub #3
Проекция: https://github.com/ntin60775/ontoship-ntin/issues/3

Источник: проба deliver/03 (наблюдения evidence, leads). Контракт акта не описывал краевые случаи, сессии расходились: S3 вывела from из факта baseline при отсутствии прежней записи consumers; S1 писала followup «свежая сессия потребителя» на свежем rollout, S4 — нет (буквальное чтение «после обновления»).

Правка (коммит b12e4d0): skills/deliver/SKILL.md «Контракт акта» — from только из прежней записи consumers, без записи опускается (версия baseline — в note потребителя); followup пишется после свежей поставки и после обновления. Ревизия спеки docs/plans/deliver.md той же клаузой, пины CONTRACT_NEEDLES дополнены. Description не менялся — проба маршрутизации deliver/03 действительна. Набор 805 passed. Локальный ишью: tickets/norm-fixes/02-act-contract-edges.md.
