# Тикет 02 — канон полной заменой + сохранность по маркерам

Блокеры: 01.
Спека: docs/plans/dry-contract.md, Г1 (канон), решение 9.
Статус: влит 2026-12-08

## Демо-путь

Новый канон на месте: описывает жанр (контрактная зона + зона записей),
очищен от хроники; зеркало method-phases в паритете; invariant-/spec:-
маркеры на разделы канона резолвятся и их утверждения сохранены. Показать:
test_canon_sync + assertion-diff канона + lint.

## Скоуп

- ontoship-core.md: полная замена новым текстом (решение 9) — без хроник
  внутри, без отсылок к старому канону, без бэкап-файлов; история в git.
- Имена разделов сохраняются (базис маркеров); жанр спеки описан.
- Зеркало skills/ship/references/method-phases.md правится тем же срезом
  (паритет test_canon_sync).
- Сохранность: утверждения под 85 invariant:/17 spec:-маркерами на канон
  сохраняются; assertion-diff канона по этим утверждениям; вне якорей
  test_canon_sync — сверка по маркерам.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К2.1 | Г1 | tickets/dry-contract/02-evidence/pytest-canon.log | pytest tests/test_canon_sync.py::test_canon_genre_and_mirror_parity | паритет канона/зеркала зелёный (на базе красный под новый жанр) |
| К2.2 | Г1 | tickets/dry-contract/02-evidence/canon-assertion-diff.md | probe tickets/dry-contract/02-evidence/canon-assertion-diff.md | утверждения под маркерами сохранены, имена разделов целы |
| К2.3 | Г1 | tickets/dry-contract/02-evidence/lint-traceability.md | probe tickets/dry-contract/02-evidence/lint-traceability.md | lint чист, маркеры на канон резолвятся |
| К2.4 | Г1 | tickets/dry-contract/02-evidence/canon-no-chronicle.md | probe tickets/dry-contract/02-evidence/canon-no-chronicle.md | нет датированных хроник/отсылок к старому/бэкапов |