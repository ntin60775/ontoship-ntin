# reviewer-kb — ревью KB-носителей критик-канона

Вход: `git diff 14fd5b0..HEAD` — docs/decisions/ontoship-core.md,
docs/reference/harnesses.md, skills/ship/references/method-phases.md,
skills/critic/SKILL.md, skills/to-tickets/SKILL.md; индексы папок,
frontmatter. Ревью по артефактам, не по ходу исполнения.

## Вердикт

P1 нет. Два P2 в формулировках нормы `critic/SKILL.md` (размытый фильтр
корпуса и вес WARN-инвариантов), четыре P3. Канон, зеркало и DSH-блок
врут нуль: паритет байт-в-байт, факты сверены с файлами, гейт зелёный.
Правки P2 — точечные строки в скилле, структура носителей не меняется.

## Проверено

- `python3 skills/kb-search/gitmark.py lint --strict` → «✓ чисто
  (65 файлов)», exit 0. Корпус: 43 docs + 20 skills + vendor + README.
- Сироты: новых документов KB нет (`git diff --name-status` — только M);
  изменённые связаны из индексов своих папок: docs/README.md:18,
  docs/README.md:28, docs/decisions/README.md:17,
  docs/reference/README.md:19, docs/plans/README.md:18.
- Frontmatter: ontoship-core.md `updated: 2026-11-30 → 2026-12-01`;
  harnesses.md `updated: 2026-12-01` (уже верен на базе); node_type,
  service, status — в словарях, ссылки разрешаются (I1–I10, lint).
  `method-phases.md` — вне несущих папок, frontmatter не требуется.
- Паритет клаузы: канон §«Три фазы» ↔ зеркало method-phases — блок из
  5 строк идентичен побайтно; сторож `test_critic_invariant_priority_clause`
  + мутационный охранник. `pytest tests/test_canon_sync.py
  test_skill_critic.py test_kb_flow.py test_skill_to_tickets.py` → 340
  passed; полный контур → 991 passed (совпадает с 03-evidence/contour.log).
- Факты новой прозы: онтология I1–I6, I8–I10, I7 вне ядра
  (docs/ontology.md:94, 98–106, 115) ✓; `invariant:`-маркеры в тестах
  (29 файлов) ✓; `unit: done` — 27 спек, `unit: open` — 1 (critic-canon)
  ✓; две формы живой ревизии подтверждены файлами: «Заменено»
  (entry-and-continuity.md:15, evidence-verification.md:15,
  formal-convergence.md:16) и датированные приписки
  (standards-autoship.md:38–41) ✓.
- Состояния юнита: `docs/plans/critic-canon.md:6` = `unit: open`,
  03-evidence/closure.txt «Статус: черновик закрытия», `unit: done` не
  проставлен исполнителем — расхождения нет.
- harnesses DSH-блок: `[agents.critic]` и пул `[validation]` из 3
  маршрутов лежат в `.agents/config.toml:22, 32`; spawn-форма
  (`subagent`, не `subagent_fork`) и порядок «первый проход до членов»
  совпадают с `skills/critic/SKILL.md` и пином `test_dsh_first_pass_block`;
  zcode-снятие и Qoder-пробел не тронуты — блок не врёт о способе запуска.
- Язык: русская проза, машинные литералы (`subagent`, `[agents.critic]`,
  `list_subagent_models`, `unit: done`, `invariant:`) не переведены;
  добавленные строки ≤ 80, NBSP нет, «вы»-форм нет, дат и хроники в
  нормах нет.

## Находки

- P2 `skills/critic/SKILL.md:42` — «пометка вытеснения» без определения;
  формальный маркер — `supersedes` + `deprecated`/`archived`
  (docs/ontology.md:85, 103), а «Заменено» назван формой ревизии (:62).
  Счёт по корпусу расплывается: 00-probe-report.md «две исключены»,
  00-consilium/chairman.md «ровно три».
- P2 `skills/critic/SKILL.md:40` — весь набор I1–I6/I8–I10 в корпусе при
  «нарушение — P1 по определению», тогда как I3/I5/I6 — WARN-гигиена
  (docs/ontology.md:100, 102, 103; преамбула :94). Наследуется
  canon `docs/decisions/ontoship-core.md:144`.
- P3 `skills/critic/SKILL.md:3` — description и whenToUse говорят только
  про консилиум; обязательный первый проход — носитель гейта — в
  каталоге скиллов не назван (то же `skills/README.md:35`).
- P3 `skills/critic/SKILL.md:29` — порядок «до членов» повторён трижды
  в шести строках (:29, :31, :33) против «одно правило — один текст».
- P3 `skills/critic/SKILL.md:33` — сырой отчёт первого прохода в
  `00-consilium/`, хотя консилиум ещё не запускался; путь живой пробой не
  пройден (её артефакты — `03-evidence/seed-pass.md`, `clean-pass.md`).
- P3 `skills/critic/SKILL.md:47` — локатор `docs/reference/critic-corpus.md`
  в ядре не существует и не назван в `docs/reference/README.md`; как
  опция это законно (canon:57), но норма не говорит, что в ядре его нет.

## Исход

Находки — зацепки, не цикл сходимости; триаж основной сессии. P2 —
правка формулировок корпуса в `critic/SKILL.md` (и зеркально якорей
тестов); P3 — по усмотрению оператора.
