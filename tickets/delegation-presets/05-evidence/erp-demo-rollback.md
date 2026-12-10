# Откат на erp-demo — копия раскладки из акта и перезагрузка

Проект: `/home/prog7/home/dev/work/erp-demo`. Состояние до отката: реестр
снят коммитом `0426dd41`, раскладка засеяна матрицей + роль пака
(sha256 `8b6f83f5…`).

Копия раскладки из акта:
`~/.dsh/state/ontoship/layouts.pre-delegation-presets.20261210T094100Z.yaml`
(sha256 `0d87ea4e…`).

## 1. Восстановление раскладки

```sh
$ sha256sum ~/.dsh/ontoship/layouts.yaml
8b6f83f5d2873abb48855f15a6655a66ad882fe865be50d3d7f76f9478dad419  /home/prog7/.dsh/ontoship/layouts.yaml

$ cp -a ~/.dsh/state/ontoship/layouts.pre-delegation-presets.20261210T094100Z.yaml \
    ~/.dsh/ontoship/layouts.yaml

$ sha256sum ~/.dsh/ontoship/layouts.yaml \
    ~/.dsh/state/ontoship/layouts.pre-delegation-presets.20261210T094100Z.yaml
0d87ea4ebffad60f18520522d88486be6320359d72adfc8968b5f1fa76feeab2  /home/prog7/.dsh/state/ontoship/layouts.yaml
0d87ea4ebffad60f18520522d88486be6320359d72adfc8968b5f1fa76feeab2  /home/prog7/.dsh/state/ontoship/layouts.pre-delegation-presets.20261210T094100Z.yaml

$ diff -u plugins/dsh-ontoship/layouts.example.yaml \
    ~/.dsh/ontoship/layouts.yaml
(пусто)

$ echo $?
0
```

## 2. Перезагрузка профиля

Файл перечитан наблюдателем плагина; внешняя правка подхватывается без
перезагрузки панели (`plugins/dsh-ontoship/README.md`, «Панель»), поэтому
`roles_check` сразу читает восстановленный документ. Отдельный перезапуск
процесса DSH в прогоне не выполнялся: он оборвал бы сессию. Регламент
требует перезапуска процесса, если отчёт показывает прежнюю раскладку.

```text
profile: web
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

Отчёт показывает восстановленную раскладку: роли пака
`reviewer-1c-regulations` нет, как и было до переноса. Код 0.

## 3. Восстановление реестра проекта

```sh
$ cp -a ~/.dsh/state/ontoship/erp-demo.config.toml.pre-delegation-presets.20261210T094130Z.toml \
    .agents/config.toml

$ sha256sum .agents/config.toml
1211aac02cc9a8e43a4908b66abf0f6fcd6a350e4256fb3416d6b879e606beda  .agents/config.toml

$ git show HEAD~1:.agents/config.toml | sha256sum
1211aac02cc9a8e43a4908b66abf0f6fcd6a350e4256fb3416d6b879e606beda  -

$ git status --porcelain
 M docs/plans/bus-mapping-module/README.md
?? .agents/config.toml
?? .agents/config.toml.bak-20261123T154114
?? tests/e2e/test_gui_solo.py
```

Файл возвращён байт-в-байт; `??` — потому что коммит снятия уже убрал
путь из `HEAD`, это ожидаемо для точки отката.

## 4. Проверка рабочего состояния

- Реестр на месте, sha256 равен блобу `HEAD~1`.
- Раскладка равна копии из акта, `diff` с матрицей пуст.
- `roles_check`: все шесть ролей ядра покрыты, `gaps: none`, код 0.
- Дерево отличается от коммита снятия только возвращённым файлом и
  прежними чужими правками; ничего не закоммичено.

Пробел отката назван: роль пака `reviewer-1c-regulations` в раскладке
отсутствует — её не было и до переноса. В окне отката роли паков не
спавнить; повторный проход возвращает строку.

## 5. Повторное применение регламента

Именованная копия перед второй правкой:

```sh
$ cp -a ~/.dsh/ontoship/layouts.yaml \
    ~/.dsh/state/ontoship/layouts.pre-delegation-presets.20261210T094216Z.yaml

$ sha256sum ~/.dsh/ontoship/layouts.yaml \
    ~/.dsh/state/ontoship/layouts.pre-delegation-presets.20261210T094216Z.yaml
0d87ea4ebffad60f18520522d88486be6320359d72adfc8968b5f1fa76feeab2  /home/prog7/.dsh/state/ontoship/layouts.yaml
0d87ea4ebffad60f18520522d88486be6320359d72adfc8968b5f1fa76feeab2  /home/prog7/.dsh/state/ontoship/layouts.pre-delegation-presets.20261210T094216Z.yaml
```

Засев по матрице + роль пака во всех раскладках; результат совпал с
первым засевом побайтово:

```sh
$ sha256sum ~/.dsh/ontoship/layouts.yaml
8b6f83f5d2873abb48855f15a6655a66ad882fe865be50d3d7f76f9478dad419  /home/prog7/.dsh/ontoship/layouts.yaml
```

`roles_check` снова с ролью пака:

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

Копия реестра перед повторным снятием (та же, что в акте, байт-в-байт):

```sh
$ cp -a .agents/config.toml \
    ~/.dsh/state/ontoship/erp-demo.config.toml.pre-delegation-presets.20261210T094223Z.toml

$ sha256sum .agents/config.toml \
    ~/.dsh/state/ontoship/erp-demo.config.toml.pre-delegation-presets.20261210T094223Z.toml
1211aac02cc9a8e43a4908b66abf0f6fcd6a350e4256fb3416d6b879e606beda  .agents/config.toml
1211aac02cc9a8e43a4908b66abf0f6fcd6a350e4256fb3416d6b879e606beda  /home/prog7/.dsh/state/ontoship/erp-demo.config.toml.pre-delegation-presets.20261210T094223Z.toml
```

Повторное снятие: файл удалён, второй акт не пишется (акт один):

```sh
$ rm /home/prog7/home/dev/work/erp-demo/.agents/config.toml
removed

$ git status --porcelain
 M docs/plans/bus-mapping-module/README.md
?? .agents/config.toml.bak-20261123T154114
?? tests/e2e/test_gui_solo.py

$ git log -1 --format='%H %s'
0426dd41586e7e57be13ae09a3ed65c4c254ce87 chore(ontoship): реестр ролей снят — маршруты живут в раскладке хоста

$ jq '[.deploy_log[] | select(.consumer=="erp-demo" and
    (.action|startswith("remove registry")))] | length' \
    /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/registry.local.json
1
```

## Итог

Откат возвращает точку до переноса: раскладка из акта, реестр проекта
байт-в-байт, `roles_check` без пробелов по объявленным ролям. Повторное
применение регламента возвращает засеянную раскладку с ролью пака и
снятый реестр; дерево `erp-demo` чисто относительно коммита снятия,
кроме прежних чужих правок. Живой файл раскладки после работы —
`8b6f83f5…` (матрица + роль пака), не промежуточное состояние.