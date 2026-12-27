Проекция: environment
Модель и effort: DeepSeek-Flash (minimax-deepseek), high
Статус: выполнен

## Находки

### 1. Обязательный симлинк `.agents/packs` ведёт в отсутствующий каталог

- Проекция: environment
- Приоритет: P1
- Место: `docs/plans/unit-worktree.md:166-178` (Г5); `docs/plans/unit-worktree.md:347-355` (состав работ).
- Утверждение: Г5 требует ставить оба симлинка `.agents/skills` и `.agents/packs` на каталоги основного checkout. Основной checkout репозитория продюсера не содержит `.agents/packs`. Ссылка на отсутствующий каталог будет битой. Проверка отсутствия битых ссылок перед каждым тикетом остановит проход. Доказательство Г5 «наличия обоих симлинков» в этом репозитории невыполнимо.
- Доказательство: В `/home/prog7/home/dev/contrib/forks/ontoship-ntin` команда `ls .agents` показывает `skills`, `worktrees`, `registry.local.json` и `redpolitika.md`. Каталога `.agents/packs` нет, `ls .agents/packs` возвращает ENOENT. Строка `.agents/packs/` в `.gitignore` (строка 12) каталог не создаёт. `skills/init/SKILL.md` только добавляет эту строку. В репозитории дилера каталог `.agents/packs` есть: там лежит симлинк `org-dev-regulations`.
- Что править: Связывайте установку ссылок паков с существованием цели. Проверяйте битость только существующих ссылок. В Г5 замените «наличие обоих симлинков» на «ссылки записей обоих каталогов, если цель существует». Каталог без паков — штатный ноль.

### 2. Симлинк всего каталога не игнорируется правилом `.gitignore` с завершающим `/`

- Проекция: environment
- Приоритет: P1
- Место: `docs/plans/unit-worktree.md:166-170` (Г5), `docs/plans/unit-worktree.md:48-53` (Г1), `docs/plans/unit-worktree.md:123-136` (Г4); `.gitignore:11-12`; `skills/ship/SKILL.md:113-118`; `docs/reference/harnesses.md:48-50`.
- Утверждение: Симлинк на весь каталог `.agents/skills` или `.agents/packs` не подпадает под правило `.gitignore` с завершающим `/`. Git считает такой симлинк файлом. Тогда `git status --porcelain` в worktree показывает `?? .agents/`. `git worktree remove` без `--force` отказывает. Ссылки записей внутри настоящего игнорируемого каталога проходят проверку.
- Доказательство: Безопасный эксперимент во временном репозитории с `.gitignore` `.agents/skills/`, `.agents/packs/`, `.build/unica` дал такой результат. Симлинк всего каталога: `git status --porcelain` вернул `?? .agents/`, `git check-ignore` ответил «not-ignored», `git worktree remove` вернул 128 с сообщением «contains modified or untracked files, use --force to delete it». Симлинки записей: `git status --porcelain` пуст, `git worktree remove` вернул 0, цель симлинка в основном checkout уцелела. Временные каталоги удалены. Текущий `skills/ship/SKILL.md:116-117` уже создаёт каталог и ссылки записей. `docs/reference/harnesses.md:48-50` пишет: «Линки кладутся внутрь игнорируемого каталога». `.gitignore` дилера прячет `.agents/skills/` (строка 31) и `.agents/packs/` (строка 47). Г5 говорит «симлинки `.agents/skills` и `.agents/packs`» и «наличия обоих симлинков».
- Что править: Зафиксируйте форму: создавать настоящие каталоги `.agents/skills` и `.agents/packs`, а внутрь класть ссылки записей. Не заменяйте каталоги симлинками. Опишите эту форму в Г5 и в `docs/reference/harnesses.md`. Альтернатива — убрать завершающий `/` в правилах `.gitignore`, но это правка скилла `init` вне юнита. В доказательстве Г5 замените «оба симлинка» на «ссылки записей».

### 3. Г8 не называет установку проверяемой версии скиллов и паков в клон дилера

- Проекция: environment
- Приоритет: P1
- Место: `docs/plans/unit-worktree.md:238-296` (Г8), особенно `docs/plans/unit-worktree.md:247-271` и `docs/plans/unit-worktree.md:290-296`.
- Утверждение: Г8 не называет установку новой версии OntoShip в клон дилера. Обычный `git clone` не содержит `.agents/skills` и `.agents/packs`. Копия дилера содержит установку v3.4.0. Эти скиллы требуют `spawn_batch_begin` и `spawn_batch_end`. Новый плагин этих инструментов не имеет. Проба не найдёт скилл оркестратора или остановится на проверке набора инструментов.
- Доказательство: В `/home/prog7/home/dev/work/dealer-network-orders` правила `.gitignore` (строки 31 и 47) скрывают `.agents/skills/` и `.agents/packs/`. Команда `git ls-files .agents` показывает только `.agents/contour-status.md`, `.agents/ontoship.json` и `.agents/upgrade/journal.json`. Файл `.agents/ontoship.json` фиксирует `version: v3.4.0`, канал `copy` и дату 2026-12-21. Скиллы дилера требуют пачки: `orchestrator` (строки 87-89), `init` (строка 49), `deliver` (строки 80-81), `ship` (строка 160). В текущем плагине продюсера `spawn_batch` отсутствует. `skills/init/SKILL.md:49-50` и `skills/deliver/SKILL.md:65-66` требуют ровно `spawn_role` и `roles_check`. Г8 (строки 265-269) ожидает роль пака `reviewer-1c-regulations` из `.agents/packs`.
- Что править: Добавьте в Г8 шаг установки проверяемой версии скиллов и паков в клон. Назовите канал и версию. Зафиксируйте наличие `.agents/skills` и `.agents/packs` в evidence. Укажите, что проба проверяет новый поток, а не установку v3.4.0.

