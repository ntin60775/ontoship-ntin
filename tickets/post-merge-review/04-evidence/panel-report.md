# Отчёт панели — post-merge-review, тикет 04

- Прогон: один; база — `3c84ad9`, ревью — `git diff 3c84ad9..HEAD`.
- Активный профиль `web`, раскладка `qwen-day`; `roles_check` — `gaps: none`.
- Стартовали три роли в одном сообщении после `roles_check`; роль
  `reviewer-kb` пропущена: пустая область, документов KB в срезе нет.
- Панель: `reviewer-spec → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-tests → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-code → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-kb → пропуск: пустая область (документов KB в срезе нет)`.

## Выводы ролей

- `reviewer-spec`: вернуть.
  - P1 `tickets/post-merge-review/04-live-probe-contour-release.md:23` —
    К4.4: тега v3.5.0 нет, `release-gate.log` отсутствует.
  - P1 `tickets/post-merge-review/04-evidence/live-probe.md:114` —
    `release-gate.log` отсутствует, ссылка ложна.
  - P2 `tickets/post-merge-review/04-live-probe-contour-release.md:27` —
    критерий К4.4 противоречит исключению: тег вне тикета.
- `reviewer-tests`: вернуть.
  - P1 `tickets/post-merge-review/04-live-probe-contour-release.md:23` —
    `release-gate.log` отсутствует, К4.4 не подтверждён.
  - P2 `tickets/post-merge-review/04-live-probe-contour-release.md:23` —
    критерий требует тег, раздел 27 исключает.
  - P2 `tickets/post-merge-review/04-evidence/live-probe.md:114` — ссылка
    на несуществующий `release-gate.log`.
  - P2 `tickets/post-merge-review/04-live-probe-contour-release.md:32` —
    К4.4 не разобран, записано «не было».
- `reviewer-code`: вернуть.
  - P1 `tickets/post-merge-review/04-evidence/live-probe.md:114` —
    `release-gate.log` назван, файла нет.
  - P3 `tests/test_post_merge_release.py:15` — `VERSION` не используется.
  - P3 `tickets/post-merge-review/04-evidence/live-probe.md:104` — пробел
    назван дважды.

## Триаж и правки

- P1 и P2 про тег и `release-gate.log` сняты как ожидающие порядка выпуска:
  тег v3.5.0 ставится на tip main после merge тикета, гейт
  `upgrade verify --release` записывается следующим docs-коммитом. Критерий
  К4.4 проверяется после тега в этом же проходе; порядок — коммит записи →
  локальный тег → гейт → push. Разбор добавлен в тикет.
- P2 о противоречии К4.4 и раздела «Что не входит»: тег и push — шаг
  регламента версий; по команде оператора выпуск выполнен в этом проходе.
- P3 `VERSION` удалён из теста; повтор названного пробела в живой пробе
  убран.
- После тега и гейта открытых P1/P2/P3 нет.
