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

## Команда

```sh
cd /home/prog7/home/dev/contrib/forks/ontoship-ntin
env -u DSH_PROFILE DSH_HOME=/tmp/ontoship-smoke/dsh-home \
  node /home/prog7/home/dev/contrib/forks/deepseek-harness/apps/cli/lib/bin.js \
  --profile smoke --patch /tmp/ontoship-smoke/overlay.yml --json \
  'First call the roles_check tool. Then call spawn_role with role "curator",
   prompt "Reply with the single word: spawn-smoke-ok", and description
   "smoke spawn". Do not call any other tool.'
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

## Вывод `spawn_role` (дословно, из события `tool_result`)

```text
started agent-1 as curator on route q38
```

Ребёнок ответил ровно `spawn-smoke-ok`; финальный текст прогона:

```text
Подтверждаю: agent-1 завершён, смоук-спавн выполнен полностью
(запуск → ответ `spawn-smoke-ok` →finish). Дальше ничего не требуется.
```

## Строки журнала `routes.log` (дословно, JSONL)

```json
{"event":"layouts_seeded","time":"2026-12-10T08:31:15.093Z","path":"/tmp/ontoship-smoke/dsh-home/ontoship/layouts.yaml","source":"/home/prog7/home/dev/contrib/forks/ontoship-ntin/plugins/dsh-ontoship/layouts.example.yaml"}
{"role":"curator","route":"q38","time":"2026-12-10T08:31:22.382Z","session":"1cbb208c-561d-4268-80e4-4726fdda1ff6"}
```

Строка спавна несёт все четыре поля тикета: роль, маршрут, время,
идентификатор сессии ребёнка. Журнал этого прогона содержит ровно две
строки: одно создание файла и один спавн.