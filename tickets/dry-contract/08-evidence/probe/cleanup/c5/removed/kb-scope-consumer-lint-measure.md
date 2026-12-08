# Удалено из docs/plans/kb-scope.md (раздел «Контекст») — лог замера lint на consumer-дереве

Перенесён дословно при чистке по контракту migrate (матрицы и логи — в evidence).
Источник: docs/plans/kb-scope.md, базовый коммит 9e769ce, строки 157–164.

## Оригинальный текст

Замерено в этом прогоне (2026-11-10, consumer-дерево):

```console
$ python3 .agents/skills/kb-search/gitmark.py lint | tail -1
19 ERR · 119 WARN  (2345 файлов · I4×19 · I5×119)
$ python3 .agents/skills/kb-search/gitmark.py lint docs/README.md | tail -1
19 ERR · 119 WARN  (2345 файлов · I4×19 · I5×119)
```
