Приписка ревизии legacy (2026-11-25, решение оператора — установщик сам
сносит legacy-симлинки на продюсера; тикет
[norm-fixes/08](../../tickets/norm-fixes/08-installer-legacy-cleanup.md)).
Решение 5 читается так: install-режимы печатают `removed legacy`,
dry-run зеркалит `would remove legacy`; `--check` по-прежнему предупреждает
и не пишет.
