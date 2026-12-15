# Т10 — Выпуск v1.0.0

Блокеры: 09.

Зачем: выпуск связывает юнит с версией: запись в реестре перечисляет
пакеты перехода, гейт зелёный, тег стоит на tip. Это происходит до живого
догона.

## Демо-путь

Запись `v1.0.0` с тремя пакетами уже внесена срезом пакетов;
выпуск проверяет её гейтом и ставит тег.
`upgrade verify --release` зелёный. Тег `v1.0.0` стоит на tip целевой
ветки; `git rev-parse v1.0.0` совпадает с `git rev-parse HEAD`;
`ls-remote` показывает тег, если remote есть. `release` читает
`docs/reference/versioning.md`.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К10.1 | Г10 | `tickets/upgrade-engine/10-evidence/ledger-entry.log` | `probe tickets/upgrade-engine/10-evidence/ledger-entry.log` | запись `v1.0.0` в `upgrade/ledger.yaml` перечисляет пакеты юнита; `upgrade verify --release` зелёный |
| К10.2 | Г10 | `tickets/upgrade-engine/10-evidence/tag.log` | `probe tickets/upgrade-engine/10-evidence/tag.log` | тег `v1.0.0` стоит на tip целевой ветки; `git rev-parse v1.0.0` равен tip; `git tag -l` его видит; `release` читает `docs/reference/versioning.md` |

## Доказательства

| Критерий | Артефакт | Чем доказано |
|---|---|---|
| К10.1 | `10-evidence/ledger-entry.log` | запись `v1.0.0` перечисляет `continue-state`, `roles-layout`, `kb-dry-contract`; `verify --release` — `verify: ok`, exit 0; фикстура `example` перенесена в `upgrade/engine/testdata/example`, каталог боевых пакетов чист |
| К10.2 | `10-evidence/tag.log` | тег `v1.0.0` на целевом коммите: `git rev-parse v1.0.0` равен `git rev-parse HEAD`, `git tag -l` видит тег, `ls-remote` показывает его; `release` читает `docs/reference/versioning.md` |
| — | `10-evidence/base-check.log` | красная база `dae498a`: `verify --release` называет `пакет-сирота: example` и выходит с кодом 2 |
| — | `10-evidence/suite.log` | `go test`, `go vet`, полный `pytest` — 1105 passed, `gitmark index` и `lint --strict` |

## Разбор расхождений

- **Пакет-сирота `example`.** Это фикстура валидатора Т02, а не переход и не
  запись реестра; в `packages` без записи она краснила гейт выпуска.
  Фикстура перенесена в `upgrade/engine/testdata/example`; тесты движка и
  `test_upgrade_ledger.py` читают новый путь и больше не исключают
  `example` из проверки сирот. Запись `v1.0.0` не менялась.
- **Порядок выпуска.** Тег ставится на tip `main` после merge и review;
  `tag.log` снимается в этот момент с дерева тега, затем фиксируется в
  тикете. До merge тега нет, поэтому артефакт К10.2 закрывается на
  целевом коммите, а не в worktree.

Панель: reviewer-spec → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-tests → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-code → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-kb → q38 (qwen-token-plan/qwen3.8-flash), xhigh.

Статус: влит 2026-12-15.
