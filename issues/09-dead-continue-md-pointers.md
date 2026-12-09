# Ишью 09 — закрытые спеки зовут удалённый `docs/ops/continue.md`

Статус: closed
Метки: documentation
Источник: tickets/dry-contract/05-evidence/review-panel.md, tickets/dry-contract/06-evidence/review-panel.md
Проекция: —

## Проблема

`docs/ops/continue.md` удалён юнитом continue-removal (файл состояния
уходил из метода), но закрытые спеки держат его живым носителем: пишут
в него, читают из него, перечисляют его среди обновляемых файлов. Норма
без носителя: исполнитель будущего юнита ищет файл, которого нет.

## Инвентарь (коммит 00bed34)

Замер: `grep -rn 'docs/ops/continue.md' docs/`; юниты удаления
(continue-removal, entry-and-continuity) не считаются.

Живые указатели — 11 строк в 7 спеках:

- `deliver.md:228` — запись шага в `docs/ops/continue.md`;
- `dsh-adaptation.md:226,241` — куда писать прогон и какой файл обновлять;
- `evidence-verification.md:101,108` — «текст стартового промпта» и
  «стартовый промпт»;
- `harness-agnostic.md:99` — файл в списке носителей состояния;
- `workflow-skills.md:72` — файл в списке обновляемых файлов;
- `ship-isolation.md:60` — «плановое обновление в конце прогона»;
- `formal-convergence.md:55,122,137` — чек-лист фазовых переходов и
  состояние.

Вне живых:

- пометки вытеснения — законны: `understanding-check.md:48`,
  `critic-consilium.md:79` («runbook удалён юнитом continue-removal»);
- `onto-doc.md:86` — негативная проверка («строки индекса не зовут
  continue.md»), ссылается на удалённый путь как на пример;
- `review-slices.md:119` — архивная вытесненная спека, в вычистку не
  входит (Ограничения dry-contract).

Число «15 указателей» из отчёта юнита замером не подтвердилось;
фактический инвентарь — выше.

## Что сделать

- переписать утверждение на действующий носитель: состояние юнита —
  `tickets/<slug>/` и поле `unit:` спеки; либо снять утверждение как
  потерявшее носитель (правка закрытой спеки — решением оператора);
- пометки вытеснения сохранить, архивную `review-slices` не трогать;
- после правки — повторный `grep`: живых указателей ноль.

## Решение

11 живых указателей переписаны на действующий носитель:

- состояние юнита — поле `unit:` спеки и `tickets/<slug>/` (deliver Г8,
  formal-convergence Г8, harness-agnostic, workflow-skills, ship-isolation);
- чек-лист фазовых переходов — `skills/ship/references/method-phases.md`
  (formal-convergence, evidence-verification);
- правило стартового промпта — текст скиллов метода и их контрактные
  тесты (evidence-verification).

Пометки вытеснения (`understanding-check`, `critic-consilium`), негативная
проверка `onto-doc` и архивная `review-slices` не тронуты. Повторный
`grep -rn 'docs/ops/continue.md' docs/` живых указателей не находит.
