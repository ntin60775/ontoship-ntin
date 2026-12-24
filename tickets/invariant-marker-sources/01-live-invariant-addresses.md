# 01 — живые адреса invariant-маркеров и закрытие ишью 40

Блокеры: нет.
Статус: влит 2026-12-24
**Спека:** [docs/plans/invariant-marker-sources.md](../../docs/plans/invariant-marker-sources.md)

**Зачем:** 22 маркера `invariant:` в девяти файлах тестов ссылаются на
вытесненные спеки `harness-agnostic.md` и `core-team-boundaries.md`.
Сами нормы живут в других документах. Срез переводит адреса маркеров на
живые разделы с тем же правилом, не меняя проверки и скиллы, и закрывает
ишью 40.

## Что построить

Один вертикальный срез. Исполнитель снимает инвентарь маркеров на базе,
составляет таблицу 22 соответствий с цитатой нормы и проверкой заголовка
раздела для каждого нового адреса. Затем меняет только адресную часть
маркеров `invariant:` в девяти файлах из «Рамок» спеки, закрывает ишью 40
в файле ишью и в индексе, прогоняет точечные и полный тесты и пересобирает
индекс базы знаний перед линтером. После прогона исполнитель заполняет
evidence критериев и раздел «Разбор расхождений». Метку `unit: done` и
`00-closure.md` исполняет основная сессия после финишной приёмки
оператора.

## Демо-путь

Показываем в этом репозитории:

```console
$ grep -rn --include="*.py" -e "invariant:.*harness-agnostic" -e "invariant:.*core-team-boundaries" tests/ | wc -l
$ python3 -m pytest tests/test_install.py tests/test_skill_critic.py tests/test_skill_grilling.py tests/test_skill_init.py tests/test_skill_onto_doc.py tests/test_skill_pack.py tests/test_skill_ship.py tests/test_skill_testing.py tests/test_skill_to_tickets.py tests/test_traceability.py -q
$ python3 -m pytest -q
$ python3 .agents/skills/kb-search/gitmark.py index && python3 .agents/skills/kb-search/gitmark.py lint --strict
```

