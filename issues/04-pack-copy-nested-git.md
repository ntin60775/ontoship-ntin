# Ишью 04 — install.sh --copy --pack: копия пака несёт .git источника — ложный «copy differs» и вложенный репозиторий

Статус: closed
Метки: —
Источник: GitHub #4
Проекция: https://github.com/ntin60775/ontoship-ntin/issues/4

## Факт

`install_pack_copy` копирует каталог источника целиком (`cp -a` / rsync, исключения только `__pycache__`/`*.pyc`); `is_copy_of` сравнивает включая `.git`.

## Следствия

1. В копии пака у потребителя живёт git-история орг-репо: вложенный репозиторий в `.agents/packs/<name>/`; при появлении gitignore-строки `git add` увидит nested repo.
2. Любое изменение `.git` источника (даже пустой коммит; чтение `git status` обновляет index) → ложный отказ «copy differs» при неизменном контенте норм.

## Воспроизводство

```sh
install.sh --copy --pack <source> <project>   # copied pack
git -C <source> commit --allow-empty -m x     # меняется только .git
install.sh --copy --pack <source> <project>   # copy differs (exit 1)
diff -r -x .git <project>/.agents/packs/<name> <source>  # пусто, exit 0
```

## Ожидание

copy-канал копирует и сравнивает содержимое пака без `.git` (исключить `.git` в `install_pack_copy` и `is_copy_of`).

## Контекст

Обнаружено репетицией юнита org-regulations-delivery (репо 1C-DSH): холодные исполнители пак-шага, пробы A/B/C (отчёт tickets/org-regulations-delivery/evidence/T5-rehearsal-report.md). Протокол pack-deploy (contour-deploy) защищён: пустой инвентарь при «copy differs» = именованный стоп, снос запрещён. Дефект продюсера остаётся. Окружение: ontoship-ntin b033a62.
