# Прогон на erp-demo — полный цикл со снятием реестра

Проект: `/home/prog7/home/dev/work/erp-demo`, ветка `main`.
Профиль DSH: `web`. Способ проверки покрытия: инструмент хоста
`roles_check` (не скрипт). `origin` у проекта не настроен.

## Было → стало

| проект | было | стало |
|---|---|---|
| `erp-demo` | `.agents/config.toml` под git (`f32c8015`, 7 ролей + пул); маршруты расходятся с матрицей в 4 местах | файла нет, удаление в коммите `0426dd41`; раскладка `fresh` засеяна матрицей + роль пака; `roles_check`: 7 ролей, пробелов нет |

## 1. Экспорт текущих значений

```sh
$ git status --porcelain
 M docs/plans/bus-mapping-module/README.md
?? .agents/config.toml.bak-20261123T154114
?? tests/e2e/test_gui_solo.py

$ git branch --show-current
main

$ git remote -v
(пусто)

$ git rev-parse HEAD
f32c801536e0ccf211ebef68caec0c2be2a725fd

$ sha256sum .agents/config.toml
1211aac02cc9a8e43a4908b66abf0f6fcd6a350e4256fb3416d6b879e606beda  .agents/config.toml
```

Содержимое реестра — в таблице экспорта; прежняя копия
`.agents/config.toml.bak-20261123T154114` (untracked, не тронута) —
не источник.

### Экспорт: роль → реестр → матрица → итог

| роль | реестр `erp-demo` | матрица продюсера | итог |
|---|---|---|---|
| `reviewer-spec` | `qwen-token-plan-max/qwen4-max`, `medium` | `qmax`: то же | совпало |
| `reviewer-tests` | `qwen-token-plan-glm/glm-5.3`, `high` | `glm-high`: `glm-5.4`, `high` | матрица |
| `reviewer-code` | `deepseek-account/deepseek-flash`, `max` | `cash`: то же | совпало |
| `reviewer-kb` | `qwen-token-plan/qwen3.8-flash`, `xhigh` | `q38`: то же | совпало |
| `critic` | `qwen-token-plan-max/qwen4-max`, `xhigh` | `glm-high`: `glm-5.4`, `high` | матрица |
| `curator` | `deepseek-account/deepseek-flash`, `low` | `q38`: `qwen3.8-flash`, `xhigh` | матрица |
| `reviewer-1c-regulations` | `qwen-token-plan-deepseek/deepseek-v4.1-flash-1017`, `max` | строки нет: роль пака | вручную → `cash-plan` |
| пул `[validation]` | `deepseek-flash/max`, `qwen3.8-flash/xhigh`, `glm-5.3/high` | `[q38, glm-high, qmax]` | матрица |

Расхождения (`reviewer-tests`, `critic`, `curator`, пул) сняты: значения
реестра в раскладку не перенесены. Роль пака — единственная ручная
строка, по «Ограничениям» плана.

## 2. Именованная копия раскладки

```sh
$ cp -a ~/.dsh/ontoship/layouts.yaml \
    ~/.dsh/state/ontoship/layouts.pre-delegation-presets.20261210T094100Z.yaml

$ ls -l ~/.dsh/state/ontoship/layouts.pre-delegation-presets.20261210T094100Z.yaml
-rw------- 1 prog7 prog7 2336 дек 10 11:09 /home/prog7/.dsh/state/ontoship/layouts.pre-delegation-presets.20261210T094100Z.yaml

$ sha256sum ~/.dsh/ontoship/layouts.yaml \
    ~/.dsh/state/ontoship/layouts.pre-delegation-presets.20261210T094100Z.yaml
0d87ea4ebffad60f18520522d88486be6320359d72adfc8968b5f1fa76feeab2  /home/prog7/.dsh/state/ontoship/layouts.yaml
0d87ea4ebffad60f18520522d88486be6320359d72adfc8968b5f1fa76feeab2  /home/prog7/.dsh/state/ontoship/layouts.pre-delegation-presets.20261210T094100Z.yaml
```

Копия из акта: `~/.dsh/state/ontoship/layouts.pre-delegation-presets.20261210T094100Z.yaml`.

## 3. Засев по матрице

Исходный файл был побайтово равен матрице (шаг 2 прогона ontoship).
Правка — роль пака во всех раскладках файла:

```diff
$ diff -u plugins/dsh-ontoship/layouts.example.yaml \
    ~/.dsh/ontoship/layouts.yaml
--- plugins/dsh-ontoship/layouts.example.yaml	2026-12-10 10:24:23.694693030 +0200
+++ /home/prog7/.dsh/ontoship/layouts.yaml	2026-12-10 11:42:19.925006886 +0200
@@ -67,6 +67,7 @@
       reviewer-kb: q38
       critic: glm-high
       curator: q38
+      reviewer-1c-regulations: cash-plan
   - name: crisis
     active: false
     pool: [q38, qmax]
@@ -77,6 +78,7 @@
       reviewer-kb: q38
       critic: glm-high
       curator: glm-high
+      reviewer-1c-regulations: cash-plan
   - name: crisis-dry
     active: false
     pool: [q38, glm-high]
@@ -86,4 +88,5 @@
       reviewer-code: cash
       reviewer-kb: q38
       critic: glm-high
-      curator: cash-wait
\ В конце файла нет новой строки
+      curator: cash-wait
+      reviewer-1c-regulations: cash-plan
\ В конце файла нет новой строки
```

