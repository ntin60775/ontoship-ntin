# Логическая вычитка спеки layouts-panel-creation

## Вход

- Спека: `docs/plans/layouts-panel-creation.md` (черновик, план-гейт не
  пройден; в файле стоит `unit: open`, `upgrade: record` — решение
  выносится на план-гейт).
- Режим: `logika` / review — только диагностика; черновик правился по
  найденным ошибкам до план-гейта.
- База: `2e65669`, ветка `main`.
- Маршрут и модель: корневая сессия, модель `deepseek-v4.1-flash-1214`;
  маршрут хостом не назван, делегирования на вычитку не было.
- Предмет: шаблон `layouts.example.yaml` снят; плагин не засевает живой
  файл, раскладку создаёт панель; пакет обновления `roles-layout` не
  засевает файл и останавливается при его отсутствии; движок не читает
  матрицу; выпуск и живая проба панели.
- Факты собраны командами на базе `2e65669`, вывод — в
  `tickets/layouts-panel-creation/00-facts.log`.

## Сверка фактов

| утверждение | первоисточник | команда/вывод | коммит | вердикт |
|---|---|---|---|---|
| Шаблон лежит в плагине и входит в `files` пакета | `plugins/dsh-ontoship/layouts.example.yaml`, `package.json` | `test -f` → файл есть; `grep -n layouts.example.yaml package.json` → строка 22 | `2e65669` | верно |
| Загрузчик на старте копирует шаблон и пишет `layouts_seeded`; путь к примеру отдаёт `shippedExamplePath` | `plugins/dsh-ontoship/src/loader.ts` | `grep -n 'copyFileSync\|layouts_seeded\|shippedExamplePath'` → 73, 79, 175 | `2e65669` | верно |
| Схема требует минимум один маршрут и одну раскладку, ровно одну активную, роль `chairman` с маршрутом, пул из двух разных семейств | `plugins/dsh-ontoship/src/schema.ts` | `grep -n 'must be a non-empty list\|exactly one layout must be active\|must describe the chairman role'` → 164, 254, 341, 546; пул — строки 299–305 | `2e65669` | верно |
| Панель строит снимок только из годного файла, а запись требует существующий файл | `src/panel.ts`, `src/writer.ts` | `grep -n 'if (!state.ok) throw state.error' panel.ts` → 120; `grep -n 'loader.refresh()\|readFileSync(target' writer.ts` → 532, 542, 572 | `2e65669` | верно |
| Новая раскладка в клиенте — копия активной; редактора окон пика нет | `client-src/LayoutsPage.tsx` | `grep -n 'addLayoutRow\|addLayoutToDocument'` → 14, 664, 668, 944; `grep -c peak_windows` → 4 (только поле маршрута и показ) | `2e65669` | верно |
| Пакет `roles-layout` объявляет три шага `check`, `copy`, `seed`; `check` и `seed` при отсутствии живого файла берут шаблон | `upgrade/packages/roles-layout/manifest.yaml`, `apply.sh` | `grep -n 'apply.sh.*check\|copy\|seed\|expect:'` → 10–19; `grep -n 'template_rel\|action_seed\|шаблон' apply.sh` → 14, 201–205, 242–269 | `2e65669` | верно |
| Возобновление журнала сверяет номер, тип шага и число шагов пакета | `upgrade/engine/apply.go` | `grep -n 'state.Type != want\|манифест несёт'` → 422, 455 | `2e65669` | верно |
| Проверка поставки читает шаблон как проверку плагина и покрытия ролей; бриф `init` называет отказ `ROLES_GAPS` | `upgrade/engine/supply.go` | `grep -n 'layouts.example.yaml\|ROLES_GAPS'` → 28, 198, 203 | `2e65669` | верно |
| Роли ядра перечислены в `roles.py` (десять имён); `roles_check` строит отчёт по ролям, объявленным в раскладке | `skills/init/roles.py`, `src/roles-check.ts` | `grep -n 'CORE_ROLES ='` → 17–18; `grep -n 'Object.keys(layout.roles)' roles-check.ts` → 39 | `2e65669` | верно |
| Init пишет AGENTS.md и `.gitignore` до шага проверки покрытия | `skills/init/SKILL.md` | `grep -n '^## '` → «2. Обнови AGENTS.md» (67), «3. Обнови .gitignore» (141), «4. Проверь покрытие ролей» (160) | `2e65669` | верно |
| Тесты и фикстуры используют шаблон | `plugins/dsh-ontoship/test/helpers.ts`, `tests/test_upgrade_*.py`, `tests/test_skill_critic.py`, `upgrade/engine/*_test.go` | `grep -rln layouts.example.yaml tests plugins/dsh-ontoship/test upgrade/engine` → helpers, четыре Python-теста, fixtures_test, layout_test, supply_test, supply.go | `2e65669` | верно |
| После удаления шаблона две KB-ссылки станут битыми | `docs/plans/standards-autoship.md` (тело), `docs/ops/registry-migration.md` (frontmatter); проверка I4 в `skills/kb-search/gitmark.py` | `grep -n layouts.example.yaml` → standards-autoship:213, registry-migration:15; I4 проверяет тело и frontmatter | `2e65669` | верно |
| Закрытые спеки называют шаблон действующим носителем | `docs/plans/roles-layout-live-source.md`, `delegation-presets.md`, `upgrade-engine.md` | `grep -n 'шаблон первого старта\|три шага'` → live-source:35, 83, 165, 240, 250; presets:24 | `2e65669` | верно |
| Последний выпуск — `v3.0.1` с `packages: []` | `upgrade/ledger.yaml` | `tail -8` → запись `v3.0.1`, причина «исправление roles-layout…», перехода нет | `2e65669` | верно |
| Установка ядра снимает проектный `.agents/config.toml` до пакетов | `scripts/install.sh` | `grep -n 'legacy_config_cleanup\|legacy_config_warning'` → 208, 222, 793; порядок шагов поставки — `upgrade/engine/apply.go` | `2e65669` | верно |
| Ишью 33 открыт; повод — шаблон как второй источник | `issues/33-layout-template-removal.md` | `sed -n '1,6p'` → `Статус: open`, метки enhancement, roles | `2e65669` | верно |
| Валидатор формата принимает спеку и корпус | `tools/planformat` | `go run ./tools/planformat check .` → «проверено 40, исключено 5», код 0; `pytest tests/test_plan_format.py tests/test_upgrade_decision.py tests/test_no_session_state.py` → 26 passed | `2e65669` | верно |

