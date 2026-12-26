# 01 — плагин: свежее чтение живого файла раскладок и снятие пачек спавна

Блокеры: нет

**Спека:** [docs/plans/spawn-fresh-layout.md](../../docs/plans/spawn-fresh-layout.md)

**Зачем:** сейчас `spawn_role` требует открытую пачку спавна, берёт маршрут
из снимка пачки (`batch.state`), а счётчик пула привязан к пачке. После
тикета каждый вызов `spawn_role` читает живой файл `layouts.yaml` с диска,
счётчик пула живёт в памяти по сессии родителя, а механизма пачек спавна в
плагине нет.

## Что сделать

1. Напишите сначала новые и переписанные тесты плагина и прогоните их на
   старом исходном коде плагина, сохранив красный лог в
   `tickets/spawn-fresh-layout/01-evidence/base-red.log` (новые тесты
   падают на базовом коммите). В docstring каждого нового теста поставьте
   маркер `spec: docs/plans/spawn-fresh-layout.md#Г<n>` по проверяемому
   критерию Г1–Г4. Фикстуры тестов пула и маршрута роли используют только
   маршруты `peak: normal`.
2. В `plugins/dsh-ontoship/test/helpers.ts` добавьте в тестовый контекст
   фейк сервиса `llm` с методом `listModels` (для проверки живости маршрута
   в `resolveRole`) и захват аргументов каждого вызова
   `ctx.subagents.startActivation`, чтобы сверять `agentOptions`. Проверьте,
   что существующие тесты без плагинного контекста фейка не сломались.
3. В `plugins/dsh-ontoship/src/host.ts`:
   - удалите импорт `BatchStore` и константы параметров пачек спавна,
     определения и обработчики инструментов `spawn_batch_begin` и
     `spawn_batch_end` и поле `batches`; в плагине остаются ровно два
     зарегистрированных инструмента — `roles_check` и `spawn_role`;
   - перепишите `spawn_role.execute`: после проверки аргументов `role`,
     `prompt`, `slot` и наличия `exec.agent` выполняйте
     `const state = requireConfiguredState(loader.refresh())`
     (импортируйте `requireConfiguredState` из `./loader.ts`; уберите
     `refuseNotConfigured` и `loader.requireState()` из `spawn_role`);
   - объявите внутри фабрики регистрации инструментов `Map<string, number>`
     для счётчика пула по ключу `String(parent.session.id)`. При
     `slot === 'pool'` возьмите активную раскладку из свежего `state` и её
     список `pool`; индекс слота — остаток от деления текущего значения
     счётчика пула на длину `pool`. Чтение счётчика и выбор элемента пула
     выполняйте синхронно до `await`; передайте имя в `resolveRole` как
     `poolRoute`, а `state` — свежий `state` и `now` (`new Date()`,
     зафиксированный до `await`);
   - увеличивайте значение в `Map` счётчика пула ровно на один только после
     успешного возврата `startActivation` при `slot === 'pool'`. Последующий
     отказ `loader.journal.append` счётчик не откатывает. Любые отказы до
     успешного `startActivation` и вызовы со `slot: "role"` `Map` не меняют;
   - запись в `routes.log` и формат её полей (включая
     `session: String(started.childId)`) и формат результата инструмента
     сохраните без изменений;
   - не объявляйте `isConcurrencySafe` в определении `spawn_role` и не
     добавляйте это поле в `HostToolDefinition`;
   - перепишите описание инструмента `spawn_role` без упоминания пачек и
     отказа «нет открытой пачки»: свежее чтение активной раскладки, слот
     `pool` по кругу в пределах сессии родителя, пиковый двойник и отсутствие
     автоматического ожидания окна пика;
   - перепишите шапочный комментарий файла и текст сообщения обработчика
     наблюдателя `loader.watch`: наблюдатель обновляет кэш загрузчика для
     `roles_check` и панели, а `spawn_role` читает живой файл при вызове
     сам. После правок слово `batch` не встречается ни в одном файле
     `plugins/dsh-ontoship/src/`.
