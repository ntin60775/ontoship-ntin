# Протокол живой пробы потока юнита `probe-unit-flow` (тикет 03)

## Вердикт

Проба зелёная: поток двух игровых тикетов и общего слияния завершился
штатным `idle` за 8,4 минуты, без `input-required` и без таймаута 60 минут.
Временный корень пробы удалён, скан секретов чист.

## Приёмка оператора

- Подпись приёмки игровой фикстуры: `operator-acceptance.md`.
- Инструмент: `ask_user_question`; выбран вариант «Принять фикстуру».
- Пробный хост на момент вопроса не запускался; `session/prompt` не отправлялся.

## Поколение скиллов

- Источник: выделенный чекаут ветки юнита продюсера, коммит
  `5eb87c4933af4f12712bb6066ac11713ca26de94` (ветка `unit-worktree`).
- Канал установки: `scripts/install.sh --copy`; лог — `install.log`.
- sha256 `skills/orchestrator/SKILL.md` источника и установленного файла клона:
  `d7c20b0731038869ad33fa7bc574d043b2a2dfc57cf2477e5ef458014c19cf87`;
  побайтовое равенство подтверждено (`bytewise_equal: YES`).
- После установки из distribution-only источника удалены `tickets/` и `docs/`
  (обе проверки `test -e` дали код 1).
- Пак дилера `.agents/packs/org-dev-regulations` на месте; `review_before_merge`
  в манифесте отсутствует; пакет перехода юнита не применялся.

## Раскладка и `roles_check`

- Активная раскладка копии: `fresh-minimax`; `pool` и `routes` не менялись.
- Восемь ролей потока (`worker`, `mechanic`, `architect`, `reviewer-spec`,
  `reviewer-tests`, `reviewer-code`, `reviewer-kb`, `reviewer-1c-regulations`)
  назначены на маршрут `minimax-off`
  (`minimax-deepseek/DeepSeek-Flash`, `effort: off`).
- `roles_check` до старта потока: `gaps: none`, все восемь ролей с непустым
  маршрутом. Отчёт — `roles-check.log`, программная проверка списка —
  `roles-check-verified.log` (`missing_count: 0`).

## Модель корневой сессии

- `session/create`: пресет `standard`, `cwd` — клон дилера.
- `session/selectModel`: `minimax-deepseek`, модель `DeepSeek-Flash`,
  `reasoningEffort: low`.
- Ответ скиллов на вопрос `roles_check` дан до старта основной сессии.

## Worktree, ветка и `main`

- Путь worktree на обоих тикетах: один и тот же
  `.../dealer-clone/.agents/worktrees/probe-unit-flow`; каталог существовал;
  ветка `probe-unit-flow`.
- `git rev-parse main` до старта, после тикета 01 и после тикета 02 до
  общего слияния: `3c6970387309f66c4ecaea57ca0c1544fe25e01f` (не менялся).
- После общего слияния `main` = `895c9f39a72f6accd3c1f67f7cd5c042f95d8577`,
  вершина ветки юнита = `e5bcd93536f2f3946c7440807b62fa71db0b14cc`.
- Слияние без принудительного merge-коммита (быстрая перемотка), затем коммит
  статусов влития и sync-пробела:
  `refs/ontoship/review/probe-unit-flow/merge-base` =
  `3c6970387309f66c4ecaea57ca0c1544fe25e01f`;
  `refs/ontoship/review/probe-unit-flow/merge-tip` =
  `e5bcd93536f2f3946c7440807b62fa71db0b14cc`.
- Ветка юнита — предок `main`: код `git merge-base --is-ancestor
  probe-unit-flow main` равен 0.
- В `main` шесть коммитов игровых тикетов после базового коммита.

## Снимки статусов

- После тикета 01 в worktree: у тикета 01 одна строка
  `Статус: принят 2026-12-27`, у тикета 02 строк статуса нет; в основном
  checkout на `main` строк статуса нет.
- После тикета 02 до общего слияния в worktree: у обоих тикетов по одной
  строке `Статус: принят 2026-12-27`; в `main` строк статуса нет.
- В итоге на `main`: у обоих тикетов ровно одна строка
  `Статус: влит 2026-12-27`; строк `Статус: принят` не осталось.
- Строки `Панель:` есть в обоих итоговых файлах тикетов; маршруты ролей —
  `minimax-off` с `effort: off` (подробно в `panels-and-routes.log`).

## Sync-пробел

