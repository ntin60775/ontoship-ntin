# Т05 — Поставка шагами

Блокеры: 04.

Зачем: обновление должно исполнять поставку ядра и первичную настройку как
шаги движка, а не как советы в прозе. `init` требует хост-плагин и
покрытие ролей, поэтому идёт брифом вызывающей сессии, а не исполнением
Go-бинарника.

## Демо-путь

`upgrade apply` на фикстуре исполняет `scripts/install.sh` как шаг `run`
и отдаёт `init` брифом `agent`: в брифе названы проверки `spawn_role`,
`spawn_batch_begin`, `spawn_batch_end`, `roles_check` и покрытие ролей,
код выхода 4. На фикстуре без плагина или с пробелом покрытия — стоп с
названной причиной. Повтор на уже обновлённом проекте — no-op;
`--dry-run` называет шаги без исполнения.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К5.1 | Г6 | `tickets/upgrade-engine/05-evidence/install-step.log` | `probe tickets/upgrade-engine/05-evidence/install-step.log` | `apply` исполняет `scripts/install.sh` как шаг `run`; установленная фикстура несёт ядро |
| К5.2 | Г6 | `tickets/upgrade-engine/05-evidence/init-brief.log` | `probe tickets/upgrade-engine/05-evidence/init-brief.log` | `init` идёт шагом `agent`, бриф называет проверки `spawn_role`, `spawn_batch_begin`, `spawn_batch_end`, `roles_check` и покрытие ролей; код выхода 4 |
| К5.3 | Г6 | `tickets/upgrade-engine/05-evidence/plugin-refusal.log` | `probe tickets/upgrade-engine/05-evidence/plugin-refusal.log` | фикстура отказа плагина даёт бриф с названной причиной и стоп, а не молчание; пробел покрытия ролей назван так же |
| К5.4 | Г6 | `tickets/upgrade-engine/05-evidence/dry-run-repeat.log` | `probe tickets/upgrade-engine/05-evidence/dry-run-repeat.log` | `--dry-run` называет шаги без исполнения; повтор на целевом состоянии — no-op |
