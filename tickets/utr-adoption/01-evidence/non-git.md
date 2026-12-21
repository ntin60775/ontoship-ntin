# К1.3 — доказательства вне git

Личный клон upstream создан по SSH из `loadkpi/simplified-technical-russian-skill`
и закреплён на коммите `6994651c03178d02431fe7f692fdb3c94a5ba825`.
Вендоренная копия лежит в `skills/simplified-technical-russian/`.
Глобальные ссылки указывают на корневой чекаут продюсера; после merge
worktree целевой каталог `skills/simplified-technical-russian` существует там.

## Команды

```text
$ git -C ~/home/dev/personal/simplified-technical-russian rev-parse HEAD
6994651c03178d02431fe7f692fdb3c94a5ba825
$ git -C ~/home/dev/personal/simplified-technical-russian log -1 --oneline
6994651 Добавить тест ошибки обхода каталога при os.walk (#2)
$ git -C ~/home/dev/personal/simplified-technical-russian status --short
$ ls -l ~/.agents/skills/simplified-technical-russian ~/.agents/glossary.json
lrwxrwxrwx 1 prog7 prog7 98 дек 21 15:53 /home/prog7/.agents/glossary.json -> /home/prog7/home/dev/contrib/forks/ontoship-ntin/skills/simplified-technical-russian/glossary.json
lrwxrwxrwx 1 prog7 prog7 84 дек 21 15:53 /home/prog7/.agents/skills/simplified-technical-russian -> /home/prog7/home/dev/contrib/forks/ontoship-ntin/skills/simplified-technical-russian
$ readlink ~/.agents/skills/simplified-technical-russian
/home/prog7/home/dev/contrib/forks/ontoship-ntin/skills/simplified-technical-russian
$ readlink ~/.agents/glossary.json
/home/prog7/home/dev/contrib/forks/ontoship-ntin/skills/simplified-technical-russian/glossary.json
```

## Копия глобального AGENTS.md до правки

Копия снята перед правкой в `tickets/utr-adoption/01-evidence/global-AGENTS.before.md`.

```text
$ ls -l tickets/utr-adoption/01-evidence/global-AGENTS.before.md
-rw-rw-r-- 1 prog7 prog7 17022 дек 21 15:42 tickets/utr-adoption/01-evidence/global-AGENTS.before.md
$ wc -l tickets/utr-adoption/01-evidence/global-AGENTS.before.md
125 tickets/utr-adoption/01-evidence/global-AGENTS.before.md
$ grep -n 'Можно материться' tickets/utr-adoption/01-evidence/global-AGENTS.before.md
27:- Можно материться, если в тему. Простой язык — не канцелярит и не официоз.
```
