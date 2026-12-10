# Прогон на ontoship-ntin — проверка идемпотентности

Проект: `/home/prog7/home/dev/contrib/forks/ontoship-ntin`
(ветка `main`, HEAD `1fd2148`). Профиль DSH: `web`.
Способ проверки покрытия: инструмент хоста `roles_check` (не скрипт).

Реестра ролей в проекте нет: снят поставкой (тикет 04). Прогон проверяет
обратную ветку регламента — «переносить нечего» — и идемпотентность.

## Было → стало

| проект | было | стало |
|---|---|---|
| `ontoship-ntin` | `.agents/config.toml` нет; `layouts.yaml` = матрица продюсера, sha256 `0d87ea4e…`; 6 ролей, пробелов нет | те же файлы, тот же sha256; 6 ролей, пробелов нет |

## 1. Экспорт: реестра нет

```sh
$ ls -l .agents/config.toml
ls: невозможно получить доступ к '.agents/config.toml': Нет такого файла или каталога

$ git ls-files .agents/config.toml
(пусто)

$ git status --porcelain
(пусто)
```

Итог шага: `реестр отсутствует` → шаг 5, раскладку заново не сеять.

## 2. Засев и матрица

```sh
$ sha256sum ~/.dsh/ontoship/layouts.yaml
0d87ea4ebffad60f18520522d88486be6320359d72adfc8968b5f1fa76feeab2  /home/prog7/.dsh/ontoship/layouts.yaml

$ diff -u plugins/dsh-ontoship/layouts.example.yaml \
    ~/.dsh/ontoship/layouts.yaml
(пусто)

$ echo $?
0
```

Итог шага: файл уже засеян матрицей продюсера, правок нет.

## 3. `roles_check`, проход 1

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

Код 0: пробелов нет, все шесть ролей ядра покрыты.

## 4. Повторный проход — ничего не меняет

```sh
$ test -f ~/.dsh/ontoship/layouts.yaml && echo "layouts.yaml: present"
layouts.yaml: present

$ diff -u plugins/dsh-ontoship/layouts.example.yaml \
    ~/.dsh/ontoship/layouts.yaml
(пусто)

$ echo $?
0

$ sha256sum ~/.dsh/ontoship/layouts.yaml
0d87ea4ebffad60f18520522d88486be6320359d72adfc8968b5f1fa76feeab2  /home/prog7/.dsh/ontoship/layouts.yaml

$ git status --porcelain
(пусто)
```

`roles_check`, проход 2 — вывод побайтово тот же:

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

## Итог

Шаги 1–5 регламента на проекте без реестра: файл раскладки не изменился
(sha256 до и после совпал), проект не изменился (`git status` пуст),
отчёт `roles_check` совпал. Повторный проход ничего не меняет.