### 4. Живой хост загрузил старый плагин и требует открытую пачку спавна

- Проекция: environment
- Приоритет: P2
- Место: `docs/plans/unit-worktree.md:314-317` (Рамки); живой процесс DSH на `127.0.0.1:3080`; `plugins/dsh-ontoship`.
- Утверждение: Живой процесс DSH на `127.0.0.1:3080` использует старую версию плагина. Процесс стартовал 26.12 в 17:58. Удаление пачек вышло коммитом `9237e7a` 27.12 в 03:26. Каталог инструментов текущей сессии содержит `spawn_batch_begin` и `spawn_batch_end`. Старый `spawn_role` требует открытую пачку. Новые скиллы вызывают `spawn_role` без пачки. До перезагрузки хоста ручной `/ship` и оркестратор нового потока не спавнят роли. Проба Г8 идёт на свежем хосте, поэтому её это не касается.
- Доказательство: `ps` показывает процесс `332464` с 26.12 17:58. Журнал моей сессии `3934ee96-1991-4624-86b5-5c273c86a0e8/session.v5.jsonl.zstd` в заголовке запроса содержит оба инструмента пачки. Старый код `plugins/dsh-ontoship/src/host.ts` из коммита `1601432` выполняет `const batch = batches.require(...)`. Текущий код плагина пачек не содержит. Спека (строки 314-317) считает их уже снятыми.
- Что править: Назовите перезагрузку профиля хоста или проверку набора ровно из `spawn_role` и `roles_check` обязательным условием перед первым тикетом. Для пробы с новым хостом это условие выполнено свежим запуском.

### 5. Хост может снести worktree при архивации сессии-создателя

- Проекция: environment
- Приоритет: P2
- Место: `docs/plans/unit-worktree.md:48-53` (Г1), `docs/plans/unit-worktree.md:180-190` (Г6); `packages/experimental/worktree/src/archive.ts` и `index.ts` в DSH; профиль `/home/prog7/.dsh/profiles/web/cordis.patch.yml`.
- Утверждение: Хост DSH сносит чистый worktree создавшей его сессии при архивации этой сессии. `retainOnArchive` по умолчанию равен `false`. Дочерние сессии архивного родителя считаются архивными. Ручной `/ship` создаёт worktree в своей сессии. Если снять замок после одного тикета и архивировать сессию, хост удалит worktree, а ветка останется. Повторный `enter_worktree(name, from)` откажет `WORKTREE_ALREADY_EXISTS` из-за существующей ветки. Прямой `git worktree add` запрещён ограничениями (строки 374-379).
- Доказательство: `packages/experimental/worktree/src/index.ts:113` задаёт `retainOnArchive: z.boolean().default(false)`. `archive.ts` слушает `workspace/session-archived` и удаляет созданный checkout. `unused()` считает сессии под архивным родителем архивными. `inspectRemoval()` отказывает worktree с полем `locked`. Профиль `/home/prog7/.dsh/profiles/web/cordis.patch.yml` не переопределяет `retainOnArchive`. `createCheckout` (`index.ts:460-461`) отказывает при существующей ветке.
- Что править: Назовите это поведение хоста в Г6. Снимайте замок только при закрытии юнита, а не в конце одиночного прохода. Либо задайте `retainOnArchive: true` для хоста потребителя. Уточните фразу «при штатном завершении выхода из работ» как «при закрытии юнита».

### 6. `roles_check` с `gaps: none` не доказывает покрытие ролей потока и пака

- Проекция: environment
- Приоритет: P3
- Место: `docs/plans/unit-worktree.md:265-271` (Г8); `plugins/dsh-ontoship/src/roles-check.ts`.
- Утверждение: `roles_check` проверяет только роли, объявленные в активной раскладке. Роль, забытая в раскладке, не даёт пробел. Поэтому evidence `gaps: none` в Г8 не доказывает покрытие ролей потока и пака. Нужная роль `reviewer-1c-regulations` может отсутствовать при `gaps: none`.
- Доказательство: `plugins/dsh-ontoship/src/roles-check.ts` строит `roles` из `Object.keys(layout.roles)`. `gaps` считает только объявленные роли без маршрута. Остальные роли не проверяются. Манифест пака дилера `/home/prog7/home/dev/work/org-dev-regulations/manifest.json` объявляет роль `reviewer-1c-regulations`.
- Что править: Добавьте в evidence сравнение ожидаемого набора ролей с отчётом `roles_check`. Проверьте наличие `reviewer-1c-regulations`. Одного `gaps: none` недостаточно.
