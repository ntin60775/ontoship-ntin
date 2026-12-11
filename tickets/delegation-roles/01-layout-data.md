# Т1 — данные раскладки: две раскладки, девять ролей

Блокеры: нет.
Статус: влит 2026-12-11

Зачем: матрица ролей перестаёт быть шестирольной, а `crisis-dry` —
третьей раскладкой, которую оператор не держит. Пока в файле нет трёх
рабочих ролей, ни панель, ни `spawn_role` их не видят.

## Демо-путь

Открыть панель «Раскладки Онтошип»: в обеих раскладках, `fresh` и
`crisis`, по девять ролей, `crisis-dry` нет; у `worker` и `mechanic`
маршрут `cash`, у `scout` — `q38`. `roles_check` печатает девять ролей
и `gaps: none`.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г4 | `tickets/delegation-roles/01-evidence/roles-check.log` | `probe tickets/delegation-roles/01-evidence/roles-check.log` | отчёт называет раскладку `fresh`, пул `q38, glm-high, qmax`, девять ролей, `worker -> cash`, `mechanic -> cash`, `scout -> q38`, `gaps: none` |
| К1.2 | Г4 | `tickets/delegation-roles/01-evidence/example.diff` | `probe tickets/delegation-roles/01-evidence/example.diff` | `git diff plugins/dsh-ontoship/layouts.example.yaml`: раскладок две (`fresh`, `crisis`), `crisis-dry` удалена, три роли есть в обеих |
| К1.3 | Г4 | `tickets/delegation-roles/01-evidence/backup.log` | `probe tickets/delegation-roles/01-evidence/backup.log` | копия живого файла в `~/.dsh/state/ontoship/`, `sha256` до/после и diff: меняются только строки ролей, `critic: qmax` сохранён |

## Разбор расхождений

- `example.diff` снят от базы `904fde6d8128560ed144dacee904203d3c4642e7`
  с расширенным контекстом (`-U10`): дословный `git diff <файл>` на чистом
  HEAD даёт пустой вывод, а К1.2 требует видеть обе раскладки; это форма
  снятия, не содержание.
- Остальных расхождений ожидание/факт не было.

## Что не входит

Схема и панель (Т2, Т3), реестр ролей (Т4), правило делегирования (Т5),
справочники (Т7).