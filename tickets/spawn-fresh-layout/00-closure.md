# 00-closure — закрытие юнита (--closure)

## Закрытие пунктов

| пункт | критерий | артефакт |
|---|---|---|
| Г1 | К1.1 | tickets/spawn-fresh-layout/01-evidence/g1-live-read.log |
| Г2 | К1.2 | tickets/spawn-fresh-layout/01-evidence/g2-refusals.log |
| Г3 | К1.3 | tickets/spawn-fresh-layout/01-evidence/g3-no-batches.log |
| Г4 | К1.4 | tickets/spawn-fresh-layout/01-evidence/g4-pool-cursor.log |
| Г5 | К2.1, К2.2, К2.3, К2.4, К3.1, К3.2, К3.3, К3.4 | tickets/spawn-fresh-layout/02-evidence/g5-init-skill.log, tickets/spawn-fresh-layout/02-evidence/g5-deliver-skill.log, tickets/spawn-fresh-layout/02-evidence/g5-supply-brief.log, tickets/spawn-fresh-layout/02-evidence/g5-delivery-greps.log, tickets/spawn-fresh-layout/03-evidence/g5-closed-specs.log, tickets/spawn-fresh-layout/03-evidence/g5-orchestrator.log, tickets/spawn-fresh-layout/03-evidence/g5-greps.log, tickets/spawn-fresh-layout/03-evidence/g5-full-pytest.log |
| Г6 | К4.1, К4.2, К4.3, К4.4 | tickets/spawn-fresh-layout/04-evidence/g6-package-tests.log, tickets/spawn-fresh-layout/04-evidence/g6-ledger.log, tickets/spawn-fresh-layout/04-evidence/release-gate.log, tickets/spawn-fresh-layout/04-evidence/g6-format-kb.log |

## Нарушения

нарушений нет

## Доказательства выпуска и закрытия

- Тикеты юнита влиты в `main` (fast-forward, без принудительных merge-коммитов) и отправлены в `origin/main` по мере приёмки каждого тикета; в файлах тикетов стоят строки `Статус: влит 2026-12-27`:
  - тикет 01 — ветка `cc4fdca` (статус в `c74208f`);
  - тикет 02 — ветка `646edc1` (статус в `a8e24c4`);
  - тикет 03 — ветка `59ecd6d` (статус в `092274b`);
  - тикет 04 — ветка после второй доработки влита в `main` на `467ecb9` (первое слияние `7d5370c` штатно откачено к `base` до пуша из-за красного теста прав `0o775` при umask `0002`; статус влития записан в `2197399`).
- Запись версии: `upgrade/ledger.yaml` — MAJOR `v6.0.0`, `packages: [spawn-fresh-layout]`; коммит записи `740b913` — предок всех коммитов поставляемой поверхности (проверка `merge-base --is-ancestor` дала код 0, гейт `SurfaceProblems` зелёный). Предтеговый лог отказа гейта с кодом 2 процесса и причиной отсутствия тега сохранён в `tickets/spawn-fresh-layout/release-gate.log` и `tickets/spawn-fresh-layout/04-evidence/release-gate.log` (и `mechanic.log` с прямым кодом бинарника 2).
- Выпуск и тег: тег `v6.0.0` (аннотированный, объект тега `0bce2a865b874831512cfef0b2663b74935e83fa`) поставлен скиллом `release` по явной команде оператора на коммит `2197399e3fb7095d9045982c74a2bc71358ad9da` (на вершину `main` на момент выпуска, идентичную `origin/main` до выпуска). Пуш шёл по SSH по регламенту: сначала ветка (`Everything up-to-date`), затем тег (`* [new tag] v6.0.0 -> v6.0.0`). Сверка `git ls-remote --tags origin "refs/tags/v6.0.0*"` сразу после пуша: `0bce2a865b874831512cfef0b2663b74935e83fa refs/tags/v6.0.0` и `2197399e3fb7095d9045982c74a2bc71358ad9da refs/tags/v6.0.0^{}` — совпадает с локальными sha. После пуша тег не переносился.
- Проба с дерева тега до пуша (прогон выпуска `release`):
  - из `git archive v6.0.0` выполнены `scripts/install.sh --copy` в пустой проект (код 0, штамп записан) и `scripts/install.sh --check` (`check: ok`, код 0);
  - в чистом клоне тега `v6.0.0` (`HEAD` = `2197399e3fb7095d9045982c74a2bc71358ad9da`, `describe --tags` = `v6.0.0`, клон с `.git`, чтобы проходили тесты, вызывающие `git`) прошли: некэшированный `go test -count=1 ./...` в `upgrade/engine/` (код 0), полный `python3 -m pytest -q` (`1318 passed`, код 0 — вывод ниже), `gitmark.py lint --strict` («✓ чисто», код 0), `planformat check .` (`проверено 48, исключено 5`, код 0) и `validate_criteria.py --check` («нарушений нет», код 0; запись выполнена только во временном клоне).
  - Временные деревья пробы из `/tmp` снесены; тег с клона тега не менялся.
- Зелёный лог гейта после локального тега (включён по требованию спеки «Состав работ и закрытие юнита»):

```
===== Посттеговый гейт verify --release на main после локального тега =====
$ go run ./upgrade/engine verify --release --consumer .
verify: ok
[exit code: 0]

===== verify --release --consumer . в клоне тега =====
$ go run ./upgrade/engine verify --release --consumer .
verify: ok
[exit code: 0]
```

- Итоговый вывод полного `pytest` в клоне тега `v6.0.0` (код 0):

```
1318 passed in 34.01s
```

- Закрытие юнита и ишью:
  - спека `docs/plans/spawn-fresh-layout.md` получила `unit: done` (`status: active` сохранён по конвенции закрытых спек репозитория);
  - ишью 45 (`issues/45-spawn-role-fresh-layout.md`) получило `Статус: closed`, строка индекса в `issues/README.md` обновлена на `closed` с сохранением меток `bug, roles`;
  - ссылки обзора `refs/ontoship/review/spawn-fresh-layout/*` удалены после записи `unit: done`: удалено **8** ссылок (4 тикета × `base`/`tip`), остаток **0**;
  - контрольный прогон пакета `bash upgrade/packages/spawn-fresh-layout/apply.sh check .` на репозитории после `unit: done` вернул код 0 и строку `spawn-fresh-layout: в активных тикетах открытых юнитов нет снятых инструментов пачек спавна`;
  - линтер KB `gitmark.py lint --strict` после правки документации — «✓ чисто» (код 0), `go run ./tools/planformat check .` — код 0.
- Машинная проверка закрытия `python3 skills/to-tickets/validate_criteria.py --closure --spec docs/plans/spawn-fresh-layout.md --tickets tickets/spawn-fresh-layout --root .` (выполнена уже после записи `unit: done`) — «нарушений нет» (код 0, таблица выше; повторная проверка после дописывания этого раздела выполнялась с `--out` во временный каталог `/tmp`, чтобы не затирать этот раздел).
