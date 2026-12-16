# Ишью 27 — Корпус: три старых контракта противоречат канону — приёмка, chain, порядок критика

Статус: open
Метки: documentation, critic
Источник: гейт проекций юнита orchestrator-role, первый проход, 2026-12-16; сырые отчёты `tickets/orchestrator-role/00-consilium/first-pass.md` и `first-pass-2.md`
Проекция: —

## Проблема

Гейт проекций спеки `docs/plans/orchestrator-role.md` нашёл три расхождения
между закрытыми спеками и каноном/текущей правдой. Наша спека следует
канону, но старые тексты читаются как действующий контракт и мешают
критику и исполнителю.

1. **Ask-приёмка против автоприёмки.** `docs/plans/review-config.md`
   («Ограничения», строка 122) и `docs/plans/ship-isolation.md`
   («Ограничения», строка 63) требуют отдельного вопроса оператору по
   каждому тикету. Канон `docs/decisions/ontoship-core.md` («Три фазы»,
   фаза ship) и `skills/ship/SKILL.md` («Автоприёмка»): зелёный контур —
   автоприёмка без ask, незакрытое или остановка — вопрос оператору.
   Фрагменты не помечены вытесненными.
2. **Chain как оркестратор ядра.** `docs/plans/standards-autoship.md`
   (Г7, Г11, Г15; решения 12, 13, 20) описывает бандл `chain`
   оркестратором ядра. `chain` выведен: `scripts/install.sh` — `SKILLS`
   без chain и `RETIRED_SKILLS=(chain migrate)`, `tests/test_pack_channel.py`
   — «chain выведен из ядра», каталога `skills/chain/` нет. Пометка
   «Заменено.» в `standards-autoship.md` снимает только решение 15.
3. **Порядок критика.** `docs/plans/review-config.md` Г5,
   `docs/plans/role-registry.md` Г5, `docs/plans/review-loose-ends.md` Г4,
   `docs/plans/evidence-verification.md` Г7/решение 7 ставят критика после
   приёмки нарезки или последнего тикета. Канон и `skills/critic/SKILL.md`,
   `docs/plans/critic-canon.md`, `docs/plans/critic-consilium.md`,
   `docs/plans/standards-autoship.md` Г5: критик — сразу после план-гейта,
   до нарезки.

## Что сделать

- Вычистить каждое из трёх мест: привести действующий текст закрытой
  спеки к канону/текущей правде либо пометить фрагмент вытесненным по
  правилам `critic` (полный/частичный съём) и назвать новый дом правила.
- После чистки ни один живой или закрытый контракт не требует
  ask-приёмку каждого тикета, не называет `chain` оркестратором ядра и не
  ставит критика после нарезки.
- Проверить сторожащие тесты и корпусные линты (`planformat check`,
  `gitmark lint --strict`), полный `pytest` — зелёный.
- Спека `docs/plans/orchestrator-role.md` и её гейт от чистки не зависят;
  если меняются её ссылки — учесть.
