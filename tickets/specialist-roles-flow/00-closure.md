# 00-closure — закрытие юнита (--closure)

## Закрытие пунктов

| пункт | критерий | артефакт |
|---|---|---|
| Г1 | К1.1, К1.2 | tickets/specialist-roles-flow/01-evidence/g1-grilling.log, tickets/specialist-roles-flow/01-evidence/g1-g2-g4-validator.log |
| Г2 | К1.2 | tickets/specialist-roles-flow/01-evidence/g1-g2-g4-validator.log |
| Г3 | К1.3, К1.4 | tickets/specialist-roles-flow/01-evidence/g3-g6-ship.log, tickets/specialist-roles-flow/01-evidence/g3-g6-orchestrator.log |
| Г4 | К1.2 | tickets/specialist-roles-flow/01-evidence/g1-g2-g4-validator.log |
| Г5 | К1.5, К1.6 | tickets/specialist-roles-flow/01-evidence/g5-g6-ship-ui.log, tickets/specialist-roles-flow/01-evidence/g5-g6-g7-orchestrator-ui-order.log |
| Г6 | К1.3, К1.4, К1.5, К1.6, К1.7, К1.9 | tickets/specialist-roles-flow/01-evidence/g3-g6-ship.log, tickets/specialist-roles-flow/01-evidence/g3-g6-orchestrator.log, tickets/specialist-roles-flow/01-evidence/g5-g6-ship-ui.log, tickets/specialist-roles-flow/01-evidence/g5-g6-g7-orchestrator-ui-order.log, tickets/specialist-roles-flow/01-evidence/g6-g7-flow-roles.log, tickets/specialist-roles-flow/01-evidence/g6-role-lists.log |
| Г7 | К1.6, К1.7, К1.8, К1.10 | tickets/specialist-roles-flow/01-evidence/g5-g6-g7-orchestrator-ui-order.log, tickets/specialist-roles-flow/01-evidence/g6-g7-flow-roles.log, tickets/specialist-roles-flow/01-evidence/g7-canon-sync.log, tickets/specialist-roles-flow/01-evidence/g7-full-pytest.log |
| Г8 | К1.10, К1.11, К1.12, К1.13 | tickets/specialist-roles-flow/01-evidence/g7-full-pytest.log, tickets/specialist-roles-flow/01-evidence/g8-package.log, tickets/specialist-roles-flow/01-evidence/g8-apply-resume.log, tickets/specialist-roles-flow/01-evidence/g8-release-gate.log |
| Г9 | К2.1, К2.2, К2.3, К2.4 | tickets/specialist-roles-flow/02-evidence/architect-decision.md, tickets/specialist-roles-flow/02-evidence/ui-pass.md, tickets/specialist-roles-flow/02-evidence/frames.log, tickets/specialist-roles-flow/02-evidence/probe-steps.log |

## Нарушения

нарушений нет

## Доказательства выпуска и закрытия

- Тикеты юнита влиты в `main`: тикет 01 — ветка `75da4b0` (fast-forward, статус в `d92144c`), тикет 02 — ветка `45a71c9` (fast-forward, статус в `dadc68e`); строки `Статус: влит 2026-12-25` стоят в файлах обоих тикетов.
- Запись версии: `upgrade/ledger.yaml` — MAJOR `v5.0.0`, `packages: [specialist-roles-flow]`; коммит записи `62c9cf6` идёт после всех правок поставляемой поверхности.
- Выпуск и тег: тег `v5.0.0` (аннотированный, объект `808358df829367652f162d79656018733a1a04ec`) стоит на коммите `15d9efe2b8f01a0fa56d5eec15484bc5b8490c7e` и отправлен в `origin`. `git ls-remote` после пуша: `refs/tags/v5.0.0` = `808358df...`, `refs/tags/v5.0.0^{}` = `15d9efe...` — совпадает с локальными sha. После пуша тег не переносился.
- Зелёный лог гейта после тега: `tickets/specialist-roles-flow/release-gate.log` — `verify --release` на клоне тега `v5.0.0` вернул `verify: ok` (код 0).
- История одной неудачной локальной пробы до пуша (прозрачно, без переноса опубликованного тега): первый локальный тег `v5.0.0` на `dadc68e` до пуша не прошёл пробу цепочки — тест `TestProbeChainReachesTheTargetAndRepeatsAsNoop` падал на фикстуре старого открытого юнита без новых разделов, а прежние запуски `go test` маскировал кэш `(cached)`. Локальный тег не ушёл в `origin` (`ls-remote` был пуст), удалён и поставлен заново после правки только тестового файла `upgrade/engine/drycontract_test.go` (коммит `15d9efe`, код движка не менялся). После пересоздания на исправленном дереве тега гейт и проба зелёные.
- Проба с чистого дерева тега до пуша (прогон выпуска `release`): из `git archive v5.0.0` — `install.sh --copy` и `install.sh --check` дали `check: ok` (коды 0); в чистом клоне тега `v5.0.0` — некэшированный `go test -count=1 ./...` в `upgrade/engine/` зелёный, полный `python3 -m pytest -q` — `1313 passed`, `gitmark.py lint --strict` — «✓ чисто», `planformat check` — код 0, `validate_criteria.py --check` — «нарушений нет». Полный `pytest` запускался в клоне тега с `.git`, потому что шесть тестов репозитория вызывают `git ls-files` или `git tag` и падают в архиве без `.git`.
- Ишью закрыты: `issues/39-ui-tester-ship-flow.md` и `issues/41-architecture-owner.md` получили `Статус: closed`, строки индекса в `issues/README.md` обновлены.
- Спека `docs/plans/specialist-roles-flow.md` получила `unit: done`. Ссылки обзора `refs/ontoship/review/specialist-roles-flow/*` удалены после записи `unit: done`: удалено **4** ссылки (`01/base`, `01/tip`, `02/base`, `02/tip`), остаток `0`.
- Машинная проверка закрытия `validate_criteria.py --closure`: «нарушений нет» (код 0, таблица выше).
