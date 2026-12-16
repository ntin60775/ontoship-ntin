# T3 — Выпуск с переходом и закрытие ишью

Блокеры: 02.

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
