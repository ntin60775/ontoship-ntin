# Т02 — Манифест пакета и валидатор

Блокеры: 01.

Зачем: переходы сейчас живут прозой, а движку нужны данные: пакет с
условием применимости, шагами и проверяемыми ожиданиями. Валидатор —
первый вертикальный срез CLI: без него нельзя портировать переходы.

## Демо-путь

`upgrade/engine` собирается как Go-модуль. `upgrade verify --package <id>`
принимает пример-пакет из `upgrade/packages/` и отказывает манифесту с
битым полем или шагом без `expect` (exit 2, причина названа). Схема
манифеста (`id`, `to`, `applies_when`, `on_inapplicable`, `steps` с
`expect` и `evidence`) и контрактные тесты — в движке; `go test ./...`
зелёный.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К2.1 | Г3 | `tickets/upgrade-engine/02-evidence/go-test.log` | `probe tickets/upgrade-engine/02-evidence/go-test.log` | `go test ./...` в `upgrade/engine` зелёный; контрактные тесты отвергают битый манифест и шаг без `expect` |
| К2.2 | Г3 | `tickets/upgrade-engine/02-evidence/example-package.log` | `probe tickets/upgrade-engine/02-evidence/example-package.log` | пример-пакет лежит в `upgrade/packages/<id>/manifest.yaml` с полями `id`, `to`, `applies_when`, `on_inapplicable`, `steps` (`run`, `check`, `ask`, `agent`), у шага есть `expect` и `evidence`; `upgrade verify --package <id>` даёт exit 0 |
| К2.3 | Г3 | `tickets/upgrade-engine/02-evidence/refusal.log` | `probe tickets/upgrade-engine/02-evidence/refusal.log` | на манифесте с шагом без `expect` и на битом манифесте `upgrade verify --package` — exit 2, причина названа |

## Разбор расхождений

- `tests/test_upgrade_ledger.py::test_ledger_shape_and_base` покраснел
  после добавления `upgrade/packages/example`: тест проверял фактический
  каталог пакетов на сирот, а запись версии `v1.0.0` появляется только в
  тикете 08. Пакеты не к чему привязать до первой записи реестра, поэтому
  сирота и пустой каталог доказываются фикстурой К1.4, а реальный каталог
  сверяется с записями, когда они есть; `example` — пример-пакет
  валидатора, не переход. Лог правки — `02-evidence/pytest-ledger.log`.

Статус: влит 2026-12-15.
