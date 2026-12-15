# Т09 — deliver на движке

Блокеры: 08.

Зачем: протокол `deliver` — единственный вход обновления для парка. Пока
он описывает шаги руками, движок не единственный путь; действие `update`
выводится, а акт пишет движок.

## Демо-путь

`skills/deliver/SKILL.md`: путь обновления — `upgrade apply` с
исполнением брифов и ask'ов; раскатка не меняется; шаги пакетов не
дублируются; действия `update` в тексте нет. Контрактные тесты зелёные.
В четырёх закрытых спеках (`deliver.md`, `dry-contract.md`,
`continue-removal.md`, `delegation-presets.md`) стоят пометки
«Заменено.». Движок пишет акт `upgrade` в `.agents/registry.local.json`
под `flock`; схема реестра не ломается (`action` — свободная строка,
`planned` — значение `state`).

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К9.1 | Г8 | `tickets/upgrade-engine/09-evidence/deliver-protocol.log` | `probe tickets/upgrade-engine/09-evidence/deliver-protocol.log` | протокол `deliver`: обновление — `upgrade apply` с брифами и ask'ами; раскатка не меняется; шаги пакетов в тексте не повторяются; действия `update` нет |
| К9.2 | Г8 | `tickets/upgrade-engine/09-evidence/deliver-tests.log` | `pytest tests/test_skill_deliver.py::test_deliver_update_calls_engine` | контрактный тест зелёный: обновление зовёт движок, раскатка — нет; шагов пакета в тексте нет; действия `update` нет |
| К9.3 | Г8 | `tickets/upgrade-engine/09-evidence/replacement-marks.log` | `probe tickets/upgrade-engine/09-evidence/replacement-marks.log` | пометки «Заменено.» стоят в четырёх спеках: `deliver.md` (действие `update`, `deployed.json`), `dry-contract.md` (решение 6, рамки), `continue-removal.md` (Г6–Г7), `delegation-presets.md` (Г11) |
| К9.4 | Г8 | `tickets/upgrade-engine/09-evidence/act-upgrade.log` | `probe tickets/upgrade-engine/09-evidence/act-upgrade.log` | движок пишет акт `upgrade` в `.agents/registry.local.json` под `flock`, с профилем, раскладкой и результатом `roles_check`; схема реестра не изменена |
| К9.5 | Г8 | `tickets/upgrade-engine/09-evidence/deliver-pin.log` | `pytest tests/test_no_session_state.py::test_deliver_mentions_file_once` | после перевода обновления на движок пин правила упоминания файла состояния остаётся зелёным |

## Доказательства

| Критерий | Артефакт | Чем доказано |
|---|---|---|
| К9.1 | `09-evidence/deliver-protocol.log` | протокол `deliver`: ветка по `.agents/skills`, обновление — `upgrade apply` с брифами и ask'ами, движок пишет акт `upgrade`, шаги пакетов не повторяются, действия `update` нет; раскатка и её акт `rollout` на месте |
| К9.2 | `09-evidence/deliver-tests.log` | `pytest tests/test_skill_deliver.py::test_deliver_update_calls_engine` — 1 passed; мутации контракта (вызов движка, бриф, акт, действие `update`, шаг пакета) краснят проверку |
| К9.3 | `09-evidence/replacement-marks.log` | пометки «Заменено.» в четырёх спеках: `deliver.md`, `dry-contract.md`, `continue-removal.md`, `delegation-presets.md` |
| К9.4 | `09-evidence/act-upgrade.log` | движок пишет акт `upgrade` в `.agents/registry.local.json` под замком `<файл>.lock`; акт несёт профиль `web`, раскладку `crisis`, результат `roles_check: gaps: none`, `from`/`to` и followup свежей сессии; валидатор `consumer-registry/1` зелёный, `cmp` схемы до/после равен; тест удержания `flock` в `upgrade/engine/registry_test.go` |
| К9.5 | `09-evidence/deliver-pin.log` | `pytest tests/test_no_session_state.py::test_deliver_mentions_file_once` — 1 passed |
| — | `09-evidence/base-check.log` | красная база `1811bd0`: новый контракт `deliver` падает, писателя акта в движке базы нет |
| — | `09-evidence/suite.log` | `go test`, `go vet`, полный `pytest`, `gitmark index` и `lint --strict` |

## Разбор расхождений

- **Профиль, раскладка и `roles_check` у акта.** Движок не вызывает
  хост-инструмент `roles_check`; факты даёт вызывающая сессия. Сессия
  исполняет бриф `init`, проставляет активную раскладку в печать и
  передаёт профиль и результат `roles_check` флагами `--profile` и
  `--roles-check` на завершающем `--resume`. Без них или с `layout:
  unknown` движок останавливает прогон до записи акта и не закрывает
  журнал: шаги уже могли изменить дерево, пакетные коммиты остаются,
  повторный `--resume` с фактами завершает прогон. Сам акт пишется после
  коммита печати, как требует runbook; отказ оператора на ask пишет акт
  с `result: failed` и не сдвигает версию потребителя. Состав назван в
  протоколе `deliver`, брифе `init` и runbook `docs/ops/upgrade.md`.
- **Реестр потребителей.** Схема `consumer-registry/1` не менялась:
  `action` — свободная строка, `planned` — значение `state`; акт
  `upgrade` проходит валидатор бандла. Реестра нет — движок его не
  заводит, акт не пишется и пробел назван в ответе; потребитель в
  существующем реестре не найден — тот же названный пробел, запись в
  реестр не выдумывается. Старт ведения — шаг протокола `deliver` по
  правилам бандла до `upgrade apply`.
- **Пометки замены.** Уже стоят в четырёх спеках коммитом гейта
  `96ac3c9`; срез Т09 их сохраняет и перепроверяет, закрытый текст не
  переписывает.

Панель: reviewer-spec → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-tests → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-code → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-kb → q38 (qwen-token-plan/qwen3.8-flash), xhigh.

Статус: влит 2026-12-15.