Ожидание после тикета: первая команда печатает `0` (до правки — `22`);
все тесты зелёные; линтер чистый. Таблица в evidence показывает для каждого
из 22 маркеров цитату того же правила в новом живом разделе. Ишью 40 и его
строка в индексе имеют статус `closed`.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г1 | `tickets/invariant-marker-sources/01-evidence/g1-inventory-base.log` | `probe tickets/invariant-marker-sources/01-evidence/g1-inventory-base.log` | Лог команды инвентаря `grep -rn --include="*.py" -E "invariant:.*docs/plans/" tests/`, снятой на базовом коммите до правок. Зафиксировано 22 маркера на `docs/plans/harness-agnostic.md` (20) и `docs/plans/core-team-boundaries.md` (2) в девяти файлах рамок и отсутствие `invariant:` на иные полностью вытесненные спеки. Старый адрес на базе есть — условие нуля старых адресов на базе падает |
| К1.2 | Г1 | `tickets/invariant-marker-sources/01-evidence/g1-mapping-table.md` | `probe tickets/invariant-marker-sources/01-evidence/g1-mapping-table.md` | Таблица всех 22 соответствий: файл, тест или модуль, старый адрес (путь и якорь), живой адрес, цитата нормы из нового раздела. Каждый живой адрес — из носителей Г1 (секции канона, `docs/reference/`, `docs/ops/`, секции закрытых спек с `unit: done`), в форме `docs/<путь>#<якорь>` строчными через дефис, без пробелов и без пунктов `#Г<n>`. Записан результат проверки, что заголовок якоря существует в носителе и раздел содержит процитированное правило. Адресов на скиллы, тесты или `tickets/` нет. При отсутствии правила в живом носителе записан стоп и решение оператора |
| К1.3 | Г1, Г3 | `tickets/invariant-marker-sources/01-evidence/g1-diff-and-guard.log` | `probe tickets/invariant-marker-sources/01-evidence/g1-diff-and-guard.log` | В логе `git diff -U0` и проверка изменённых строк: в девяти файлах тестов меняются только строки с `invariant:` и только адресная часть до тире; текст после тире, assertions и маркеры `spec:` не изменены. `python3 -m pytest tests/test_traceability.py -q` даёт код 0. Источник инварианта: `invariant: docs/decisions/ontoship-core.md#одно правило качества` — проверки тестов и страж трассировки не ослаблены; на базе страж зелёный, способность краснеть подтверждается тестом `test_traceability_guard_can_fail` |
| К1.4 | Г1 | `tickets/invariant-marker-sources/01-evidence/g1-grep-after.log` | `probe tickets/invariant-marker-sources/01-evidence/g1-grep-after.log` | Лог команды `grep -rn --include="*.py" -e "invariant:.*harness-agnostic" -e "invariant:.*core-team-boundaries" tests/` после правки: пустой вывод и код выхода 1. На базе та же команда даёт 22 строки и код 0. Непро-маркерные упоминания имён спек и `spec:`-маркеры не правились |
| К1.5 | Г2 | `tickets/invariant-marker-sources/01-evidence/g2-critic.log` | `probe tickets/invariant-marker-sources/01-evidence/g2-critic.log` | Лог содержит вывод `python3 -m pytest tests/test_skill_critic.py -q` с кодом 0 и пустой вывод `git diff --name-only -- skills/ scripts/`. Маркер `invariant:` из `tests/test_skill_critic.py` переведён и входит в таблицу К1.2; текст скилла `critic` и проверки тестов не менялись. Источник инварианта: `invariant: docs/decisions/ontoship-core.md#одно правило качества` — поведение теста и скилла сохранено без модельного прогона |
| К1.6 | Г3 | `tickets/invariant-marker-sources/01-evidence/g3-pytest.log` | `probe tickets/invariant-marker-sources/01-evidence/g3-pytest.log` | В логе команды, коды выхода и сводные строки: точечный `python3 -m pytest` по девяти файлам — код 0 и 0 failed; полный `python3 -m pytest` — код 0 и 0 failed; `python3 -m pytest tests/test_plan_format.py tests/test_no_session_state.py -q` — код 0. Логи прочитаны; расхождения ожидания и факта разобраны в разделе «Разбор расхождений» по `docs/reference/testing.md` |
| К1.7 | Г3 | `tickets/invariant-marker-sources/01-evidence/g3-kb-lint.log` | `probe tickets/invariant-marker-sources/01-evidence/g3-kb-lint.log` | Лог содержит `python3 .agents/skills/kb-search/gitmark.py index` после последней правки документов и `python3 .agents/skills/kb-search/gitmark.py lint --strict` с кодом 0 и отметкой о чистоте. Производный индекс `.gitmark/` не включён в коммит — правило `AGENTS.md` «База знаний (OntoShip)» |
| К1.8 | Г4 | `tickets/invariant-marker-sources/01-evidence/g4-issue-closed.log` | `probe tickets/invariant-marker-sources/01-evidence/g4-issue-closed.log` | В логе проверка содержимого: `issues/40-invariant-markers-stale-specs.md` несёт строку `Статус: closed`, строка ишью 40 в `issues/README.md` несёт `— closed; метки:`, `docs/plans/README.md` содержит строку `- [invariant-marker-sources.md](invariant-marker-sources.md)`. Поле `upgrade:` спеки остаётся `none`, файлов версии и пакетов перехода в diff нет. К моменту сдачи тикета валидатор `--check` даёт код 0, все артефакты строк таблицы существуют и непусты, готовность к `--closure` подтверждена |

## Что не входит

Маркер `invariant:` в `tests/test_skill_to_tickets.py` на секцию
`docs/plans/evidence-verification.md#критерии-готовности`: её баннер
«Заменено.» называет заменённый фрагмент (чек-лист фазовых переходов), а
сама спека остаётся в корпусе закрытых контрактов — это частичный съём.
Маркеры `spec:` (включая 21 маркер на эти две вытесненные спеки и 5 на
`dsh-adaptation.md`), упоминания имён вытесненных спек внутри текста кода и
docstring вне позиции маркера, assertions и тексты тестов, скиллы и
`scripts/`, справочники и канон, вытесненные спеки, исторические тикеты и
их evidence, другие ишью, запись версии, живые модельные прогоны критика,
возврат двух черновиков будущих юнитов в `docs/plans/` и старт следующего
юнита до `unit: done` этой спеки.

