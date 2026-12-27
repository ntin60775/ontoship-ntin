# 46 — Мёртвый экспорт `refuseNotConfigured` в `src/loader.ts` плагина

Статус: open
Метки: cleanup, plugin
Источник: тикет `tickets/spawn-fresh-layout/01-plugin-fresh-spawn.md`, панель P3-находка `reviewer-code`
Проекция: —

## Что не так

После снятия пачек спавна в тикете 01 `spawn_role` перешёл на
`requireConfiguredState(loader.refresh())` в `plugins/dsh-ontoship/src/host.ts`.
Экспорт `refuseNotConfigured` в `plugins/dsh-ontoship/src/loader.ts` (около
строки 41) больше не вызывается ни одним файлом `src/` или `test/` плагина.

Правка не вошла в тикет 01, потому что его раздел «Что не входит» и группа 1
раздела «Рамки» спеки `docs/plans/spawn-fresh-layout.md` прямо запрещают
править `src/loader.ts`. Воркер P3-раунда подтвердил исход
`не правим — вне рамок тикета`.

## Что сделать

В отдельном тикете с разрешённой правкой `plugins/dsh-ontoship/src/loader.ts`
проверить внешние потребители экспорта (`grep -rn refuseNotConfigured` по
репозиторию и потребителям бандла), удалить неиспользуемый экспорт и
прогнать `npm test` в `plugins/dsh-ontoship`.
