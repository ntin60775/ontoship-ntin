# kb-scope — Consumer-замер (был в «Контекст» до правки; дословно)

Замерено в этом прогоне (2026-11-10, consumer-дерево):

```console
$ python3 .agents/skills/kb-search/gitmark.py lint | tail -1
19 ERR · 119 WARN  (2345 файлов · I4×19 · I5×119)
$ python3 .agents/skills/kb-search/gitmark.py lint docs/README.md | tail -1
19 ERR · 119 WARN  (2345 файлов · I4×19 · I5×119)
```

Находки: `snapshots/` — 18 `ERR I4`, `apps/web/tests/expected/` — 1 `ERR I4`,
`docs/upgrade-guide/` — 119 `WARN I5`. Три префикса закрывают все 138. В consumer
4423 из 5084 `*.md` лежат вне `docs/`; снапшоты содержат литеральный
