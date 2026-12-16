# T3 — Выпуск с переходом и закрытие ишью

Блокеры: 02.
Статус: влит 2026-12-16.

Зачем: снятие поставляемого файла формы — это MAJOR для потребителей.
Нужны запись версии, пакет перехода, зелёный гейт выпуска и закрытие
исходных ишью.

## Демо-путь

В реестре версий появляется запись MAJOR с непустой причиной и пакетом
перехода `operator-text-rule`. В temp-проекте-потребителе пакет обновляет
управляемый блок `AGENTS.md` и удаляет старый файл формы. `upgrade verify
--release` зелёный; тег ставит `release` после приёмки. Ишью 28 и 22
закрыты, строки индекса — `closed`. Выводы и файлы — в
`tickets/operator-text/03-evidence/`.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К3.1 | Г5 | `tickets/operator-text/03-evidence/ledger.log` | `probe tickets/operator-text/03-evidence/ledger.log` | В `upgrade/ledger.yaml` запись MAJOR с непустой причиной и пакетом перехода; фронтматтер спеки несёт `upgrade: package`; запись и вывод сохранены |
| К3.2 | Г5 | `tickets/operator-text/03-evidence/package.log` | `probe tickets/operator-text/03-evidence/package.log` | Пакет перехода `operator-text-rule` вида `migrate` в `upgrade/packages/`; на temp-проекте-потребителе он обновляет управляемый блок `AGENTS.md` и удаляет старый файл формы; манифест, шаг и вывод применения сохранены |
| К3.3 | Г5 | `tickets/operator-text/03-evidence/release.log` | `probe tickets/operator-text/03-evidence/release.log` | `upgrade verify --release` зелёный; запись реестра и тег на tip согласованы; тег ставит `release` после приёмки; вывод и тег сохранены |
| К3.4 | Г6 | `tickets/operator-text/03-evidence/issues.log` | `probe tickets/operator-text/03-evidence/issues.log` | Ишью 28 и 22 закрыты, строки индекса имеют статус `closed`; причина 22 — старого блока больше нет; вывод сохранён |

## Порядок выпуска

Запись v3.0.0, пакет operator-text-rule и закрытие ишью входят в тикет;
запись и пакет — коммит 55c5cb9. Тег v3.0.0 ставит оператор командой
`release` на tip main после merge тикета. До merge тега нет, поэтому
`upgrade verify --release` красный по отсутствующему тегу — красный прогон
в `03-evidence/release.log`. Зелёный прогон и проверка тега снимаются с
дерева тега и дописываются следующим docs-коммитом; тег не переносится.

## Разбор расхождений

- **Тег до merge.** Гейт выпуска требует тег в git; тег ставит `release`
  на tip main после merge. До merge критерий К3.3 закрывается красным
  прогоном с названной причиной; зелёный — после команды оператора.
- **Ожидание/факт К3.3.** Ожидание критерия — зелёный гейт и тег на tip;
  факт до merge — тега нет, гейт красный с названной причиной. Тег ставит
  оператор командой `release` после merge; зелёный прогон и тег
  дописываются следующим docs-коммитом (`release.log`). По остальным
  критериям расхождений ожидание/факт не было.
- **Пакет и поставка.** На temp-проекте-потребителе пакет проверен шагами
  `migrate` и `check`: старый блок AGENTS.md заменён шаблоном init, файл
  message-form.md удалён; повтор шага — no-op.

## Панель

Панель: reviewer-spec → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-tests → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-code → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-kb → q38 (qwen-token-plan/qwen3.8-flash), medium.

Обязательные замечания закрыты в этом проходе: пакет называет причину
сбоя чтения AGENTS.md и переведён на русские комментарии; evidence пакета
показывает точные команды и их вывод; в тикете разобрано ожидание/факт
К3.3; закрытие ишью не ссылается на ещё не поставленный тег. Необязательные
замечания закрыты: добавлена краснота нового теста на базе, снят
четырёхпакетный комментарий, `check` различает старый файл при равном
блоке. Отчёт панели — `03-evidence/panel-report.md`.

## Проверки

- `python3 -m pytest tests/ -q` — 1167 passed, `03-evidence/checks.log`.
- `cd upgrade/engine && go test -count=1 ./...` — ok, `03-evidence/checks.log`.
- `python3 skills/kb-search/gitmark.py index`, `lint --strict`, `map` —
  чисто, `03-evidence/checks.log`.
- `planformat check` — проверено 36, исключено 5, `03-evidence/checks.log`.
- `/tmp/optext-upgrade verify --package operator-text-rule` — `verify: ok`,
  `03-evidence/checks.log`.
- `upgrade verify --release` — до тега красный по отсутствующему тегу,
  после команды оператора `release` — зелёный (`03-evidence/release.log`).
- Тег `v3.0.0` стоит на tip main (`b871609`) и в origin; проба с чистого
  клона тега: `install --copy/--check`, 1167 passed, go test, KB lint
  чисты — `03-evidence/release.log`.
- Механические гейты паков — паков нет, названный пробел.
- `sync`: main запушен в origin вместе с веткой тикета.
