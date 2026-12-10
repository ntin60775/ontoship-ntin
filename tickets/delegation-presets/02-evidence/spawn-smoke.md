# Живая проба `spawn_role` — временный профиль

- **Профиль:** `smoke`, создан `dsh --profile smoke --from-default-profile headless`
  в изолированном `DSH_HOME=/tmp/ontoship-smoke/dsh-home`. Живой профиль
  оператора (`web`, `~/.dsh`) не монтировался: `plugin_manager` не
  вызывался, в `~/.dsh` ничего не писалось.
- **Раскладка:** `fresh`, активная; роль `curator` → маршрут `q38`
  (`qwen-token-plan` / `qwen3.8-flash`, уровень `xhigh`). Это дешёвый
  маршрут раскладки; `glm-5.4` и `qwen4-max` в пробе не участвовали.
- **Плагин:** поставлен линком в профиль,
  `dsh plugin --profile smoke add /home/prog7/home/dev/contrib/forks/ontoship-ntin/plugins/dsh-ontoship`
  → `dsh-ontoship link:...`, `dsh.profile.bundles` профиля получил
  `dsh-ontoship`.
- **LLM-маршрут профиля:** оверлей `--patch /tmp/ontoship-smoke/overlay.yml`
  поднимает провайдера `qwen-token-plan` (`apiKeyEnv:
  QWEN_TOKEN_PLAN_API_KEY`) и ставит его же моделью по умолчанию. Строка
  `credentials` этим оверлеем включена и читает существующее хранилище
  креденшелов оператора **только на чтение**; значения ключей не
  печатались и в артефакты не попали.
- **Файл раскладки и журнал:** первый старт создал
  `/tmp/ontoship-smoke/dsh-home/ontoship/layouts.yaml` из поставляемого
  `layouts.example.yaml` и записал это в журнал (строка ниже).
- **Пачка:** явная — `spawn_batch_begin`, затем `spawn_role`, затем
  `spawn_batch_end`; маршрут и хеш файла зафиксированы на начале пачки.

## Команда

```sh
cd /home/prog7/home/dev/contrib/forks/ontoship-ntin
env -u DSH_PROFILE DSH_HOME=/tmp/ontoship-smoke/dsh-home \
  node /home/prog7/home/dev/contrib/forks/deepseek-harness/apps/cli/lib/bin.js \
  --profile smoke --patch /tmp/ontoship-smoke/overlay.yml --json \
  'You are testing the OntoShip spawn tools. Do exactly this:
   (1) call roles_check and keep its output;
   (2) call spawn_batch_begin;
   (3) call spawn_role with role "curator", slot "role",
       prompt "Reply with the single word: spawn-smoke-ok",
       description "smoke spawn";
   (4) call spawn_batch_end.
   Do not call any other tool. Report the four tool results.'
```

`exit=0`.

## Вывод `roles_check` (дословно, из события `tool_result`)

```text
profile: smoke
layout: fresh
pool: q38, glm-high, qmax
roles:
  critic -> glm-high (qwen-token-plan-glm/glm-5.4, high)
  curator -> q38 (qwen-token-plan/qwen3.8-flash, xhigh)
  reviewer-code -> cash (deepseek-account/deepseek-flash, max)
  reviewer-kb -> q38 (qwen-token-plan/qwen3.8-flash, xhigh)
  reviewer-spec -> qmax (qwen-token-plan-max/qwen4-max, medium)
  reviewer-tests -> glm-high (qwen-token-plan-glm/glm-5.4, high)
gaps: none
```

Пробелов нет, поэтому вызов успешен (нулевой код).

## Выводы пачки и `spawn_role` (дословно, из событий `tool_result`)

```text
opened spawn batch fresh@0d87ea4ebffa#1 on layout fresh
started agent-1 as curator (role slot) on route q38
closed spawn batch fresh@0d87ea4ebffa#1
```

Ребёнок ответил ровно `spawn-smoke-ok`; финальный текст прогона:

```text
Smoke test fully green: `agent-1` (curator route q38) replied exactly
`spawn-smoke-ok` and finished. Spawn → run → reply → finish chain works
end to end.
```

## Строки журнала `routes.log` (дословно, JSONL)

```json
{"event":"layouts_seeded","time":"2026-12-10T08:42:07.544Z","path":"/tmp/ontoship-smoke/dsh-home/ontoship/layouts.yaml","source":"/home/prog7/home/dev/contrib/forks/ontoship-ntin/plugins/dsh-ontoship/layouts.example.yaml"}
{"role":"curator","route":"q38","time":"2026-12-10T08:42:15.301Z","session":"1eb3c71d-e2ea-4a18-ac36-c4921a23eb4a"}
```

Строка спавна несёт все четыре поля тикета: роль, маршрут, время,
идентификатор сессии ребёнка. Журнал этого прогона содержит ровно две
строки: одно создание файла и один спавн.