4. Удалите файлы `plugins/dsh-ontoship/src/batch.ts` и
   `plugins/dsh-ontoship/test/batch.test.ts`. В комментарии поля `poolRoute`
   в `plugins/dsh-ontoship/src/resolve.ts` замените упоминание пачки на слот
   пула из живого чтения; логику `resolveRole` не меняйте.
5. Обновите тесты плагина:
   - `test/host-tools.test.ts` — проверяет точное множество имён инструментов
     `{roles_check, spawn_role}`, успешный `spawn_role` без предварительных
     вызовов других инструментов и отсутствие свойства `isConcurrencySafe` в
     определении `spawn_role`. Добавьте тест с точным именем
     `spawn role picks fresh route and active layout from disk on each call`
     (без регулярных метасимволов): временный живой файл с двумя раскладками
     с разными маршрутами роли (`peak: normal`); спавн 1 на раскладке A даёт
     в `agentOptions` точную тройку маршрута M1; правка на диске маршрута
     роли в A на M2 без смены `active` и без задержки — спавн 2 даёт точную
     тройку M2; переключение `active` на раскладку B с маршрутом роли M3 на
     диске без задержки — спавн 3 даёт точную тройку M3; M1, M2 и M3 попарно
     различны. Добавьте четыре отказных теста Г2 по одному сценарию на код
     ошибки: удаление файла (`LAYOUTS_NOT_CONFIGURED`), каталог на месте
     файла с ошибкой `EISDIR` (`LAYOUTS_UNREADABLE`), битый YAML
     (`LAYOUTS_YAML`), невалидная схема пула или маршрута (`LAYOUTS_INVALID`).
     В каждом сценарии сначала успешный спавн со `slot: "pool"` получает
     первый элемент пула (индекс 0); отказной вызов даёт точный код ошибки и
     непустой текст причины, а общее число вызовов `startActivation` на шаге
     отказа равно 1; после восстановления валидного живого файла контрольный
     спавн со `slot: "pool"` получает второй элемент пула (индекс 1), а
     общее число вызовов становится 2. Уберите из старых тестов ожидание
     `BATCH_NOT_OPEN` и вызовы удалённых инструментов;
   - `test/pool-slots.test.ts` — проверяет через инструмент `spawn_role` со
     `slot: "pool"` на маршрутах `peak: normal`: круговой обход, индекс по
     модулю новой длины после сокращения и после расширения валидного пула в
     живом файле между вызовами, неизменность позиции при `slot: "role"`,
     отказе `startActivation` и отказе чтения живого файла, неоткат слота при
     исключении из `loader.journal.append` после успешного спавна и
     независимость счётчиков двух сессий родителя с разными `session.id`;
   - `test/panel-write.test.ts` — уберите импорт и вызовы `BatchStore`;
     перепишите тест закреплённой пачки на проверку того, что после записи
     панели `loader.refresh()` сразу возвращает новое состояние без
     закреплённого снимка.
6. Перепишите `plugins/dsh-ontoship/README.md`: набор инструментов из
   `roles_check` и `spawn_role`, отсутствие пачек спавна, свежее чтение живого
   файла при каждом `spawn_role` и счётчик пула по сессии родителя в памяти
   процесса плагина. Разделы «Пачка — прогон» и инструкции про пачки удалите;
   литералов `spawn_batch_begin` и `spawn_batch_end` в README плагина после
   правки нет.

## Демо-путь

1. Показать `tickets/spawn-fresh-layout/01-evidence/base-red.log` с красным
   прогоном новых тестов на базовом коде плагина.
2. Выполнить `npm test` в `plugins/dsh-ontoship` — код 0, все тесты зелёные,
   в списке видны новые тесты.
3. Выполнить `grep -rn -i batch plugins/dsh-ontoship/src` — пустой вывод
   (код 1 от `grep` означает «не найдено»).

## Критерии приёмки

