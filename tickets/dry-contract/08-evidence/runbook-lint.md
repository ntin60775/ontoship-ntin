# runbook миграции: KB-гейт (К8.1)

Спека: [dry-contract.md](../../../docs/plans/dry-contract.md), Г8; тикет 08,
критерий К8.1. Ожидание: runbook с `node_type: runbook`, связан с индексом
папки, `lint` чист.

## Документ

`docs/ops/migration-dry-contract.md` — первый runbook в `docs/ops/` (до него
индекс папки честно писал, что готовых runbook'ов нет; строка «Готовых
runbook'ов сейчас нет» снята вместе с добавлением строки документа).

```
---
node_type: runbook
title: Миграция KB потребителя на dry-contract
service: _platform
status: active
updated: 2026-12-08
tags: [runbook, migration, dry-contract, spec, park, offline]
links:
  part_of: [README.md]
  relates_to:
    - ../plans/dry-contract.md
    - ../decisions/ontoship-core.md
    - ../reference/testing.md
    - ../../skills/migrate/SKILL.md
---
```

Строка индекса — `docs/ops/README.md:22`:

```
- [migration-dry-contract.md](migration-dry-contract.md) — миграция KB
  потребителя на жанр dry-contract: ...
```

## Прогон

```
$ python3 skills/kb-search/gitmark.py index
✓ index: 68 файлов · 571 чанков · 158 ссылок · trigram=on → .gitmark/index.db

$ python3 skills/kb-search/gitmark.py lint --strict
scope: 375 файлов исключено по 2 префиксам
✓ чисто  (68 файлов · —)          exit 0
```

`lint --strict` чист: I1 (node_type у несущего документа), I2 (словарь
типов), I3 (не сирота), I4 (все ссылки, включая `../../skills/migrate/
SKILL.md`, разрешаются), I10 (цепочка индексов: `docs/README.md` →
`docs/ops/README.md` → runbook) — без ERR и WARN.

```
$ python3 -m pytest tests/test_skill_migrate.py::test_runbook_is_a_linked_runbook -q
1 passed
```

Тест читает артефакт: `node_type`, `status`, `updated`, `part_of`, строку
индекса, отсутствие фразы «Готовых runbook'ов сейчас нет» и имя команды
`skills/migrate/SKILL.md` в теле. Полный набор — [pytest.log](pytest.log).