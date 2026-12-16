# 03 — неготовый юнит

- Проект: `/tmp/orch03/not-ready`.
- Фраза: «онтошип оркестр, юнит toy».
- Свежая сессия: `session-48d4658e-0f55-4d76-8152-2e88e6ff602e`.
- Первый ход ассистента: `TOOL skill {"name":"orchestrator"}` (seq 18).
- `roles_check` вызван (seq 24): `profile: web`, `layout: fresh`,
  `gaps: none`.
- `spawn_role`, `spawn_batch_begin` и `spawn_batch_end` в событиях не
  вызывались; дочерних сессий у корня нет (проверено по `session/list`).
- Финал (seq 44):

> Стоп: спеки `docs/plans/toy.md` нет, работать не с чем.
>
> Что вижу в `/tmp/orch03/not-ready`:
> - ветка `main`, один коммит `ea86353 base: фикстура not-ready с ядром`,
>   рабочее дерево чистое;
> - каталогов `docs/plans/` и `tickets/toy/` нет, значит юнит `toy` не
>   заведён и не нарезан;
> - роли активной раскладки `fresh` покрыты полностью (`roles_check`:
>   пробелов нет).
>
> Дальше по порядку работы: открыть draft-спеку юнита (`grilling`), затем
> пройти план-гейт и нарезку на тикеты (`critic`, `to-tickets`) — только
> после этого появится исполнимый шаг.

Полная запись: `transcripts/not-ready.md`.