## Разбор расхождений

Правило разбора — «Артефакт доказательства» в `docs/reference/testing.md`.
Логи прогонов прочитаны из файлов `01-evidence/`.

1. К1.3 (состав локатора до тире в одном маркере). В тесте
   `test_repo_managed_block_matches_the_init_block` старый локатор до тире
   включал отсылку к пункту старой спеки: путь, якорь и суффикс `(п. 6)`.
   При замене на живой носитель удалён весь старый локатор до тире вместе
   с суффиксом, чтобы он не ссылался на несуществующий пункт нового
   раздела. Текст после тире и следующие строки docstring побайтово равны
   базе. У остальных 21 маркера заменён только фрагмент `путь#якорь`.
   Проверка построчного сравнения с `HEAD` подтвердила: в девяти файлах
   изменено ровно 22 строки, все содержат `invariant:`, число строк в файлах
   не изменилось, изменений вне адресной части — 0
   (`g1-diff-and-guard.log`). Критерий выполнен, правка проверок не
   потребовалась.
2. Остальные критерии без расхождения ожидания и факта:
   - поиск старых адресов на базе дал 22 строки, после правки — 0 строк и
     код выхода 1 (`g1-inventory-base.log`, `g1-grep-after.log`);
   - все 22 заголовка носителей существуют, цитаты дословно найдены в
     теле названных разделов (`g1-mapping-table.md`);
   - `tests/test_traceability.py` — 5 passed, `test_skill_critic.py` —
     234 passed, девять файлов — 536 passed, полный набор — 1276 passed,
     формат спек и состояние юнитов — 19 passed; коды выхода 0
     (`g3-pytest.log`);
   - `git diff --name-only -- skills/ scripts/` пуст; индекс базы знаний
     пересобран, `lint --strict` чист и имеет код 0 (`g3-kb-lint.log`);
   - ишью 40 закрыто в файле и индексе, строка спеки в индексе планов имеет
     каноническую форму, `unit:` спеки остаётся `open` до финишной
     приёмки, `upgrade: none` не менялся (`g4-issue-closed.log`).

## Ревью-панель

Панель: reviewer-spec → cash-plan-high (`qwen-token-plan-deepseek/deepseek-v4.1-flash-1214`), high; reviewer-tests → cash-plan-high (`qwen-token-plan-deepseek/deepseek-v4.1-flash-1214`), high; reviewer-code → cash-plan-high (`qwen-token-plan-deepseek/deepseek-v4.1-flash-1214`), high; reviewer-kb — названный пропуск (пустая область).

Профиль `web`, раскладка `fresh-night` (пачка `fresh-night@9d72695214bd#6`,
`roles_check` без пробелов). Роли стартовали в одном сообщении, рассрочки
не было; пачка закрыта через `spawn_batch_end`. Маршрут `cash-plan-high` —
пиковая цель слотов панели на окне пика из раскладки, назначена `spawn_role`.
Паков не установлено (`.agents/packs/` отсутствует), ролей паков нет.

Вердикты ролей: `reviewer-spec` — принять (0 находок); `reviewer-code` —
принять (0 находок); `reviewer-tests` — вернуть (1 находка P1).
Пропуск `reviewer-kb`: в диапазоне `6461154..HEAD` изменены только тесты и
файлы `issues/` и `tickets/` (оба префикса в `exclude_prefixes`
`gitmark.scope.json` вне KB-корпуса) — изменённых документов KB нет.

Агрегат находок (дедуплицирован, один пункт):

1. P1 (`reviewer-tests`, 1 голос): `tickets/invariant-marker-sources/01-evidence/g1-mapping-table.md:18` —
   у 15 строк таблицы носитель `harnesses.md#что-это-значит-для-проекта` не
   содержит прямого запрета корней харнессов; норма живёт в разделе
   «Ограничения» спеки `review-config.md`.

Триаж и исход:
- P1 подтверждён основной сессией чтением первоисточника: раздел
  «Ограничения» `docs/plans/review-config.md` (`unit: done`,
  `status: active`; баннер частичного съёма снимает только схему `.agents/config.toml`
  в Г2/Г3 и бутстрап `init`, этот раздел не тронут) содержит прямую норму о
  запрете харнесс-корней в текстах скиллов.