| ID | проверяет | вид | артефакт | проверка | ожидание |
|---|---|---|---|---|---|
| К1.1 | Г1 | `spec` | `tickets/spawn-fresh-layout/01-evidence/g1-live-read.log` | `run cd plugins/dsh-ontoship && node --test --test-reporter=spec --test-name-pattern="spawn role picks fresh route and active layout from disk on each call" test/host-tools.test.ts` | Тест падает на базовом коммите. После правки тест зелёный и печатает строку прохождения: три спавна получили в `agentOptions` точные попарно разные тройки `provider`/`model`/`reasoningEffort` M1, M2 и M3 между правками живого файла без выдержки времени. В артефакте есть команда, вывод и код 0 |
| К1.2 | Г2 | `spec` | `tickets/spawn-fresh-layout/01-evidence/g2-refusals.log` | `run cd plugins/dsh-ontoship && npm test -- host-tools` | Тест падает на базовом коммите (набор новых проверок Г2). После правки четыре отказных сценария Г2 дают точные коды `LAYOUTS_NOT_CONFIGURED`, `LAYOUTS_UNREADABLE`, `LAYOUTS_YAML` и `LAYOUTS_INVALID` и непустой текст причины; на шаге отказа число вызовов `startActivation` равно 1 за сценарий, а после восстановления файла контрольный пул-спавн взял маршрут индекса 1 (общее число вызовов стало 2). Все тесты `host-tools` зелёные, код 0 |
| К1.3 | Г3 | `spec` | `tickets/spawn-fresh-layout/01-evidence/g3-no-batches.log` | `run bash -c '! grep -rn -i batch plugins/dsh-ontoship/src && (cd plugins/dsh-ontoship && npm test)'` | Проверка падает на базовом коммите. После правки `grep -rn -i batch plugins/dsh-ontoship/src` даёт пустой вывод, `npm test` плагина завершается кодом 0, а `host-tools.test.ts` и `panel-write.test.ts` подтверждают набор `{roles_check, spawn_role}`, спавн без предварительных вызовов и свежее чтение после записи панели |
| К1.4 | Г4 | `spec` | `tickets/spawn-fresh-layout/01-evidence/g4-pool-cursor.log` | `run cd plugins/dsh-ontoship && npm test -- pool-slots host-tools` | Тест падает на базовом коммите (набор проверок пула и отказов). После правки тесты подтверждают круговой обход, остаток от деления по новой длине пула после сокращения и расширения, неизменность счётчика пула при `slot: "role"` и всех отказах, неоткат после сбоя журнала, независимость двух сессий родителя и отсутствие `isConcurrencySafe` у `spawn_role`. Прогон зелёный с кодом 0 |

## Граница

- Ответственность: контракт инструментов `spawn_role` и `roles_check`,
  реализация чтения маршрута и счётчика пула и тесты плагина раскладок.
- Разрешённые связи: пишет `plugins/dsh-ontoship/src/host.ts`, удаляет
  `src/batch.ts` и `test/batch.test.ts`, правит комментарий `poolRoute` в
  `src/resolve.ts`, файлы `test/host-tools.test.ts`,
  `test/pool-slots.test.ts`, `test/panel-write.test.ts`, `test/helpers.ts`,
  `README.md` плагина и `tickets/spawn-fresh-layout/01-evidence/`. Читает
  `loader.refresh()`, `requireConfiguredState` и существующий `resolveRole`.
- Общие части: схема `layouts.yaml`, формат журнала `routes.log`, сервис
  `llm`, поля `agentOptions` в `startActivation` и поведение панели.
- Интерфейсные поверхности: нет

## Что не входит

- Правка `src/loader.ts`, `src/schema.ts`, `test/run.ts` и `index.ts` плагина.
- Скиллы `init`, `deliver`, `orchestrator`, `ship`, `critic`, `onto-doc`,
  `supply.go`, живые справочники, ревизии закрытых спек и пакет перехода
  (тикеты 02, 03 и 04).
