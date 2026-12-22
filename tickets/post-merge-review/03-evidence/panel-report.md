# Отчёт панели — post-merge-review, тикет 03

- Прогон: один; база — `0e4c364`, ревью — `git diff 0e4c364..HEAD`.
- Активный профиль `web`, раскладка `qwen-day`; `roles_check` — `gaps: none`.
- Все четыре роли стартовали в одном сообщении после `roles_check`;
  рассрочки по ёмкости не было, ролей с пустой областью нет.
- Панель: `reviewer-spec → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-tests → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-code → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-kb → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high`.

## Выводы ролей

- `reviewer-spec`: вернуть.
  - P2 `skills/ship/SKILL.md:112` — шаг 7 сливает без вопроса ревью.
  - P2 `skills/orchestrator/SKILL.md:42` — схема ведёт к мержу без ревью.
  - P2 `tickets/post-merge-review/03-evidence/live-probe.md:39` — удаление
    ссылок без команды `git update-ref -d`.
  - P3 `docs/decisions/ontoship-core.md:120` — порядок ship без
    подтверждения ревью.
- `reviewer-tests`: принять с находками.
  - P3 `tickets/post-merge-review/03-evidence/live-probe.md:38` — чистка:
    нет команды удаления и сырого вывода git.
- `reviewer-code`: принять с находками.
  - P2 `skills/orchestrator/SKILL.md:42` — поток и схема: мерж без
    остановки ревью.
  - P3 `skills/ship/SKILL.md:113` — шаг Merge не включает остановку ревью.
  - P3 `docs/decisions/ontoship-core.md:177` — повтор определения `base` и
    `tip`.
  - P3 `docs/decisions/ontoship-core.md:188` — канон не называет сохранение
    ссылок при отказе ревью.
  - P3 `docs/decisions/ontoship-core.md:201` — строка 95 знаков.
  - P3 `skills/ship/references/method-phases.md:91` — строки 91 и 149
    длиннее 80 знаков.
  - P3 `docs/plans/orchestrator-role.md:29` — хроника обновления в закрытых
    спеках.
- `reviewer-kb`: принять с находками.
  - P3 `docs/plans/plan-format.md:195` — устаревший перечень ручных гейтов.

## Триаж и правки

Все замечания исправлены в этом проходе.

- Шаг Merge в `ship` и схема `orchestrator` получили остановку ревью и
  вопрос «вливать?»; поток изоляции упоминает подтверждение ревью после
  автоприёмки.
- Живая проба показывает команды `git update-ref -d` для каждой ссылки и
  сырой вывод `git for-each-ref` до и после чистки.
- Канон и зеркало получили подтверждение ревью в порядке ship, сохранили
  «ссылки обзора при отказе ревью остаются», убрали дубль определения
  `base` и `tip`, длинные строки перенесены.
- Закрытые спеки получили нормы без хроникальной пометки: четыре ручных
  гейта, шаг после слияния, автоприёмку до слияния и три причины
  доработок.
- `plan-format.md` перечисляет четыре ручных гейта.
- Открытых P1/P2/P3 нет, открытых ишью нет.