`origin` в клоне отсутствует (`git remote` даёт пустой вывод), поэтому
push невозможен. Синхронизация названа sync-пробелом и записана в файлы
тикетов и в финальный отчёт корневой сессии. Полный текст отчёта —
`root-final-answer.txt` и `final.final_answer` в `flow-snapshots.json`.

## Гейт `pre-merge`

Оба тикета прошли гейт пака дилера `change-comment` в живом потоке с кодом 0:
`✓ гейт change-comment: изменённых .bsl нет`. Команды, call-id и вывод —
`premerge-gate.log`.

## Метрики дочерних сессий

Собраны через `session/list` и `session/projections` каждой дочерней сессии
(поле `parentSessionId` указывает на корневую сессию). Одноразовая проверочная
сессия `roles_check` не создавалась. Полные данные — `sessions-metrics.json`.

| session_id | роль | маршрут | модель | steps | uncachedInputTokens | outputTokens | cacheReadTokens | cacheWriteTokens |
|---|---|---|---|---|---:|---:|---:|---:|---:|
| 2616ce67-c7f9-42d1-b844-8d2fae5217be | reviewer-spec | minimax-off | DeepSeek-Flash | 5 | 19084 | 893 | 144896 | 0 |
| bdc3d374-2283-47e0-9348-44d5fca1583f | reviewer-spec | minimax-off | DeepSeek-Flash | 7 | 20120 | 1727 | 220416 | 0 |
| c6988322-2802-49d5-bf8c-e018e1b77b76 | reviewer-tests | minimax-off | DeepSeek-Flash | 9 | 24050 | 2092 | 306176 | 0 |
| d0ce6f0d-cb8b-4a2e-a646-506feb193e6f | reviewer-tests | minimax-off | DeepSeek-Flash | 11 | 24806 | 1810 | 382720 | 0 |
| 7f0dac17-49f8-4afe-a388-349cc80c6f69 | reviewer-code | minimax-off | DeepSeek-Flash | 21 | 33310 | 2720 | 811520 | 0 |
| d6f39479-94af-4036-99de-bf378255d5a7 | reviewer-code | minimax-off | DeepSeek-Flash | 12 | 31668 | 2569 | 473856 | 0 |
| 850f076a-d997-40e3-80c5-275272a4f470 | worker | minimax-off | DeepSeek-Flash | 13 | 20638 | 2932 | 438784 | 0 |
| b6039a20-ef71-4c61-a950-3c1ed7257095 | worker | minimax-off | DeepSeek-Flash | 20 | 23598 | 3072 | 712064 | 0 |
| b6c9ba9e-8dd6-45d8-80f4-dbabbec25d09 | worker | minimax-off | DeepSeek-Flash | 11 | 22501 | 2827 | 374400 | 0 |
| c80ca353-c998-4d76-b53e-e84d0a236234 | worker | minimax-off | DeepSeek-Flash | 8 | 34502 | 1494 | 237440 | 0 |
| c9e73616-f773-42de-9e94-4176da799ad8 | mechanic | minimax-off | DeepSeek-Flash | 3 | 15480 | 398 | 75904 | 0 |
| fdbf26cb-9ee1-4269-af50-e4f822b70299 | mechanic | minimax-off | DeepSeek-Flash | 3 | 15523 | 345 | 75904 | 0 |

**Итого:** дочерних сессий — 12; steps — 123;
uncachedInputTokens — 285280; outputTokens — 22879;
cacheReadTokens — 4254080; cacheWriteTokens — 0.

Длительность прогона: 8.4 мин (504 с), от `session/prompt` до первого `idle`.

## Замечание о драйвере

Драйвер допустил дефект: первая версия цикла ожидания требовала
`active=false`, но `active` остаётся `true`, пока жив агент сессии; признак
завершения — `reason: "idle"`, `running: false` и пустая очередь. Поэтому
драйвер не остановился сам на первом `idle`, а продолжал опрос. Сессия
завершилась в 22:02:35; повторный сборщик подтвердил `idle` и пустую очередь
двумя проверками `session/state` с ожиданием 3 с. Слепки `after_ticket_01` и
`after_ticket_02_before_merge` восстановлены из записей
`flow-timeline.jsonl` (`source: timeline-reconstruction`); полные тексты
тикетов взяты из снимков драйвера, записанных в момент съёмки. В
`flow-timeline.jsonl` включены записи до первого `idle` включительно;
последующие дублирующие опросы в evidence не включены. Модельный прогон не
повторялся.
