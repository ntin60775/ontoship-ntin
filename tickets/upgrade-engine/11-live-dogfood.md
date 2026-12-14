# Т11 — Живой догон erp-demo

Блокеры: 10.

Зачем: движок и пакеты проверены на снимке; живой проект доказывает догон
на настоящем дереве с чужими правками и без remote.

## Демо-путь

На `erp-demo` (`v0.8.0-131`, copy, remote нет): `status` называет
неизвестную версию, дрейф (10 скиллов, `migrate` missing) и
неприменимость трёх пакетов; `apply` включает ask на удаление дрейфа,
ставит ядро, исполняет бриф `init`, пишет печать `v1.0.0` и акт
`upgrade`; `verify` зелёный, повтор — no-op. Пробел назван: пакеты на этой
цели неприменимы (0 закрытых спек), их прогоняет снимок Г7.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К11.1 | Г9 | `tickets/upgrade-engine/11-evidence/erp-status.log` | `probe tickets/upgrade-engine/11-evidence/erp-status.log` | `status` на `erp-demo`: версия неизвестна, дрейф (10 скиллов, `migrate` missing), три пакета неприменимы; пробел назван |
| К11.2 | Г9 | `tickets/upgrade-engine/11-evidence/erp-apply.log` | `probe tickets/upgrade-engine/11-evidence/erp-apply.log` | `apply`: ask на удаление дрейфа, поставлено ядро, исполнен бриф `init`, записаны печать `v1.0.0` и акт `upgrade` |
| К11.3 | Г9 | `tickets/upgrade-engine/11-evidence/erp-verify.log` | `probe tickets/upgrade-engine/11-evidence/erp-verify.log` | `verify` зелёный; повторный прогон — no-op; `git log` потребителя показывает коммиты догона |
