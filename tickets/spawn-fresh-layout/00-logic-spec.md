# Логическая вычитка спеки spawn-fresh-layout

## Вход

- Спека: `docs/plans/spawn-fresh-layout.md`, черновик без `unit:` и с
  `status: draft` и `upgrade: package`.
- Режим: `logika` — ревью с правкой выявленных дефектов до план-гейта.
- База фактов: коммит `a7bb1ca` и рабочее дерево с новым черновиком.
- Маршрут и модель: корневая сессия `lead`, модель `k3.2-flash` (DeepSeek
  Harness). Делегирования на вычитку не было. Нарезки и гейта проекций ещё
  нет.
- Вход интервью: ишью 45 и предварительный проект
  `issues/45-spawn-role-fresh-layout/spec-draft.md`. Все шесть решений
  оператора уже записаны в ишью 45, открытого фронтира интервью нет.

## Сверка фактов

| утверждение | первоисточник | команда/вывод | коммит | вердикт |
|---|---|---|---|---|
| Юнит `specialist-roles-flow` закрыт, других открытых юнитов нет | `docs/plans/*.md` | `grep -n "^unit:" docs/plans/*.md` → у всех спек `unit: done` | `a7bb1ca` | верно |
| Последний тег и запись реестра — `v5.0.0` | git, `upgrade/ledger.yaml` | `git tag --sort=-creatordate \| head -5` → `v5.0.0` первым; `grep "version:" upgrade/ledger.yaml` → последняя `v5.0.0` | `a7bb1ca` | верно |
| `spawn_role` сейчас требует пачку и берёт `batch.state` | `plugins/dsh-ontoship/src/host.ts` | Строки 449–451: `refuseNotConfigured(loader.requireState())`, `batches.require(String(parent.session.id))`, `state: batch.state` | `a7bb1ca` | верно |
| `roles_check` вызывается с `loader.requireState()` | `plugins/dsh-ontoship/src/host.ts` | Строка 334: `checkRoles(loader.requireState(), profileName)` | `a7bb1ca` | верно |
| `loader.refresh()` вызывает `read()` и возвращает состояние, не бросая ошибку сам | `plugins/dsh-ontoship/src/loader.ts` | Строки 102–104: `refresh() { return this.read() }`; `read()` возвращает `notConfigured()` или `fail(...)` | `a7bb1ca` | верно |
| `requireConfiguredState` бросает `LAYOUTS_NOT_CONFIGURED` при отсутствии файла и `state.error` при битом файле | `plugins/dsh-ontoship/src/loader.ts` | Строки 47–51: `if (!state.configured) throw layoutsNotConfiguredError(...)`; `throw state.error` | `a7bb1ca` | верно |
| Коды отказов чтения — `LAYOUTS_UNREADABLE`, `LAYOUTS_YAML`, `LAYOUTS_INVALID` | `plugins/dsh-ontoship/src/loader.ts`, `src/schema.ts` | `loader.ts` строки 136, 143, 174; `schema.ts` строки 556, 579, 592 — все ошибки схемы имеют код `LAYOUTS_INVALID` | `a7bb1ca` | верно |
| Наблюдатель файла перечитывает с задержкой 50 мс | `plugins/dsh-ontoship/src/loader.ts` | Строка 117: `onChange(this.refresh())` внутри `setTimeout(..., 50)` | `a7bb1ca` | верно |
| Схема требует в пуле минимум два маршрута | `plugins/dsh-ontoship/src/schema.ts` | Строки 302–307: `if (pool.length < 2)` → `must list at least two routes` | `a7bb1ca` | верно |
| `resolveRole` принимает `state` и `poolRoute`, применяет двойника пика | `plugins/dsh-ontoship/src/resolve.ts` | Строки 28–31, 61, 77–82: `input.state`, `input.poolRoute`, `activePeakWindow` | `a7bb1ca` | верно |
| Счётчик пула сейчас инкрементируется после `startActivation` и до журнала | `plugins/dsh-ontoship/src/host.ts` | Строки 485–492: `commitPoolSlot()` сразу после `startActivation` и до `loader.journal.append` | `a7bb1ca` | верно |
| `Batch` хранит `state` и `cursor`; `peekPoolRoute` берёт `pool[cursor % pool.length]` | `plugins/dsh-ontoship/src/batch.ts` | Строки 16–45: `cursor = 0`, `pool[this.cursor % pool.length]`, `cursor += 1` | `a7bb1ca` | верно |
| Слова `batch` есть в `src/batch.ts`, `src/host.ts` и комментариях `src/resolve.ts` | `plugins/dsh-ontoship/src/` | `grep -rn -i batch plugins/dsh-ontoship/src/` → только эти три файла | `a7bb1ca` | верно |
| `panel-write.test.ts` тестирует закреплённую пачку через `BatchStore` | `plugins/dsh-ontoship/test/panel-write.test.ts` | Строки 22, 199–223: импорт `BatchStore` и тест `a panel write during an open batch does not change the pinned batch` | `a7bb1ca` | верно |
| `npm test` в плагине запускает `node test/run.ts` | `plugins/dsh-ontoship/package.json` | Строка 39: `"test": "node test/run.ts"` | `a7bb1ca` | верно |
| `spawn_batch_begin` в скиллах, живых справочниках и README плагина — ровно в перечисленных файлах | `skills/`, `docs/reference/`, `docs/ops/` | `grep -rln spawn_batch` → `init`, `deliver`, `orchestrator`, `ship`, `critic`, `onto-doc`, `review-panel.md`, `ontodoc-run.md`, `harnesses.md`, `ops/upgrade.md`, README плагина | `a7bb1ca` | верно |
| `spawn_batch_begin` в Python-тестах — ровно в шести тестовых файлах из Г5 | `tests/` | `grep -rln spawn_batch tests/` → шесть `.py` файлов из Г5 (остальное — `__pycache__`) | `a7bb1ca` | верно |
| `method-phases.md` и канон не содержат `spawn_batch` | `skills/ship/references/method-phases.md`, `docs/decisions/ontoship-core.md` | `grep` → пустой вывод; `docs/reference/method-phases.md` не существует | `a7bb1ca` | верно |
| `spawn_batch_begin` упоминается ровно в шести закрытых спеках, у всех `unit: done` | `docs/plans/` | `grep -rln spawn_batch_begin docs/plans/` → шесть спек из Г5; сверка с `grep "^unit:"` → все `unit: done` | `a7bb1ca` | верно |
| Порядок выпуска — коммит записи, локальный тег, `upgrade verify --release`, push | `docs/reference/versioning.md` | Строки 120–121 | `a7bb1ca` | верно |
| Образец пакета `criteria-class-runner` имеет `kind: migrate` и шаг `type: check` | `upgrade/packages/criteria-class-runner/manifest.yaml` | Чтение файла: `kind: migrate`, `steps: - type: check` | `a7bb1ca` | верно |
| Образец считает активными тикеты всех `*.md` открытых юнитов, включая `00-*.md` | `upgrade/packages/criteria-class-runner/apply.sh` | Цикл `for ticket in .../tickets/"$slug"/*.md` без фильтра имени | `a7bb1ca` | верно |
| Скилл `grilling` ставит `unit: open` после утверждения план-гейта | `skills/grilling/SKILL.md` | Раздел «Готовность и выход», пункт «Метка юнита» | `a7bb1ca` | верно |
| Черновик проходит `planformat check` и линт KB | `tools/planformat`, `gitmark.py` | `go run . check ../..` → «проверено 48, исключено 5», код 0; `lint --strict` → «✓ чисто» | рабочее дерево на `a7bb1ca` | верно |