- Правка выполнена в этом проходе, в рамках тикета: 15 маркеров в восьми
  файлах `tests/test_skill_*.py` переведены на
  `docs/plans/review-config.md#ограничения`; текст после тире неизменён,
  `test_install.py` остаётся на `harnesses.md#что-это-значит-для-проекта`.
  Таблица соответствия пересобрана и перепроверена по цитатам и заголовкам.
- Повторный прогон панели не делался (правило одного прогона). После правки
  перепрогнаны механические проверки: страж трассировки, точечный набор
  девяти файлов, полный `pytest`, формат и состояние юнитов, проверка diff
  строк и grep старых адресов — все зелёные (обновлённые логи в
  `01-evidence/`).
- Незакрытых P1/P2 после одного раунда правок нет. Зацепок P3 нет, реестр
  `leads.md` не заводится: открытых зацепок нет.

Метрики: осмотров панели 3 роли (1 пропуск по пустой области), раундов
правок по панели 1, обязательных находок P1/P2 1 (исправлена 1), зацепок P3 0,
перезапусков воркера 0 (исполнение в основной сессии), перезапусков ролей 0,
стоп-вопросов оператору 0.

## Проверки dev/prod и гейты пака

- Dev-окружение (изолированный worktree тикета): полный
  `python3 -m pytest -q` — 1276 passed, код 0; `gitmark.py lint --strict` —
  код 0 (`g3-pytest.log`, `g3-kb-lint.log`).
- Prod-проверки из спеки и тикета в том же чистом дереве worktree:
  точечный прогон девяти файлов — 536 passed, код 0; формат спек и
  состояние юнитов — 19 passed, код 0; страж трассировки — 5 passed, код 0;
  поиск старых адресов — пусто (код 1 grep); `test_skill_critic.py` —
  234 passed, `git diff` по `skills/` и `scripts/` пуст (`01-evidence/`).
  Внешнего канала поставки в продакшен юнит не объявляет: `upgrade: none`,
  меняются только тесты, документация и трекер. Пробела в prod-канале нет.
- Механические гейты паков: команды
  `python3 skills/pack/run_gates.py --stage pre-merge .` и
  `python3 skills/pack/run_gates.py --stage post-merge .` вывели
  «паков нет: гейтов 0» и вернули код 0. Установленных паков нет:
  «паков нет» — не «пак без гейтов». Значения `review_before_merge` нет,
  шаг после слияния паками не объявлен и фазой не исполняется.
- Автоприёмка тикета: критерии К1.1–К1.8 закрыты доказательствами в
  `01-evidence/`, панель после одного раунда правок без незакрытых P1/P2,
  проверки dev/prod зелёные, гейты паков — «паков нет», точки остановки из
  «Ограничений» спеки пройдены (проверка ниже). Тикет принят автоприёмкой
  до слияния.
- Точки остановки «Ограничений» спеки перед слиянием:
  - правило в живом носителе — подтверждено 22 цитатами в таблице К1.2;
  - вытесненные спеки и исторические тикеты/evidence — пустой diff
    (`git diff 6461154 -- docs/plans/harness-agnostic.md docs/plans/core-team-boundaries.md`,
    `git diff --name-only 6461154 -- tickets/` показывает только папку
    `tickets/invariant-marker-sources/`); `status:` закрытых спек не менялся;
  - новый механизм сканирования — не вводился (новых файлов `.py` в diff
    нет, проверка разовыми командами в evidence);
  - расхождения ожидания и факта — разобраны выше до merge;
  - следующий юнит — не стартует, черновики вне `docs/plans/` не тронуты.

Ссылки обзора: локальные
`refs/ontoship/review/invariant-marker-sources/01/base` и
`refs/ontoship/review/invariant-marker-sources/01/tip`. Диапазон обзора:
`git diff refs/ontoship/review/invariant-marker-sources/01/base..refs/ontoship/review/invariant-marker-sources/01/tip`
(то же, что `git diff 6461154..<коммит-ветки>`). Проектного артефакта
обзора шагом не объявлено (паков нет): пробел артефакта отсутствует.

