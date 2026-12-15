# Т11 — Живой догон erp-demo

Блокеры: 10.

Зачем: движок и пакеты проверены на снимке; живой проект доказывает догон
на настоящем дереве с чужими правками и без remote.

## Демо-путь

На `erp-demo` (`v0.8.0-131`, copy, remote нет): `status` называет
неизвестную версию и «дрейф: не вычислим» (решение 12),
`scripts/install.sh --check` называет 9 дрейфующих скиллов (`migrate`
выведен в Т08 и целью `v1.0.0` не поставляется), три пакета
неприменимы; `apply` включает ask на удаление дрейфа, ставит ядро,
исполняет бриф `init`, пишет печать `v1.0.0` и акт `upgrade`; `verify`
зелёный, повтор — no-op. Пробел назван: пакеты на этой цели
неприменимы (0 закрытых спек), их прогоняет снимок Г7.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К11.1 | Г9 | `tickets/upgrade-engine/11-evidence/erp-status.log` | `probe tickets/upgrade-engine/11-evidence/erp-status.log` | `status` на `erp-demo`: версия неизвестна, «дрейф: не вычислим» (решение 12), `install.sh --check`: 9 дрейфующих скиллов (`migrate` выведен в Т08), три пакета неприменимы; пробел назван |
| К11.2 | Г9 | `tickets/upgrade-engine/11-evidence/erp-apply.log` | `probe tickets/upgrade-engine/11-evidence/erp-apply.log` | `apply`: ask на удаление дрейфа, поставлено ядро, исполнен бриф `init`, записаны печать `v1.0.0` и акт `upgrade` |
| К11.3 | Г9 | `tickets/upgrade-engine/11-evidence/erp-verify.log` | `probe tickets/upgrade-engine/11-evidence/erp-verify.log` | `verify` зелёный; повторный прогон — no-op; `git log` потребителя показывает коммиты догона |

## Доказательства

| Критерий | Артефакт | Чем доказано |
|---|---|---|
| К11.1 | `11-evidence/erp-status.log` | дерево `erp-demo` чистое; `status`: версия неизвестна, «дрейф: не вычислим» (решение 12), три пакета skip; `install.sh --check`: 9 дрейфующих скиллов; `migrate` выведен в Т08; прогон с изолированным `DSH_HOME`, живой файл хоста не тронут |
| К11.2 | `11-evidence/erp-apply.log` | ask удаления дрейфа (код 3), ответ оператора «да»; удалены 9 названных записей (журнал: шаг `supply:2` done, `drift_skills`, канал `copy`), `install.sh --copy` поставил ядро, бриф `init` исполнен (`AGENTS.md` внутри маркеров, `issues/README.md` создан, `.gitignore` без дельты), печать `v1.0.0` с `layout: fresh`, акт `upgrade` с `from`/`to` и followup |
| К11.3 | `11-evidence/erp-verify.log` | `verify: ok`; повтор `apply` — no-op; `git log` потребителя показывает два коммита догона `e00c5de1a` и `6dfeabd66` |
| — | `11-evidence/suite.log` | `go test`, `go vet`, полный `pytest` — 1105 passed, `gitmark index` и `lint --strict` |
| — | `11-evidence/base-check.log` | красная база `d42a889`: новый тест дрейфа не собирается без полей журнала; базовый движок на фикстуре с дрейфом падает `copy differs` до ask, движок Т11 сначала спрашивает |

## Разбор расхождений

- **Ask на дрейф.** До Т11 движок сразу звал `install.sh`, который на
  дрейфующей copy-установке падал «copy differs»; протокол `deliver`
  описывал ask прозой, а движок его не исполнял. В движке добавлен
  шаг ask перед установкой: перечисляет дрейфующие записи
  `.agents/skills/<имя>`, отказ терминален, согласие удаляет только
  названные пути и ставит канон. Журнал хранит список дрейфа и канал,
  чтобы `--resume` после удаления не потерял `--copy`.
- **Ожидание дрейфа.** Цель v1.0.0 после Т08 не поставляет `migrate`;
  `install.sh --check` на чистой v1.0.0 даёт 9 дрейфующих скиллов, не
  10, и `migrate missing` больше не применим. Ожидание G9/К11.1
  обновлено фактом; `status` без печати по решению 12 называет дрейф
  «не вычислим», фактический список называет `install.sh --check`.
- **Поставляемый `deliver`.** Текст `skills/deliver/SKILL.md` не менялся
  после тега v1.0.0; уточнение про ask на дрейф — в runbook
  `docs/ops/upgrade.md`, чтобы не менять поставляемую поверхность без
  версии.
- **Живая раскладка хоста.** В `~/.dsh/ontoship/layouts.yaml` есть
  `fresh-night` и ночные маршруты, которых нет в матрице v1.0.0;
  `roles-layout` был бы применим и остановился бы на операторском
  решении. По выбору оператора прогон идёт с изолированным
  `DSH_HOME=/tmp/erp-t11-home` (раскладка равна матрице v1.0.0), живой
  файл хоста не изменён; пакеты на этой цели неприменимы.

Статус: влит 2026-12-15.

Панель: reviewer-spec → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-tests → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-code → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-kb → q38 (qwen-token-plan/qwen3.8-flash), xhigh.
