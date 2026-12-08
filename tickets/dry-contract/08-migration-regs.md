# Тикет 08 — регламенты миграции парка + проба на /tmp-копии

Блокеры: 07, 09 (механизм завершён, локальный трекер ишью Г9).
Спека: docs/plans/dry-contract.md, пункт «Готово» Г8.

Обозначения: Г<n> — пункт «Готово» спеки; К<n>.<m> — критерий приёмки.

## Демо-путь

Отдельный агент без автора гоняет полную миграцию на /tmp-копии этого
репо: обновление установки, вычистка 28 спек новым механизмом,
перетрассировка, акт — без вопросов к автору. Регламент самодостаточен.
Показать: отчёт пробы + runbook + install --check на erp-demo.

## Скоуп

- docs/ops/migration-dry-contract.md (node_type: runbook, первый в ops;
  строка в docs/ops/README.md) + отдельная команда/скилл миграции со
  своим контрактом. deliver НЕ трогается (install-only; контракты
  deliver.md/continue-removal.md целы).
- Процедура: фиксация истории в git потребителя до вычистки → обновление
  установки OntoShip → вычистка спек потребителя новым механизмом
  (Г1–Г7) → перетрассировка тестов → --check состояния → канал → акт.
- Скоуп процедуры: закрытые спеки (unit: done); открытые под идущими
  тикетами не трогаются. Однократность по акту/реестру. Грязное дерево —
  стоп и вопрос оператору. Мутация потребителя — с подтверждения.
- Проба: отдельный агент, /tmp-копия этого репо (все 28 спек с реальной
  хроникой), полная процедура включая мутацию, изолированно, без вопросов
  к автору; отчёт tickets/dry-contract/00-migration-probe.md. erp-demo —
  install --check read-only (не мутирует).

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К8.1 | Г8 | tickets/dry-contract/08-evidence/runbook-lint.md | probe tickets/dry-contract/08-evidence/runbook-lint.md | runbook node_type runbook, индекс связан, lint чист |
| К8.2 | Г8 | tickets/dry-contract/08-evidence/deliver-untouched.md | probe tickets/dry-contract/08-evidence/deliver-untouched.md | deliver install-only не тронут, миграция отдельная процедура |
| К8.3 | Г8 | tickets/dry-contract/08-evidence/migration-probe.md | probe tickets/dry-contract/08-evidence/migration-probe.md | процедура исполнена без вопросов к автору, 28 спек вычищены, акт |
| К8.4 | Г8 | tickets/dry-contract/08-evidence/erp-demo-check.md | probe tickets/dry-contract/08-evidence/erp-demo-check.md | --check read-only, потребитель не мутирован |
| К8.5 | Г8 | tickets/dry-contract/08-evidence/procedure-scope.md | probe tickets/dry-contract/08-evidence/procedure-scope.md | скоуп unit: done, однократность по акту, грязное дерево — стоп названы |
## Доказательства

| критерий | артефакт | итог |
|---|---|---|
| К8.1 | [08-evidence/runbook-lint.md](08-evidence/runbook-lint.md) | `node_type: runbook`, строка в индексе ops, `lint --strict` чист (I1–I4, I10) |
| К8.2 | [08-evidence/deliver-untouched.md](08-evidence/deliver-untouched.md) | diff по `skills/deliver`, `docs/plans/deliver.md`, `docs/plans/continue-removal.md` пуст; миграция — отдельный бандл `migrate` + runbook |
| К8.3 | [08-evidence/migration-probe.md](08-evidence/migration-probe.md) | прогон 2: 28 закрытых = 26 вычищено + 2 сохранены, открытая не тронута; assertion-diff 962/0, скан 0, pytest 1009 passed, акт `result: ok`, вопросов к автору 0 |
| К8.4 | [08-evidence/erp-demo-check.md](08-evidence/erp-demo-check.md) | `--check` read-only: снимок 127497 файлов до/после совпал, HEAD и `git status` те же |
| К8.5 | [08-evidence/procedure-scope.md](08-evidence/procedure-scope.md) | `unit: done`/открытые не трогаются, однократность по акту, грязное дерево — стоп; `issues/` в `exclude_prefixes`, индекс пересобран |

Полный набор — [08-evidence/pytest.log](08-evidence/pytest.log) (1066 passed);
`gitmark.py lint --strict` продюсера — [08-evidence/lint.log](08-evidence/lint.log)
(0 ERR); WARN I8 — в копии потребителя после обновления ядра:
[08-evidence/probe/lint.log](08-evidence/probe/lint.log), назван и не чинился;
индекс — [08-evidence/index.log](08-evidence/index.log).

## Разбор расхождений

- **Проба: два прогона.** Прогон 1 остановлен с тремя вопросами к автору
  (живой корпус `tickets/**` в воротах адресов, неразборчивый рецепт акта,
  снятие целых пунктов «Готово»); регламент исправлен, прогон 2 на свежей
  копии прошёл без вопросов. Отчёт прогона 1 сохранён —
  [08-evidence/probe-run1/report.md](08-evidence/probe-run1/report.md).
- **Правка по ходу прогона 2.** Первый проход чистки снял девять
  пунктов-критериев слишком широко; правило сужено (коммит `7dc8977`:
  снятие — только по предикату процессного состояния и без проверяемого
  результата), пункты возвращены, assertion-diff и скан пересняты. Это
  названная итерация регламента, а не скрытая правка; в отчёте — раздел
  «Как шла проба».
- **«28 спек вычищены» против 26+2.** Спека Г8 называет 28 закрытых спек;
  из них две вытеснены (`entry-and-continuity` — контракт исполнен и
  заменён; `review-slices` — `archived` + `Superseded`) и по правилу Г7 не
  переписываются, но получают Г-ID. Итог: 26 вычищено, 2 сохранены, 1
  открытая не тронута — все 28 учтены.
- **Один пункт разошёлся с чисткой этого репо.** В копии пробы осталось 192
  пункта «Готово» против 191 в вычищенном репо: один процессный пункт
  (`review-output`), снятый в репо решением оператора, проба сохранила как
  критерий (нулевой скан его не ловит). Разница консервативна: потерь нет,
  пункт назван.
- **Адрес отчёта пробы.** Спека Г8 называет
  `tickets/dry-contract/00-migration-probe.md`, тикет К8.3 —
  `08-evidence/migration-probe.md`; полный текст один — в
  `08-evidence/`, второй адрес — ссылка, расхождение названо в обоих
  файлах.
- **erp-demo `--check` красный.** Восемь drifted-бандлов и отсутствующий
  `migrate` — состояние старой copy-раскладки потребителя, не мутация;
  прогон read-only, снимок дерева до/после совпал. Обновление живого
  потребителя вне скоупа тикета (решение 7 спеки).
- **Смена версии продюсера в ходе прогона.** Установка копии сделана с
  `a1cefb2`, после правки регламента (`7dc8977`) копия `migrate` разошлась
  с источником; установка обновлена тем же каналом (copy), `check: ok`,
  акт — на `v0.8.0-190-g7dc8977`.
