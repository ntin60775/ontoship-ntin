# Ревью-панель critic-canon — роль reviewer-code

Область: `git diff 14fd5b0..HEAD` — `skills/critic/SKILL.md`,
`skills/to-tickets/SKILL.md`, `skills/ship/references/method-phases.md`,
`tests/*.py`. Стандарты: канон, `docs/reference/text-style.md`,
`docs/reference/baseline-standards.md`.

## Вердикт

принять с находками

P1 нет; 1 P2, 3 P3.

## Находки

P2 skills/critic/SKILL.md:55 — клауза не в паритете с каноном, охраны нет
P3 tests/test_kb_flow.py:236 — порядок по первому «первый проход»: перенос детали пройдёт
P3 tests/test_skill_critic.py:476 — антихардкод-тест не ловит фиксированный диапазон I
P3 tests/test_skill_to_tickets.py:634 — count не используется, паттерн копирует _drop_phrase

## Основания

- P2: `docs/reference/text-style.md:64` требует дословного паритета якорей
  канон/скилл/справочник с охраной `tests/test_canon_sync.py`. Канон и
  зеркало несут клаузу дословно, скилл пересказывает её иначе: добавлены
  «уже работающие и стабильные», «к нему», «только» (`skills/critic/SKILL.md:27,55-56`
  против `docs/decisions/ontoship-core.md:142-145`). `METHOD_CARRIERS` скилл
  не включает, поэтому правка канона оставит скилл с устаревшей формулировкой;
  `test_canon_sync.INVARIANT_PRIORITY_ANCHORS` такой дрейф не поймает.
- P3: `test_dsh_first_pass_block` ищет первое вхождение «первый проход» —
  это вводная «Проекции — первый проход и консилиум», а не деталь запуска.
  Перенос детали после «три члена» тест проходит; проверено на копии
  DSH-блока.
- P3: `test_skill_hardcodes_no_corpus_content` читает утверждения
  онтологии, но не фиксированный диапазон `I1–I6/I8–I10` из
  `FIRST_PASS_PHRASES`; новый I11 пройдёт тест зелёным, а скилл его не
  прочитает — «растёт без правки скилла» не сторожится.
- P3: `_rephrase` не использует параметр `count` (все вызовы по умолчанию)
  и повторяет построение паттерна `_drop_phrase`; рядом уже `_drop_phrase`,
  `_body_mutated` и `_body_mutated_ci`.

## Проверено ревьюером

- `python3 -m pytest -q` → 991 passed, exit 0.
- `pytest tests/test_skill_critic.py tests/test_skill_to_tickets.py
  tests/test_canon_sync.py tests/test_kb_flow.py -q` → 340 passed.
- `python3 skills/kb-search/gitmark.py lint --strict` → чисто (65 файлов).
- `python3 skills/kb-search/gitmark.py index` → 65 файлов, 530 чанков,
  160 ссылок.
- Паритет литерала вердикта critic ↔ to-tickets — зелёный; хардкод
  маршрутов членов в скилле отсутствует; `gitmark.py` не тронут (stdlib).
- Дрейф якорей: из четырёх `INVARIANT_PRIORITY_ANCHORS` три отсутствуют в
  `skills/critic/SKILL.md` дословно; четвёртый совпадает.
