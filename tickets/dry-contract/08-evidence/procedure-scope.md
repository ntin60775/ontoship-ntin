# Скоуп, однократность, грязное дерево и шов issues/ (К8.5)

Спека: [dry-contract.md](../../../docs/plans/dry-contract.md), Г8; тикет 08,
критерий К8.5. Ожидание: контракт называет скоуп `unit: done`,
однократность по акту и остановку на грязном дереве. Вход тикета 09 —
названный пробел: `init` создаёт `issues/README.md`, но
`gitmark.scope.json` потребителя не правит, файлы трекера попадают в
KB-корпус; миграция обязана добавить `exclude_prefixes` `issues/` и
пересобрать индекс.

## Скоуп `unit: done`

Носитель — `skills/migrate/SKILL.md`:

- инвариант 1 (`:44`): «Один потребитель за прогон. Однократность — по
  акту: запись `action: migration dry-contract` в `deploy_log`…»;
- инвариант 4 (`:55`): «Скоуп вычистки — закрытые спеки (`unit: done`);
  открытые (`unit: open`) не трогаются. Вытесненные и архивные не
  переписываются…»;
- шаг 4.1: корпус = `unit: done` минус `archived|deprecated` минус
  вытесненные; вытесненные получают Г-ID, текст не переписывается.

Runbook (`docs/ops/migration-dry-contract.md`): «Открытые юниты (`unit:
open`) под идущими тикетами не трогаются; вытесненные и архивные спеки не
переписываются» (`:37–38`), корпус — шаг 3 (`:86–91`).

Проба: 28 закрытых учтены как 26 вычищенных + 2 сохранённых
(`entry-and-continuity` — вытеснена, `review-slices` — `archived` +
`Superseded`); открытая `dry-contract.md` от `BASE0` не изменилась
(`git diff d32e072..HEAD -- docs/plans/dry-contract.md` пуст).
[Отчёт](migration-probe.md), раздел 2.

## Однократность по акту

- Инвариант 1 и шаг 1 контракта: `jq`-проверка `deploy_log` на запись
  `migration dry-contract` для потребителя; ноль — прогон, больше нуля —
  остановка «уже мигрирован».
- Шаг 8: акт `action: migration dry-contract` — «единственный маркер
  однократности; второго реестра нет» (`SKILL.md:104`); runbook (`:162`):
  «Акт — маркер однократности: он же закрывает повторный прогон».

Проба: акт записан один раз (`result: ok`, `consumer:
dry-contract-probe`, `to: v0.8.0-190-g7dc8977`), повторная проверка
однократности — 1 ([11-act.log](probe/11-act.log),
[registry-final.json](probe/registry-final.json)).

## Грязное дерево — стоп

- Инвариант 3 (`SKILL.md:53`): «Грязное дерево потребителя — стоп и
  вопрос оператору: миграция не прячет и не коммитит чужие правки».
- Шаг 0: `git status --porcelain` — пусто, иначе стоп; runbook (`:51`):
  «Грязное дерево потребителя — стоп и вопрос оператору».

Проба: preflight — `status-lines: 0`, дерево чистое
([00-preflight.log](probe/00-preflight.log)); коммиты миграции — только
установка, нумерация, вычистка.

## Шов трекера: `issues/` вне KB-корпуса

Пробел тикета 09 закрыт процедурой: `init` создаёт `issues/README.md`, а
миграция гарантирует `issues/` в `exclude_prefixes` (как `tickets/`) и
пересобирает индекс (`SKILL.md:143–156`):

```sh
jq '(.exclude_prefixes // []) as $p
    | .exclude_prefixes = ($p + (["issues/"] - $p))' gitmark.scope.json
python3 .agents/skills/kb-search/gitmark.py index
```

Runbook, шаг 2: «`issues/` должен быть исключён из KB-корпуса, как
`tickets/`… пересобирает индекс».

Проба: `gitmark.scope.json` — `{"exclude_prefixes":["tickets/","issues/"]}`;
`stat.scope` — `{"excluded_files":322,"prefix_count":2}`; `lint` —
`scope: 326 файлов исключено по 2 префиксам`; `issues/` в счёте;
`git ls-files issues` — 5 файлов (`README.md` + 4 локальных ишью), в
корпус не попали. Логи: [05-scope.log](probe/05-scope.log),
[lint.log](lint.log), [index.log](index.log).

## Offline и sync-пробел

Инвариант 6 (`SKILL.md:63`): remote не предполагается, ишью локальные
(`issues/`), платформа не нужна; `origin` нет — `sync-gap: N коммитов не
отправлено`, PR/CI «недоступны (origin нет)».

Проба: `origin` в копии нет; 3 коммита не отправлены; PR/CI недоступны;
ишью — локальные файлы `issues/01…04` (в корпус не входят). Это факт
отчёта, не дефект прогона.

## Итог

Все три точки К8.5 названы в контракте и проверены живой пробой; пробел
тикета 09 (`issues/` в корпусе) закрыт: префикс добавлен, индекс
пересобран, `issues/` в счёте исключений.