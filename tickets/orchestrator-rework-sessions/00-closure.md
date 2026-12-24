# 00-closure — закрытие юнита (--closure)

## Закрытие пунктов

| пункт | критерий | артефакт |
|---|---|---|
| Г1 | К1.1, К1.2, К1.4, К1.5, К4.2, К4.4 | tickets/orchestrator-rework-sessions/01-evidence/base-red.log, tickets/orchestrator-rework-sessions/01-evidence/g1-session-tests.log, tickets/orchestrator-rework-sessions/01-evidence/g2-restart-tests.log, tickets/orchestrator-rework-sessions/01-evidence/g5-closed-specs-revision.log, tickets/orchestrator-rework-sessions/04-evidence/probe-spawns-git.log, tickets/orchestrator-rework-sessions/04-evidence/probe-worker2-tools.log |
| Г2 | К1.3, К1.4, К4.3, К4.4 | tickets/orchestrator-rework-sessions/01-evidence/g2-packet-tests.log, tickets/orchestrator-rework-sessions/01-evidence/g2-restart-tests.log, tickets/orchestrator-rework-sessions/04-evidence/probe-packet.md, tickets/orchestrator-rework-sessions/04-evidence/probe-worker2-tools.log |
| Г3 | К2.1, К2.2, К2.3, К2.4, К2.5, К2.6 | tickets/orchestrator-rework-sessions/02-evidence/base-red.log, tickets/orchestrator-rework-sessions/02-evidence/g3-batch-tests.log, tickets/orchestrator-rework-sessions/02-evidence/g3-outcomes-tests.log, tickets/orchestrator-rework-sessions/02-evidence/g3-p3-round-tests.log, tickets/orchestrator-rework-sessions/02-evidence/g3-mutations.log, tickets/orchestrator-rework-sessions/02-evidence/g5-pytest.log |
| Г4 | К2.4, К3.1, К3.2, К3.3 | tickets/orchestrator-rework-sessions/02-evidence/g3-p3-round-tests.log, tickets/orchestrator-rework-sessions/03-evidence/base-red.log, tickets/orchestrator-rework-sessions/03-evidence/g4-review-tests.log, tickets/orchestrator-rework-sessions/03-evidence/g4-limits-tests.log |
| Г5 | К1.5, К1.6, К2.6, К3.4, К3.5 | tickets/orchestrator-rework-sessions/01-evidence/g5-closed-specs-revision.log, tickets/orchestrator-rework-sessions/01-evidence/g5-pytest.log, tickets/orchestrator-rework-sessions/02-evidence/g5-pytest.log, tickets/orchestrator-rework-sessions/03-evidence/g5-sync-and-ref-check.log, tickets/orchestrator-rework-sessions/03-evidence/g5-full-gates.log |
| Г6 | К4.1, К4.2, К4.3, К4.4, К4.5 | tickets/orchestrator-rework-sessions/04-evidence/probe-host-smoke.log, tickets/orchestrator-rework-sessions/04-evidence/probe-spawns-git.log, tickets/orchestrator-rework-sessions/04-evidence/probe-packet.md, tickets/orchestrator-rework-sessions/04-evidence/probe-worker2-tools.log, tickets/orchestrator-rework-sessions/04-evidence/probe-usage-cleanup.log |
| Г7 | К4.6 | tickets/orchestrator-rework-sessions/04-evidence/g7-ledger-gate.log |

## Нарушения

нарушений нет

## Доказательства проб, версии и выпуска

- Тикеты юнита (все влиты в `main`, строки `Статус: влит` в файлах):
  [01](01-session-per-round-packet.md), [02](02-panel-batches-p3-outcomes.md),
  [03](03-review-refusal-loop-gates.md), [04](04-live-probe-version-record.md).
- Живая проба двух раундов (Г6): `04-evidence/probe-host-smoke.log`,
  `04-evidence/probe-spawns-git.log`, `04-evidence/probe-packet.md`,
  `04-evidence/probe-worker2-tools.log`, `04-evidence/probe-usage-cleanup.log`,
  `04-evidence/probe-cleanup.log`.
- Запись версии в реестре (Г7, `v3.6.0`): `upgrade/ledger.yaml` и
  `04-evidence/g7-ledger-gate.log` (красный прогон до тега с кодом 2 и
  причиной «тега v3.6.0 нет в git»).
- Гейт и проба выпуска `v3.6.0`: `04-evidence/release-gate.log` (тег
  `v3.6.0`, `HEAD` `e236db8`, `verify: ok` код 0 и сверка `ls-remote` после
  пуша) и `04-evidence/tag-probe.log` (проверка `--check` = `check: ok`,
  1285 passed из клона тега, линт KB и формат планов код 0).
