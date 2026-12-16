# 03 — окружение живой пробы

## Проекты и ядро

- Срез ядра: `80126c096c81d3e241773e1d98a4fc9a94e54f93` (main на старте
  пробы), distribution-only копия `/tmp/orch03/core-dist` (`skills/`,
  `scripts/`); sha сохранён в `core-dist.sha`.
- Temp-проекты: `/tmp/orch03/ready` (готовый юнит) и `/tmp/orch03/not-ready`
  (юнита нет). Канал установки — copy:
  `scripts/install.sh --copy <проект>`.
- `install-check-ready.log`: `check: ok`, в списке `orchestrator (copy)`;
  `install-check-not-ready.log` — тот же `check: ok`.
- Фикстура `ready`: спека `docs/plans/toy.md` с `unit: open`, тикет
  `tickets/toy/01-greeting.md` с критерием К1.1 и демо-путём, записи
  `00-projection-report.md`, `00-logic-report.md`, `00-obligations.md`;
  базовый коммит `68e5289`.
- `not-ready`: ядро установлено, спеки и тикетов юнита нет.

Запись сессии готового юнита — `transcripts/ready.md`.

## Хост и раскладка

- Изолированный DSH-хост: `DSH_HOME=/tmp/orch03/dsh-home` (копия профиля
  `web`; сессии и вложения живого профиля не копировались), порт 3097;
  живой GUI 3080 не перезапускался.
- Профиль `web`, активная раскладка `fresh`, пул `q38, glm-high, qmax`.
- Плагин `dsh-ontoship` загружен: доступны `roles_check`, `spawn_role`,
  `spawn_batch_begin`, `spawn_batch_end`; worktree-инструменты
  `enter_worktree`, `exit_worktree` доступны.
- Модель корневой сессии — `deepseek-account/deepseek-flash`, high;
  preset `standard`.

Сохранённые артефакты хоста: `host-profile.json` — `package.json` профиля
`web` (в `dsh.profile.bundles` есть `dsh-ontoship`), `host-layouts.yaml` —
активная раскладка `fresh` изолированного хоста.

Вывод `roles_check` (`roles-check.txt`, сессия окружения
`session-94f4d580-d8ff-420e-94d2-5a0a4dd46544`; полная запись —
`transcripts/env-check.md`):

```text
profile: web
layout: fresh
pool: q38, glm-high, qmax
roles:
  chairman -> cash-latest (deepseek-account/deepseek-flash, max)
  critic -> qmax (qwen-token-plan-max/qwen4-max, medium)
  curator -> q38 (qwen-token-plan/qwen3.8-flash, xhigh)
  mechanic -> cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214, high)
  reviewer-code -> cash-plan (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214, max)
  reviewer-kb -> cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214, high)
  reviewer-spec -> qmax (qwen-token-plan-max/qwen4-max, medium)
  reviewer-tests -> cash-plan (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214, max)
  scout -> ds-low (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214, low)
  worker -> cash-latest-high (deepseek-account/deepseek-flash, high)
gaps: none
```

Хронология запуска — `runner.log`; состав сессий и их маршруты —
`session-list.json`.

Уборка: хост остановлен, каталог пробы удалён (`cleanup.log`).

## Примечание о запуске

Первый запуск копии профиля не загрузил плагины: относительные симлинки
`node_modules` в копии вели внутрь копии. Симлинки перевязаны на абсолюты,
хост перезапущен. Предварительный прогон `not-ready` до перезапуска
невалиден и в evidence не входит; все записи ниже — после перезапуска.