## Находки и правки

Правки внесены в `docs/plans/spawn-fresh-layout.md` до план-гейта.

| № | Место | Ошибка (рус. + лат.) или дефект | Триаж и правка |
|---|---|---|---|
| 1 | Исходный проект, раздел «Контекст» и Г1–Г2 | Скрытая посылка (энтимема): формулировка допускала чтение, будто `loader.refresh()` сам бросает ошибку чтения или схемы. В коде `refresh()` возвращает `LayoutsState` с `ok: false`, а не бросает | Критичная (материальная истинность). Исправлено: Г1 прямо требует `requireConfiguredState` после `loader.refresh()`, «Контекст» перечисляет, какие функции бросают ошибку, Г2 называет точные коды `LAYOUTS_*` |
| 2 | Исходный проект, Г4 и доказательство | Несовпадение объёма нормы и объёма доказательства: норма про неизменность счётчика при отказе журнала отсутствовала, а после добавления нормы не отката в первом варианте правки сценарий журнала не входил в перечень тестов | Средняя. Исправлено: в доказательство Г4 добавлен сценарий неотката счётчика при отказе записи в журнал после успешного спавна |
| 3 | Исходный проект, Г6: проверка активных тикетов | Учетверение терминов (quaternio terminorum) и ложный стоп: «активные тикеты» по образцу `apply.sh` означают `tickets/<slug>/*.md`, куда входят `00-logic-spec.md` и `00-projection-report.md`. Цитаты снятых имён в отчётах гейтов сами вызовут отказ пакета | Критичная. Исправлено: Г6 сужает множество до `NN-*.md` с `NN` от `01` до `99`, исключает `00-*.md`, evidence и закрытые юниты; решение 9 и тесты стенда закрепляют это |
| 4 | Исходный проект, «Рамки» | Пробел контракта скилла `grilling`: не было подразделов «Архитектурные границы» и «Интерфейсные поверхности»; также пропущены `src/resolve.ts` (комментарий `batch's pool`) и перезапись описания `spawn_role` («open spawn batch») | Средняя. Исправлено: подразделы добавлены по канону, в группу 1 включён `src/resolve.ts`, Г3 требует чистое описание `spawn_role` и пустой `grep -i batch` по `src/` |
| 5 | Исходный проект, Г5 и `spec-draft.md` о переносе | Противоречие двух правил и неточность формы ревизии: проект переноса ставил `unit: open` до план-гейта вопреки `grilling`; «явная ревизия» не называла способ перезаписи, а строки «Решений» закрытых спек конфликтуют с безусловным удалением имён | Средняя. Исправлено: `unit: open` отложено до после план-гейта (зафиксировано в «Ограничениях»); форма ревизии взята по образцу ревизий юнита `orchestrator-rework-sessions`; в Г5 явно сказано, что `docs/plans/` вне проверочного `grep` |
| 6 | Исходный проект, Г6 о `upgrade verify --release` | Размытое условие: формулировка «по правилу проекта (до тега — с ожидаемой причиной...)» могла быть прочитана как достаточность предтегового запуска | Средняя. Исправлено: порядок `versioning.md` назван полностью, зелёный гейт с кодом 0 обязателен после локального тега и до push |
| 7 | Первый текст правки Г1 в этом проходе | Неопределённая альтернатива «или эквивалентный отказ состояния загрузчика» снижала проверяемость предиката | Малая. Исправлено: оставлен один прямой предикат `loader.refresh()` + `requireConfiguredState` |

