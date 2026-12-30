# Ишью — локальный трекер

Ишью — отдельный запрос на улучшение или дефект вне среза юнита. Источник истины — этот каталог: markdown под git. Платформенные ишью (GitHub, GitLab, Bitbucket) — опциональная проекция при наличии remote, не второй источник; ветки «если remote иначе» нет.

## Файл

Один ишью — один файл `issues/NN-<slug>.md`: `NN` — номер в трекере, `<slug>` — короткое имя через дефис. Новый ишью берёт следующий свободный номер; платформенный номер на имя файла не влияет — он живёт в шапке. Шапка после заголовка:

- `Статус:` — `open` или `closed`;
- `Метки:` — через запятую; нет меток — `—`;
- `Источник:` — отчёт, тикет, сессия или `GitHub #N`;
- `Проекция:` — URL платформенного ишью; нет проекции — `—`.

Тело — что не так и что сделать; ссылка на доказательство вместо пересказа. Вложения ишью (черновики, снимки, журналы проб) кладутся в каталог `issues/NN-<slug>/` рядом с файлом. Отдельной строки в индексе эти каталоги не получают. Сам файл ишью ссылается на нужные вложения.

## Индекс

Одна строка на файл: `- [NN — заголовок](NN-slug.md) — open; метки: bug`. Новый ишью добавляет строку; закрытие меняет статус в файле и в строке.

## Распределение открытых ишью по юнитам и порядок работ

Срез решений оператора 2026-12-30. Открыто восемь ишью: 24, 34, 47–52. Одно ишью не обязано идти отдельным юнитом. Юнит — одна спека с одной связной целью. План, который идёт одним проходом, на тикеты не режется (`docs/decisions/ontoship-core.md`, строки 102–105).

В OntoShip заводятся четыре юнита: два крупных с нарезкой (`honest-gates` и `lean-context`) и два малых одним проходом без тикетов (`tokencost-tool` и `role-timeout-layout`). Имя юнита — это `slug` спеки `docs/plans/<slug>.md`, ветки и worktree `.agents/worktrees/<slug>`.

- **`honest-gates` — честные гейты до панели и до подписи.** Включает `48` целиком, `50` целиком и основную часть `51` (все части, кроме одной строки шаблона `init` — части 3 п. 2). Стартует сразу. Тикеты идут последовательно в одной ветке юнита в порядке сначала `48`, затем `50`, затем основная часть `51` (всего ориентир 4–5 вертикальных тикетов при нарезке). После закрытия юнита `honest-gates` в статус `closed` переводятся ишью `48` и `50`. Ишью `51` остаётся `open` до закрытия юнита `lean-context`.
- **`lean-context` — контекст оркестратора и блок `init`.** Включает активный объём `52` (тематические части A–F, нарезаются в 4–5 вертикальных тикетов), `49` целиком и одну строку нейтральных вариантов из `51` (часть 3 п. 2). Стартует строго после закрытия юнита `honest-gates`: использует его функцию `parse_blockers` и уже влитые тексты скиллов. Блок `init` правится только здесь и один раз. После закрытия юнита `lean-context` в статус `closed` переводятся ишью `49`, `51` и `52` (по активному объёму). Вопросы отложенного блока `52` после отчёта `34` оформляются отдельными новыми ишью по решению оператора.
- **`tokencost-tool` — инструмент замера контекста.** Включает `47` целиком. Малый юнит одним проходом без нарезки на тикеты. Стартует сразу параллельно с юнитом `honest-gates` — общих файлов нет. После закрытия юнита `tokencost-tool` переводится в `closed` ишью `47`. Целевой срок завершения — до старта юнита `lean-context`, чтобы базовый замер «до» опирался на журналы до правок оркестратора.
- **`role-timeout-layout` — срок жизни роли в плагине OntoShip.** Включает часть OntoShip из ишью `24` (`timeoutMs` в раскладке, передача в `spawn_role`, показ в `roles_check`). Малый юнит одним проходом без нарезки. Идёт параллельно с юнитом `honest-gates`, но заканчивается до старта тикета юнита `honest-gates`, который правит `plugins/dsh-ontoship/src/host.ts`.

Вне юнитов OntoShip:

- Часть `24` в ядре DSH (`subagent-lifetime-timeout`) выполняется отдельной задачей в репозитории `deepseek-harness` по его регламенту, без спеки юнита OntoShip. Стартует сразу. Ишью `24` переводится в `closed` только когда поставлены обе части: ядро DSH и плагин (юнит `role-timeout-layout`).
- Ишью `34` выполняется как аналитический проход `gate-evals-study` по прямой команде оператора — без юнита и без нарезки. Это отчёт для решения человека, а не изменение метода. Старт — после готовности юнита `tokencost-tool` и слияния юнита `honest-gates`. Завершение обязательно до любых новых работ по сокращению панели или критика. После отчёта нужные решения оформляются новыми ишью.