## Находки

| № | Место | Ошибка | Как исправлено |
|---|---|---|---|
| 1 | Г4 | Материальная неточность: критерий требовал, чтобы `init` останавливался до записи `AGENTS.md` и `.gitignore`. По скиллу эти файлы пишутся шагами 2–3, а проверка покрытия — шаг 4; по факту при отсутствии раскладки блок и `.gitignore` уже обновлены. | Критерий переписан: «останавливается на шаге проверки покрытия»; названо, что `AGENTS.md` и `.gitignore` могут быть уже обновлены, индекс ишью не создаётся. |
| 2 | Г1 | Материальная неточность: «поиск по живым носителям находит файл только в тикетах и ишью» — ложь, потому что закрытые планы (`delegation-roles`, `chairman-role`, `core-roles-count`, `worker-route-high`) упоминают путь исторически. | Границы поиска уточнены: живые носители перечислены явно (код, тесты, скиллы, `scripts/`, `upgrade/`, README, `docs/ops/upgrade.md`, `docs/reference/`); в `docs/plans/` допускаются исторические упоминания и пометки, markdown-ссылок нет. |
| 3 | Ограничения и Г5 | Невысказанная посылка: пакет останавливается при отсутствии живого файла, только если он применяется (реестр ещё на месте), а установка ядра снимает `.agents/config.toml` раньше. В обычном обновлении отказ даёт шаг `init` (его `roles_check`); стоп пакета нужен для прогонов, где установка пройдена, а реестр остался. | Посылка проговорена в «Ограничениях»; Г5 говорит о поведении пакета, когда он применяется. |

## Принятые риски

- В обычном обновлении с отсутствующим живым файлом отказ даёт бриф
  `init`, а не пакет `roles-layout`: установка ядра снимает проектный
  реестр раньше. Поведение установки в юнит не входит; стоп пакета
  нужен для возобновления журналов с уже пройденной установкой. Это
  принятый предел, а не скрытая деградация.
- Роли ядра `roles_check` не знает: забытую роль назовут `init` и пакет
  `roles-layout`; расширение отчёта оператор исключил (решение 2).
- Окна пика из панели не редактируются; созданная с нуля раскладка их не
  несёт. Расписание пика остаётся ручной правкой файла (решение 5).
- Живая проба панели требует отдельного DSH с пустым домашним каталогом
  и установленного в профиль плагина; цена принята оператором (решение
  4). Если поднять изолированный DSH не удастся, это будет названный
  блокер, а не подмена пробой тестами.
- Выпуск версии (`upgrade: record`, MINOR) — решение на план-гейте;
  номер версии ставит `release` по регламенту.

## Вердикт

Логика корректна после исправлений: найденные две материальные неточности
и одна невысказанная посылка сняты до план-гейта; формальных ошибок
вывода в критериях и решениях нет. Материальная истинность подтверждена
командами на базе `2e65669`; живая проба панели — внешняя проверка после
кода, её исход доказывается отдельным тикетом.
