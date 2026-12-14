# Т07 — Пакет roles-layout

Блокеры: 06.

Зачем: второй переход — превратить реестр ролей в раскладку и привести её
к матрице целевой версии. Он заменяет ручной runbook переноса и должен
сам видеть, когда менять нечего.

## Демо-путь

Пакет `roles-layout` сверяет раскладку с матрицей
`plugins/dsh-ontoship/layouts.example.yaml` целевой версии: девять ролей
ядра, одинаковый набор во всех раскладках, снятие `crisis-dry`,
`peak_windows`. Условие применимости — реестр ролей есть или раскладка
расходится с матрицей. На снимке с `.agents/config.toml` прогон даёт
раскладку и отчёт `roles_check`; повтор — `skip`; нет реестра и
раскладка равна матрице — `skip`. Файлы вне git снимаются именованными
копиями до правки, имя копии — в журнале и акте.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К7.1 | Г7 | `tickets/upgrade-engine/07-evidence/roles-layout-manifest.log` | `probe tickets/upgrade-engine/07-evidence/roles-layout-manifest.log` | манифест `roles-layout` объявляет условие «реестр есть или раскладка расходится с матрицей» и `skip`; сверка с матрицей целевой версии: девять ролей, одинаковый набор во всех раскладках, снятие `crisis-dry`, `peak_windows` |
| К7.2 | Г7 | `tickets/upgrade-engine/07-evidence/roles-layout-apply.log` | `probe tickets/upgrade-engine/07-evidence/roles-layout-apply.log` | на снимке с `.agents/config.toml` пакет даёт раскладку и `roles_check`; повтор — `skip`; без реестра и при равной матрице — `skip`, видимый в плане и журнале |
| К7.3 | Г7 | `tickets/upgrade-engine/07-evidence/roles-layout-copies.log` | `probe tickets/upgrade-engine/07-evidence/roles-layout-copies.log` | файлы вне git сняты именованными копиями до правки; имена и пути в журнале и акте |