Итого одновременно на старте идут четыре ветки: ядро DSH (`subagent-lifetime-timeout`), юнит `honest-gates`, юнит `tokencost-tool` и юнит `role-timeout-layout`. Затем юнит `honest-gates` продолжается последовательно до конца, после него идёт юнит `lean-context`. Исследование `gate-evals-study` (ишью `34`) идёт по готовности `tokencost-tool` и слияния `honest-gates`.

## Ишью
- [01 — gitmark: корпус линта берёт не-KB markdown — 19 ERR I4 и 119 WARN I5 в consumer-репозитории](01-gitmark-corpus-non-kb-markdown.md) — closed; метки: —
- [02 — init: новые файлы без завершающего перевода строки (рецидив исполнения)](02-init-new-file-trailing-newline.md) — closed; метки: —
- [03 — Контракт акта deliver: from без прежней записи, followup на свежей поставке](03-deliver-act-contract.md) — closed; метки: —
- [04 — install.sh --copy --pack: копия пака несёт .git источника — ложный «copy differs» и вложенный репозиторий](04-pack-copy-nested-git.md) — closed; метки: —
- [05 — init: шаблоны блока AGENTS.md и скелета continue.md ломают verify-md-wrap в DSH-проектах](05-init-block-wrap-md-wrap.md) — closed; метки: bug
- [06 — continue.md разрастается в хронику: скелет init предписывает закрытые юниты, у файла нет владельца](06-continue-runbook-chronicle.md) — closed; метки: bug, documentation
- [07 — Матрица ролей: перевести GLM-маршрут на glm-5.4](07-role-matrix-glm-5-4.md) — closed; метки: enhancement
- [08 — Человечная читаемость вопросов на подтверждение (ask-инструмент)](08-ask-question-readability.md) — closed; метки: enhancement
- [09 — закрытые спеки зовут удалённый `docs/ops/continue.md`](09-dead-continue-md-pointers.md) — closed; метки: documentation
- [10 — dsh-adaptation: «стандартная раскладка» маршрутов против живого реестра](10-role-layout-divergence.md) — closed; метки: bug, documentation
- [11 — партия A: вне-канонические разделы](11-batch-a-extra-sections.md) — closed; метки: documentation
- [12 — harnesses.md: датированная пометка о ревизии legacy-архива](12-harnesses-dated-note.md) — closed; метки: documentation
- [13 — спека dry-contract: вне-канонические разделы «Термины» и «Цена доказательства»](13-unit-spec-extra-section.md) — closed; метки: documentation
- [14 — Устаревшие утверждения «ядро — шесть» в закрытых планах](14-stale-core-six-claims.md) — closed; метки: docs, roles
- [15 — pytest в корне собирает `tests/` из `.agents/worktrees`](15-pytest-worktree-collection.md) — closed; метки: bug, tests
- [16 — Миграция старых юнитов без спеки: cli-utf8, norm-fixes, team-profiles](16-old-unit-spec-migration.md) — closed; метки: documentation, migration
- [17 — Валидатор формата спеки: разделы, канонные имена, запрет дат](17-plan-format-validator.md) — closed; метки: documentation, tests, migration
- [18 — install.sh `--check` не видит сломанный pytest-конфиг потребителя](18-deploy-pytest-config-warning.md) — closed; метки: deploy, tests
- [19 — Матрица маршрутов: документация описывает новую политику, код — старую](19-matrix-route-policy-gap.md) — closed; метки: bug, documentation, roles
- [20 — grilling: факт-чек перед план-гейтом не требует первоисточника](20-grilling-fact-check.md) — closed; метки: documentation, tests
- [21 — critic: повтор первого прохода без нового подтверждения оператора](21-critic-first-pass-repeat.md) — closed; метки: documentation, tests
- [22 — Справочники ship и pack не указывают блок «Форма ask-вопроса»](22-ask-form-reference-pointers.md) — closed; метки: —
- [23 — Сообщения оператору читаются с первого взгляда](23-operator-message-readability.md) — closed; метки: enhancement
- [24 — Таймаут субагента: механический предел времени жизни](24-subagent-lifetime-timeout.md) — open; метки: enhancement, roles
- [25 — upgrade-engine: тест цепочки ждёт v1.0.0 при цели v1.2.0](25-upgrade-engine-stale-target-test.md) — closed; метки: bug, tests
- [26 — `verify --release` не краснеет от записи реестра без git-тега](26-release-gate-record-without-tag.md) — closed; метки: bug, tests
- [27 — Корпус: четыре старых контракта противоречат канону — приёмка, chain, критик, маршрут роли](27-corpus-stale-contracts.md) — closed; метки: documentation, critic
- [28 — Текст оператору: одно правило в корне проекта и проверка на реальном сбое](28-operator-text-one-rule.md) — closed; метки: enhancement, documentation
- [29 — DSH-only: снять ZCode/Qoder legacy и старые планы с контракта](29-dsh-only.md) — closed; метки: documentation, tests
- [30 — Архив: проверка ясности свежим читателем](30-reader-clarity-archive.md) — closed; метки: enhancement, archive
- [31 — roles-layout: seed перезаписывает живую раскладку матрицей, а матрица знает только fresh и crisis](31-roles-layout-seed-destroys-live-layouts.md) — closed; метки: bug
- [32 — cross-project: kb-plan-format останавливает обновление — планы МОПЭД не на формате](32-cross-project-kb-plan-format.md) — closed; метки: bug, documentation, migration
- [33 — layouts.example.yaml: снять шаблон раскладки, создание раскладки — панелью](33-layout-template-removal.md) — closed; метки: enhancement, roles
- [34 — Evals гейтов: находки, стоимость, что поймали бы без них](34-gate-evals.md) — open; метки: enhancement, evals
- [35 — ask-вопрос: механический гейт формата в плагине OntoShip](35-ask-format-gate.md) — closed; метки: enhancement, ask-tool
- [36 — Post-merge проверка и точка обзора кода: хук, base/tip refs, режимы оркестратора](36-post-merge-check-review-point.md) — closed; метки: enhancement
- [37 — Переход на УТР: проверка проектов-потребителей и миграция языковых правил](37-utr-consumer-rule-migration.md) — closed; метки: documentation, migration
- [38 — 1С: post-merge обновление основной тестовой ИБ в контракте ship и проверка в приёмке](38-post-merge-main-ib-update.md) — closed; метки: enhancement
- [39 — Роль UI-тестера в ship-флоу: сценарии на этапе тикета и ручной проход](39-ui-tester-ship-flow.md) — closed; метки: enhancement, roles, tests
- [40 — invariant-маркеры тестов ведут на вытесненные спеки](40-invariant-markers-stale-specs.md) — closed; метки: documentation, tests
- [41 — Архитектор и границы ответственности в OntoShip](41-architecture-owner.md) — closed; метки: enhancement, roles
- [42 — Оркестратор: новая сессия воркера на пачку доработок и регламент стартового контекста](42-orchestrator-rework-fresh-session.md) — closed; метки: enhancement, orchestrator, roles
- [43 — Worktree на юнит вместо worktree на каждый тикет: пересмотр модели изоляции](43-unit-worktree.md) — closed; метки: enhancement, orchestrator
- [44 — validate_criteria и норма нарезки сводят проверку к red→green на базе вне target-тестов](44-criteria-validator-red-on-base-scope.md) — closed; метки: bug, tests
- [45 — spawn_role всегда читает живую раскладку, инструменты пачки снимаются](45-spawn-role-fresh-layout.md) — closed; метки: bug, roles
- [46 — Мёртвый экспорт `refuseNotConfigured` в `src/loader.ts` плагина](46-dead-refuse-not-configured-export.md) — closed; метки: cleanup, plugin
- [47 — Волна 1 contour-lab: замер стоимости контекста субагентов по журналам DSH](47-wave1-role-context-measurement.md) — open; метки: enhancement, tokenomics, contour-lab
- [48 — Волна 2 contour-lab: честные вердикты validate_criteria, planformat и run_gates](48-wave2-criteria-and-pack-gates-honesty.md) — open; метки: bug, tests, gates, contour-lab
- [49 — Волна 3 contour-lab: сжатие блока AGENTS шаблона init и ритуала map базы знаний](49-wave3-init-block-and-kb-ritual-slim.md) — open; метки: enhancement, tokenomics, documentation, contour-lab
- [50 — Волна 4 contour-lab: механический гейт диффа в паке и чистые зоны ревью панели](50-wave4-pack-mechanical-diff-gate.md) — open; метки: enhancement, gates, pack, contour-lab
- [51 — Волна 5 contour-lab: механический гейт до панели и подписи, нейтральные варианты](51-wave5-mechanical-gate-before-panel-and-human.md) — open; метки: enhancement, quality, gates, ask-tool, contour-lab
- [52 — Волна 6 contour-lab: стоимость оркестратора, панели и размер тикета](52-wave6-orchestrator-and-panel-slim.md) — open; метки: enhancement, tokenomics, orchestrator, roles, critic, contour-lab
