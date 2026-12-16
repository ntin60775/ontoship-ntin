# Т02 — движок, документы, выпуск v3.0.1 и живой прогон до стопа

Блокеры: 01.
Статус: влит 2026-12-17.

Зачем: после исправления пакета открытый прогон `cross-project` нужно
продолжать безопасно: движок не должен принимать чужие правки на
`--resume` и сносить чужие коммиты через `--abort`, а документы и выпуск
должны закрепить новый контракт. Живой прогон проходит `roles-layout` и
останавливается на содержании KB потребителя — это отдельный ишью 32.

## Демо-путь

Go-тесты движка показывают: упавший и агентский шаг попадают в
`Touched`, `--resume` пропускает только свои изменения, `--abort`
отказывает при ушедшей голове и старом журнале, успех очищает
`Failed`, лишний шаг манифеста — стоп. Закрытые спеки несут точечные
пометки, `docs/ops/upgrade.md` описывает живой файл как источник, тесты
пакета трассированы на новую спеку. `upgrade/ledger.yaml` несёт запись
`v3.0.1`, `verify --release` зелёный, тег стоит на tip и запушен. После
этого `upgrade apply --resume` в `cross-project` проходит
`roles-layout`: живой файл байтово тот же, `.agents/config.toml` снят;
дальше прогон останавливается на `kb-plan-format` с названной причиной.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К2.1 | Г4 | `tickets/roles-layout-live-source/02-evidence/manifest-guard.log` | `probe tickets/roles-layout-live-source/02-evidence/manifest-guard.log` | манифест `roles-layout` с тремя шагами `check/copy/seed` и открытый журнал с теми же индексами проходят; манифест с четвёртым шагом `stepsOf` отвергает с названной причиной |
| К2.2 | Г5 | `tickets/roles-layout-live-source/02-evidence/engine.log` | `probe tickets/roles-layout-live-source/02-evidence/engine.log` | `go test ./...` в `upgrade/engine` зелёный; тесты показывают `Touched` для упавшего и агентского шага, свой-только `--resume`, отказ `--abort` при ушедшей голове и старом журнале, сброс при своей голове, очистку `Failed` |
| К2.3 | Г6 | `tickets/roles-layout-live-source/02-evidence/docs.log` | `probe tickets/roles-layout-live-source/02-evidence/docs.log` | `upgrade-engine.md`, `plan-format.md`, `delegation-presets.md`, `upgrade-package-kinds.md` несут названные пометки и оговорку об исключении; `docs/ops/upgrade.md` описывает живой файл как источник; маркеры тестов трассированы на эту спеку; `planformat check .` и `gitmark.py lint --strict` зелёные |
| К2.4 | Г6 | `tickets/roles-layout-live-source/02-evidence/release.log` | `probe tickets/roles-layout-live-source/02-evidence/release.log` | `upgrade/ledger.yaml` несёт запись `v3.0.1` с `packages: []` и причиной; `upgrade verify --release` — `verify: ok`; тег на tip ветки; `git ls-remote --tags origin v3.0.1` равен локальному тегу |
| К2.5 | Г7 | `tickets/roles-layout-live-source/02-evidence/live.log` | `probe tickets/roles-layout-live-source/02-evidence/live.log` | `upgrade apply --resume --consumer <cross-project>` проходит `roles-layout`: `sha256sum` живого файла до и после равны, `.agents/config.toml` снят; дальше стоп на `kb-plan-format` с названной причиной, журнал остаётся `finished: false`, печать и акт не пишутся |

## Разбор расхождений

- Живой прогон не закрывается: `kb-plan-format` требует ручной миграции
  планов потребителя; это ишью 32, не дефект пакета.
- Старый журнал без записанной головы `--abort` не откатывает; это
  принятый предел, названный в Г5 и решениях.
- Матрица и её расхождение с документацией остаются ишью 19.
- Правки движка ограничены названными шестью местами; переписывания
  механизма продолжения и других пакетов нет.

Панель: `reviewer-spec → cash-latest-high, high`; `reviewer-tests →
cash-latest-high, high`; `reviewer-code → cash-latest-high, high`;
`reviewer-kb → q38, medium`.

Ревью-панель: `reviewer-spec` и `reviewer-tests` вернули P2 — нет теста
resume на открытом журнале из трёх шагов, нет теста четвёртого шага,
`engine.log` без имён тестов, `docs.log` без маркеров и живого файла,
краснота на базе не показана. Добавлены тесты трёх и четырёх шагов,
`engine.log` с `-v`, `docs.log` с маркерами и хешем живого файла,
`red-base.log` заново; `--resume` агентского брифа считает его вывод
своим — это решение спеки, а не тихий обход. `reviewer-code` принял с P3:
дубль текста отказа и проверка только числа шагов — текст сведён, тип
шага сверяется с тестом. `reviewer-kb` вернул P1/P2/P3 — пометка в
`upgrade-engine.md` расширена на решение 11 (`--resume`, `--abort`,
копии), уточнено «матрица — шаблон первого старта», исключение
`plan-format.md` описывает `applies_when` и ожидания шагов; тег и
`release.log`/`live.log` закрыты выпуском v3.0.1 и живым прогоном. Открытых P1/P2 в коде и документах нет.