## Проверка формы умозаключений

- Термин «пачка» разведён по закону тождества: механизм инструментов
  `spawn_batch_begin`/`spawn_batch_end` (снимается) отделён от «пачки
  находок доработки» в правиле доработок. Поэтому сохранение правила
  раундов работы воркера и удаление пачек спавна не противоречат друг
  другу.
- Случаи отказа в Г2 исчерпывают ветки `read()` загрузчика: файл
  отсутствует (`configured: false` → `LAYOUTS_NOT_CONFIGURED`), файл не
  читается (`LAYOUTS_UNREADABLE`), неверный YAML (`LAYOUTS_YAML`),
  нарушена схема (`LAYOUTS_INVALID`). Для всех четырёх ветвей вывод
  одинаков: `startActivation` не вызывается, счётчик пула не меняется.
  Следование вывода из условия корректно по модусу ponens для каждой
  ветви.
- Деление по `slot` (`"role"` и `"pool"`) соответствует валидации
  аргумента `slot` в `host.ts`, где других значений нет. Пределы
  счётчика пула опираются на доказанный инвариант схемы `pool.length >= 2`,
  поэтому деление `cursor % pool.length` всегда определено.
- Доказательства критериев Г1–Г5 указывают наблюдаемые артефакты:
  аргументы `agentOptions` в моке `startActivation`, счётчик вызовов
  мока, набор имён зарегистрированных инструментов, коды возврата
  команд. Из истинности вывода о наличии зелёного теста не выводится
  само прохождение теста — требуется запуск команды с кодом 0.

## Принятые риски

- Счётчик пула сессии хранится в памяти процесса плагина и обнуляется
  при перезагрузке плагина. Это явно записано в «Ограничениях»; для
  кругового выбора внутри сессии сброс позиции безопасен.
- `roles_check` остаётся на `loader.requireState()` и получает правку
  файла через наблюдатель каталога с задержкой 50 мс либо после
  перезагрузки плагина. Юнит меняет только `spawn_role`, поэтому
  синхронизация `roles_check` выведена за рамки.
- Явная ревизия шести закрытых спек меняет их действующий текст по
  прямому решению оператора (ишью 45, п. 2, и решение 2). Исторические
  тикеты и evidence не меняются.

## Вердикт

**Логика корректна после семи правок до план-гейта.** Открытых
противоречий между разделами нет. Материальные факты подтверждены
первоисточниками на коммите `a7bb1ca` и в рабочем дереве. Фронтир
интервью пуст: все содержательные решения приняты оператором в ишью 45.
Черновик вынесен на план-гейт через ask-инструмент и получил ответ
«утвердить» оператора. После ответа в спеку проставлены `unit: open` и
`status: active`.
