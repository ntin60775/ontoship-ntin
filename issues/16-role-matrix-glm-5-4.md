# Ишью 16 — Матрица ролей: перевести GLM-маршрут на glm-5.4

Статус: closed
Метки: enhancement
Источник: GitHub #16
Проекция: https://github.com/ntin60775/ontoship-ntin/issues/16

## Что нужно сделать

Перевести GLM-маршрут матрицы ролей с `glm-5.3` на `glm-5.4` и обновить носители матрицы в продюсере.

Модель `glm-5.4` доступна в Token Plan с 2026-12-04 ([Token Plan product updates](https://docs.qwencloud.com/token-plan/token-plan-product-updates)), спека сверена живыми запросами к `https://token-plan.maas.qwencloudapi.com/compatible-mode/v1`:

| Параметр | Факт |
|---|---|
| `/models` | `glm-5.4` в ответе (рядом остаются `glm-5.2`, `glm-5.3`) |
| контекст / выход | 1 048 576 / 131 072; `max_tokens: 131073` отвергается ответом «Range of max_tokens should be [1, 131072]» |
| вход | text + image (image-часть доходит, `prompt_tokens_details.image_tokens` непустой) |
| `reasoning_effort` | ровно `low`, `high`, `max`; `medium` и `xhigh` → 400 «must be one of: 'low', 'high', 'max'» |
| thinking | `enable_thinking: false` отвергается («restricted to True») — модель думает всегда |

Карточка модели: [glm-5.4 в Model Studio](https://www.alibabacloud.com/help/zh/model-studio/glm-5-4).

## Носители, которые правятся вместе

1. `skills/init/roles.py` — `ROLE_ROUTES`, строка `("reviewer-tests", "qwen-token-plan-glm/glm-5.3", "high")` → `qwen-token-plan-glm/glm-5.4`, уровень `high` не меняется.
2. Там же `POOL_ROUTES` — третья строка `("qwen-token-plan-glm/glm-5.3", "high")` → `glm-5.4`. Пул требует три модели, разные по model-части; после замены условие держится.
3. `skills/init/SKILL.md` — таблица матрицы (строки 172–177), строка `reviewer-tests`.
4. Парити-тест матрицы (`tests/test_role_registry.py`) — падает на расхождении носителей, поэтому идёт тем же коммитом.
5. `.agents/config.toml` самого продюсера (строки 12 и 35) — это его собственный реестр; его выравнивает `sync_config.py` из матрицы, отдельная ручная правка не нужна, если гнать sync после шага 1.

Дальше потребители получают `glm-5.4` штатно: `install.sh --copy` → `init` → `sync_config.py` сверяет `.agents/config.toml` с матрицей и пишет расхождение.

## Критерии готовности

- `roles.py` и таблица в `SKILL.md` называют `glm-5.4`; `pytest` по `role_registry` и `canon_sync` зелёный.
- На чистой копии потребителя `init` + `sync_config.py --check` дают «already matches», а `.agents/config.toml` содержит `qwen-token-plan-glm/glm-5.4` с `high`.
- Прогон `list_subagent_models` на маршруте `qwen-token-plan-glm` отдаёт `glm-5.4` (в DSH-профиле машины это уже так).

## Смежный пробел (не блокирует)

Маршруты матрицы нигде не сверяются с живым каталогом провайдера: расхождение видно только по упавшему вызову. В runbook DSH нашлась такая же дрейф-ссылка — таблица называла `qwen4-max-preview` при живом `qwen4-max`. Стоит решить отдельно: сверка матрицы с каталогом в `deploy` или в `init --check` (тогда мёртвый id ловится до поставки, а не в роли).

## Контекст

В DeepSeek Harness на этой машине маршрут уже переведён: профиль `~/.dsh/profiles/web/cordis.patch.yml` отдаёт `qwen-token-plan-glm/glm-5.4` (1M контекст, 128K выход, text+image, уровни `high`/`max`), реестр ролей харнесса и runbook обновлены коммитом `dce43dd5cd`. Гоняли смоук-субагентом на этом маршруте — ответ пришёл.
