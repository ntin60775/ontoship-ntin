# Ишью 01 — gitmark: корпус линта берёт не-KB markdown — 19 ERR I4 и 119 WARN I5 в consumer-репозитории

Статус: closed
Метки: —
Источник: GitHub #1
Проекция: https://github.com/ntin60775/ontoship-ntin/issues/1

## Симптом

В consumer-репозитории с docs-деревом, которое обслуживают другие гейты (DeepSeek Harness fork), `gitmark.py lint` даёт 138 находок, ни одна из которых не относится к KB:

```
19 ERR · 119 WARN  (2344 файлов · I4×19 · I5×119)
```

- **19 `ERR I4`** — markdown ожидаемых выводов тестов: `snapshots/**/system-prompt.expected.md` (18) и `apps/web/tests/expected/web-runtime-context/file-reference-prompt.expected.md` (1). Это записанные модельные промпты; в них стоят плейсхолдеры из шаблона — `<path/to/image.png>` и `dsh-session:<base64>`-URL. Править их нельзя: файлы сравниваются снапшот-тестами байт в байт, а ссылка — часть промпта, который видит модель.
- **119 `WARN I5`** — папки `docs/upgrade-guide/v<semver>/<item>/`. В каждой ровно три файла (`guide.md`, `guide.zh.md`, `guide.i18n.yaml`), и гейт репозитория `scripts/verify-upgrade-guides.ts` отвергает любой четвёртый файл по другому имени, так что `README.md`-индекс там физически невозможен.

Из-за этого `lint --strict` (exit 1) нельзя использовать как checkpoint прогона: он всегда красный по чужим файлам, а «чисто ли в KB» приходится вычитать руками (`grep` по префиксам путей).

## Почему так выходит

Корпус = «markdown, который git видит как файлы репозитория» (`iter_md` → `git_md_files`), минус `EXCLUDE_DIRS` (`.agents`, `vendor`, `node_modules`, …). В корпус попадают и генерируемые ожидаемые выводы, и любые `docs/**`-поддеревья, чью форму определяет внешний гейт.

Аргументы путей `lint` сужают только per-file проверки (это в docstring), но I4 и I5 считаются по глобальному графу ссылок и по скану папок — замерено:

```console
$ python3 .agents/skills/kb-search/gitmark.py lint docs/README.md
…
19 ERR · 119 WARN  (2344 файлов · I4×19 · I5×119)
```

то есть выборка одного файла KB не снимает ни одной находки из чужих деревьев; строка `checked` тоже считает весь репозиторий.

## Предлагаю

1. **Настраиваемый корпус KB вместо жёсткого «весь git-visible markdown».** Например `.gitmark/scope.json` в корне проекта: `{"include": ["docs", "README.md", "AGENTS.md", …], "exclude_prefixes": ["snapshots/", "apps/web/tests/expected/"], "exclude_dir_globs": ["**/tests/expected/"]}`. `iter_md` читает его, если файл есть; если нет — текущее поведение, обратная совместимость сохранена. `stat`, `search`, `map` и `lint` используют один и тот же корпус, чтобы «покрыто / не покрыто» считалось по одному определению.
2. **Исключение папки из I5 по маркеру, а не по префиксу пути.** `docs/upgrade-guide/.gitmark-ignore-index` (пустой файл) или поле в scope.json: I5 пропускает поддеревья, где индекс запрещён владельцем дерева, и `lint` это явно печатает (`I5 отключён для N папок: владелец — scripts/verify-upgrade-guides.ts`), чтобы молчание не выглядело чистотой.
3. **Сужать `checked` и глобальные проверки при явной выборке путей**, либо печатать две строки: «findings в выборке» и «findings вне выборки». Сейчас пользователь, передавший пути, получает вывод про весь репозиторий без предупреждения.
4. **Отдельный exit-код для «красно только вне KB-корпуса»**, чтобы `lint --strict` можно было честным образом ставить в checkpoint.

## Что делает consumer-репозиторий до фикса

- Контролирует «ноль находок внутри `docs/`, кроме `docs/upgrade-guide/`» отдельной проверкой прогона и отдельно докладывает 19 `ERR` из деревьев ожидаемых выводов.
- Не правит снапшот-файлы и не плодит индексы там, где их отвергает собственный гейт.

## Воспроизведение

```console
$ git clone <deepseek-harness fork> && cd deepseek-harness
$ python3 .agents/skills/kb-search/gitmark.py lint | sed 's/\x1b\[[0-9;]*m//g' | tail -1
19 ERR · 119 WARN  (… файлов · I4×19 · I5×119)
$ python3 .agents/skills/kb-search/gitmark.py lint | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^ERR|^WARN I5' | grep -vE 'upgrade-guide' | grep -c '^ERR'
19
```

Ожидаемое поведение после фикса: те же 19/119 либо не попадают в корпус (п.1), либо помечены как отключённые с явной причиной (п.2), и `lint --strict` выходит 0 на дереве, где внутри KB чисто.
