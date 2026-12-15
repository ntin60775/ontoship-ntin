# 06: выпуск `v2.0.0` и закрытие ишью 17

**Спека:** [docs/plans/plan-format.md](../../docs/plans/plan-format.md)

Блокеры: 05.

**Что построить.** Выпуск MAJOR: формат спеки меняет контракт,
потребителям нужен переход.

1. Прогнать релизный гейт `upgrade verify --release` на tip основной
   ветки после слияния тикета 05: реестр, записи, пакеты и теги сходятся.
2. Поставить тег `v2.0.0` на tip основной ветки и запушить его; тег не
   переносится, удалённый совпадает с локальным.
3. Переписать ишью 17 под сделанное — формат получил механический гейт,
   переход идёт пакетом `kb-plan-format` — и закрыть его: `Статус: closed`
   в файле и в строке индекса `issues/README.md`.

**Демо-путь.** Гейт выпуска печатает `verify: ok`; `git rev-parse
v2.0.0^{commit}` равен `git rev-parse main`, `git ls-remote origin
refs/tags/v2.0.0` совпадает с локальным; ишью 17 в статусе closed и несёт
текст под новый план, индекс ишью это повторяет. На базовом коммите тега
`v2.0.0` нет и запись реестра отсутствует — оба факта проверяются той же
командой.

## Демо-путь

Выпуск виден командами: зелёный релизный гейт, тег на tip основной ветки
и в origin, закрытое ишью 17 с переписанным текстом и строкой индекса.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К6.1 | Г7 | `tickets/plan-format/06-evidence/release-gate.log` | `probe tickets/plan-format/06-evidence/release-gate.log` | `upgrade verify --release` на tip основной ветки — `verify: ok`, нарушений реестра, записей и пакетов нет |
| К6.2 | Г7 | `tickets/plan-format/06-evidence/tag.log` | `probe tickets/plan-format/06-evidence/tag.log` | `git rev-parse v2.0.0^{commit}` равен `git rev-parse main`; `git ls-remote origin refs/tags/v2.0.0` совпадает с локальным тегом |
| К6.3 | Г7 | `tickets/plan-format/06-evidence/issue-17.log` | `probe tickets/plan-format/06-evidence/issue-17.log` | ишью 17 несёт `Статус: closed` и текст под новый план; строка 17 в `issues/README.md` — closed |