Роль пака добавлена в `fresh`, `crisis`, `crisis-dry`: смена активной
раскладки не снимает покрытие. Тройка реестра
(`qwen-token-plan-deepseek/deepseek-v4.1-flash-1017`, `max`) совпала с
маршрутом `cash-plan` матрицы.

Проверка, что значения реестра не перенесены:

```sh
$ grep -n "glm-5\.3\|level.*low\|qwen4-max.*xhigh\|deepseek-flash.*low" \
    ~/.dsh/ontoship/layouts.yaml
(пусто)

$ echo $?
1
```

## 4. `roles_check` в проекте

```text
profile: web
layout: fresh
pool: q38, glm-high, qmax
roles:
  critic -> glm-high (qwen-token-plan-glm/glm-5.4, high)
  curator -> q38 (qwen-token-plan/qwen3.8-flash, xhigh)
  reviewer-1c-regulations -> cash-plan (qwen-token-plan-deepseek/deepseek-v4.1-flash-1017, max)
  reviewer-code -> cash (deepseek-account/deepseek-flash, max)
  reviewer-kb -> q38 (qwen-token-plan/qwen3.8-flash, xhigh)
  reviewer-spec -> qmax (qwen-token-plan-max/qwen4-max, medium)
  reviewer-tests -> glm-high (qwen-token-plan-glm/glm-5.4, high)
gaps: none
```

Код 0: шесть ролей ядра и роль пака покрыты, пробелов нет.

## 5. Снятие реестра актом деплоя

Копия реестра:

```sh
$ cp -a .agents/config.toml \
    ~/.dsh/state/ontoship/erp-demo.config.toml.pre-delegation-presets.20261210T094130Z.toml

$ sha256sum .agents/config.toml \
    ~/.dsh/state/ontoship/erp-demo.config.toml.pre-delegation-presets.20261210T094130Z.toml
1211aac02cc9a8e43a4908b66abf0f6fcd6a350e4256fb3416d6b879e606beda  .agents/config.toml
1211aac02cc9a8e43a4908b66abf0f6fcd6a350e4256fb3416d6b879e606beda  /home/prog7/.dsh/state/ontoship/erp-demo.config.toml.pre-delegation-presets.20261210T094130Z.toml
```

Удаление и коммит только этого файла:

```sh
$ git rm .agents/config.toml
rm '.agents/config.toml'

$ git commit -m "chore(ontoship): реестр ролей снят — маршруты живут в раскладке хоста" \
    -- .agents/config.toml
[main 0426dd415] chore(ontoship): реестр ролей снят — маршруты живут в раскладке хоста
 1 file changed, 37 deletions(-)
 delete mode 100644 .agents/config.toml

$ git log -1 --format='%H %s'
0426dd41586e7e57be13ae09a3ed65c4c254ce87 chore(ontoship): реестр ролей снят — маршруты живут в раскладке хоста

$ git show --stat --oneline HEAD
0426dd415 chore(ontoship): реестр ролей снят — маршруты живут в раскладке хоста
 .agents/config.toml | 37 -------------------------------------
 1 file changed, 37 deletions(-)
```

Чужие правки не тронуты:

```sh
$ git status --porcelain
 M docs/plans/bus-mapping-module/README.md
?? .agents/config.toml.bak-20261123T154114
?? tests/e2e/test_gui_solo.py

$ git ls-files .agents/config.toml
(пусто)

$ ls -l .agents/config.toml
ls: невозможно получить доступ к '.agents/config.toml': Нет такого файла или каталога
```

Push: `origin` не настроен — `sync: origin не настроен, коммит не
отправлен`. Готовность от remote не зависит.

### Акт в реестре потребителей

Запись `deploy_log` продюсера (`action: remove registry erp-demo`),
под `flock`, атомарная замена через временный файл:

```json
{
  "at": "2026-12-10T11:41:48+02:00",
  "actor": "worker-05 (DSH subagent, delegation-presets тикет 05; оркестратор lead)",
  "action": "remove registry erp-demo",
  "consumer": "erp-demo",
  "result": "ok",
  "followups": [
    {
      "kind": "consumer-fresh-session",
      "owner": "consumer:erp-demo",
      "done": false,
      "note": "Реестр ролей снят по регламенту docs/ops/registry-migration.md. Профиль web, раскладка fresh: роли ядра и роль пака reviewer-1c-regulations -> cash-plan покрыты, roles_check: gaps none. Копия раскладки до правки: /home/prog7/.dsh/state/ontoship/layouts.pre-delegation-presets.20261210T094100Z.yaml. Копия реестра: /home/prog7/.dsh/state/ontoship/erp-demo.config.toml.pre-delegation-presets.20261210T094130Z.toml (sha256 1211aac02cc9a8e43a4908b66abf0f6fcd6a350e4256fb3416d6b879e606beda). Коммит erp-demo: 0426dd41586e7e57be13ae09a3ed65c4c254ce87 (main, только удаление .agents/config.toml). Sync-пробел: origin не настроен, коммит не отправлен. Свежая сессия: проверить roles_check (включая роль пака) и отсутствие .agents/config.toml."
    }
  ]
}
```

Валидатор реестра:

```sh
$ python3 .agents/skills/consumer-registry/scripts/registry_check.py \
    .agents/registry.local.json
OK: .agents/registry.local.json (consumer-registry/1)
```

## Итог

Раскладка засеяна по матрице продюсера, расхождения сняты, роль пака
заведена вручную, `roles_check` без пробелов, реестр снят актом деплоя
с коммитом `0426dd41` в `main`. `origin` нет — sync-пробел назван.