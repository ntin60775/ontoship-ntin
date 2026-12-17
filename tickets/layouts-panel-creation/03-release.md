# Т03 — выпуск и закрытие ишью

Блокеры: 02.
Статус: влит 2026-12-17.

Зачем: после живой пробы и зелёных тестов изменение поставляемой
поверхности получает запись версии, тег и push, а ишью 33 закрывается с
полным перечнем реализованного скоупа. Движок не понижает версию, поэтому
выпуск идёт последним шагом после всех проверок.

## Демо-путь

`upgrade/ledger.yaml` несёт запись следующей версии выше `v3.0.1` с
`packages: []` и причиной; `upgrade verify --release` печатает `verify:
ok`; тег стоит на tip `main` и запушен; ишью 33 закрыт в файле и в индексе
ишью, его «Что сделать» называет `spawn_batch_begin`; финальные `pytest`,
тесты плагина, `go test ./...`, `planformat check .` и
`gitmark.py lint --strict` зелёные.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К3.1 | Г7 | `tickets/layouts-panel-creation/03-evidence/release.log` | `probe tickets/layouts-panel-creation/03-evidence/release.log` | `upgrade/ledger.yaml` несёт запись версии выше `v3.0.1` с `packages: []` и непустой причиной (новая поверхность панели, обязательного перехода нет); `upgrade verify --release` — `verify: ok`; `git rev-parse <версия>^{commit}` равен `git rev-parse main`; `git ls-remote origin refs/tags/<версия>` равен локальному тегу |
| К3.2 | Г7 | `tickets/layouts-panel-creation/03-evidence/issue.log` | `probe tickets/layouts-panel-creation/03-evidence/issue.log` | `issues/33-layout-template-removal.md` имеет `Статус: closed`, его «Что сделать» называет `spawn_batch_begin`; строка индекса `issues/README.md` помечена closed; ссылка на ишью из спеки и пометок резолвится |
| К3.3 | Г7 | `tickets/layouts-panel-creation/03-evidence/final.log` | `probe tickets/layouts-panel-creation/03-evidence/final.log` | на выпущенном дереве `python3 -m pytest`, `npm --prefix plugins/dsh-ontoship test`, `go test ./...` в `upgrade/engine`, `go run ./tools/planformat check .` и `gitmark.py lint --strict` зелёные; живой файл оператора не менялся |
| К3.4 | Г7 | `tickets/layouts-panel-creation/03-evidence/red-base.log` | `probe tickets/layouts-panel-creation/03-evidence/red-base.log` | на базовом коммите записи версии, тега и закрытия ишью нет, К3.1 и К3.2 красные; финальные проверки К3.3 на базе зелёные — регрессионный контроль, а не новое поведение; базовый коммит назван в логе |

## Разбор расхождений

- Версия — MINOR: новая поверхность панели, обязательного перехода
  потребителей нет; снятый шаблон — технический артефакт засева, а не
  носитель нормы, поэтому прецедент MAJOR `v3.0.0` не применяется. Номер
  версии ставит `release` по регламенту.
- Откат выпуска — новый выпуск или ручная установка предыдущей версии:
  движок не понижает версию; живой файл не мигрирует, данные не теряются;
  старая версия вернёт засев из шаблона.
- Закрытие юнита (`unit: done`) и финальная приёмка — после приёмки этого
  тикета; здесь только выпуск и закрытие ишью.
- Другие проекты парка и живой файл оператора не трогаются; живых
  прогонов обновления в этом тикете нет.
- Порядок выпуска: merge тикета и строка `Статус:` на tip `main`, тег
  `v3.1.0` на тот же tip, `upgrade verify --release`, push. `release.log`,
  `issue.log` и `final.log` снимаются на этом целевом коммите с дерева
  тега, `red-base.log` — с базового коммита; они фиксируются следующим
  docs-коммитом и являются частью приёмки тикета, а не отложенной работой.
  Прецедент — `tickets/plan-format/06-release-and-issue.md`.
- Факт базы: записи `v3.1.0` в `upgrade/ledger.yaml` нет, тега `v3.1.0`
  нет, ишью 33 — `open`; К3.1 и К3.2 на базе красные, финальные проверки
  К3.3 на базе зелёные. Расхождений ожидание/факт нет.
- Иных расхождений ожидание/факт не было.

## Панель

Панель: reviewer-spec → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-tests → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-code → пропуск: пустая область (кода нет); reviewer-kb → пропуск: пустая область (KB нет).

P1/P2 закрыты выпуском и этим docs-коммитом: тег `v3.1.0` стоит на
`main` и запушен, `verify --release` — `verify: ok`, все четыре
доказательства сняты (`release.log`, `issue.log`, `final.log`,
`red-base.log`); формулировка порядка выпуска уточнена, что
доказательства — часть приёмки тикета, а не отложенная работа;
`red-base.log` отнесён к базовому коммиту, добавлены факт базы и строка
«иных расхождений ожидание/факт не было».
