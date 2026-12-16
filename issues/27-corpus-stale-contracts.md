# Ишью 27 — Корпус: четыре старых контракта противоречат канону — приёмка, chain, критик, маршрут роли

Статус: closed
Метки: documentation, critic
Источник: гейт проекций юнита orchestrator-role, первый проход и консилиум, 2026-12-16; сырые отчёты `tickets/orchestrator-role/00-consilium/first-pass.md`, `first-pass-2.md` и отчёты членов консилиума
Проекция: —

## Проблема

Гейт проекций спеки `docs/plans/orchestrator-role.md` нашёл четыре
расхождения между закрытыми спеками и каноном/текущей правдой. Наша спека
следует канону, но старые тексты читаются как действующий контракт и мешают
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
4. **Правило роли без маршрута.** `skills/ship/references/review-panel.md`
   «Сборка: ядро и паки» — роль без маршрута не запускается, её пропуск
   называется, правило одинаково для ролей ядра и паков. Тот же файл,
   «Запуск» — пробел останавливает проход и уходит вопросом оператору.
   `docs/reference/review-roles.md` — непокрытая роль — отказ
   `roles_check`, мёртвая пара — остановка и вопрос. Спека и новый скилл
   приняли строгую норму: любая ожидаемая роль без маршрута — стоп и
   вопрос оператору, без пропуска.

## Что сделать

- Вычистить каждое из четырёх мест: привести действующий текст закрытой
  спеки к канону/текущей правде либо пометить фрагмент вытесненным по
  правилам `critic` (полный/частичный съём) и назвать новый дом правила.
- После чистки ни один живой или закрытый контракт не требует
  ask-приёмку каждого тикета, не называет `chain` оркестратором ядра, не
  ставит критика после нарезки и не даёт противоречивых правил о роли без
  маршрута.
- Проверить сторожащие тесты и корпусные линты (`planformat check`,
  `gitmark lint --strict`), полный `pytest` — зелёный.
- Спека `docs/plans/orchestrator-role.md` и её гейт от чистки не зависят;
  если меняются её ссылки — учесть.

## Решение

- Ask-приёмка: `review-config` и `ship-isolation` приведены к автоприёмке
  на полном зелёном контуре; вопрос оператору — при незакрытом или
  остановке.
- `chain` выведен, Team нет: в `standards-autoship` сняты Г7, Г11, Г15 и
  решения 11, 12, 13, 19, 20; остальные `chain`/Team-фрагменты, включая
  `formal-convergence`, `continue-removal`, `workflow-skills`,
  `dsh-adaptation`, `deliver`, `dry-contract` и `dsh-session-probe`,
  переписаны.
- Порядок критика: `review-config`, `role-registry`, `review-loose-ends`,
  `evidence-verification`, `dsh-adaptation` и Контекст
  `standards-autoship` — критик сразу после план-гейта, до нарезки.
- Роль без маршрута: `ship`, `review-panel`, `review-roles`, `critic`,
  `delegation-roles` и `delegation-presets` — стоп и вопрос оператору, без
  пропуска; тесты-сторожа обновлены.

## Проверка

- `python3 -m pytest tests/ -q` — 1151 passed.
- `python3 .agents/skills/kb-search/gitmark.py lint --strict` — чисто,
  84 файла.
- `planformat check .` — 0 ошибок: проверено 36, исключено 3.
