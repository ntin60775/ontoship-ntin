# erp-demo — install --check read-only (К8.4)

Спека: [dry-contract.md](../../../docs/plans/dry-contract.md), Г8;
тикет 08, критерий К8.4. Ожидание: `install.sh --check` только читает;
потребитель не мутирован.

Потребитель: `/home/prog7/home/dev/work/erp-demo` — путь из
машино-локального `.agents/registry.local.json` (запись `erp-demo`). HEAD
`f32c801`, состояние
владельца до пробы уже было грязным: `M docs/plans/bus-mapping-module/README.md`,
`?? .agents/config.toml.bak-20261123T154114`, `?? tests/e2e/test_gui_solo.py`.
Эти правки не трогались.

## Прогон

```
$ scripts/install.sh --check /home/prog7/home/dev/work/erp-demo
ok kb-search (copy)
drift: kb-curate: directory differs from the source
drift: init: directory differs from the source
drift: grilling: directory differs from the source
drift: to-tickets: directory differs from the source
drift: ship: directory differs from the source
ok testing (copy)
drift: critic: directory differs from the source
ok onto-doc (copy)
drift: pack: directory differs from the source
ok deliver (copy)
drift: migrate: missing
ok pack org-dev-regulations
check: 8 skill(s) drifted
exit 1
```

Полный вывод — [erp-check.log](erp-check.log).

## Доказательство «не мутирован»

Снимок дерева до и после прогона: все файлы вне `.git`, путь + размер +
mtime.

```
before: 127497 files; after: 127497 files
diff of snapshots: empty  →  SNAPSHOT_IDENTICAL
```

Артефакт снимков — [erp-snapshot.sha256](erp-snapshot.sha256): sha256 обоих
списков совпадает (`d7e09e3a…430b`), строк 127497.

`git rev-parse HEAD` и `git status --porcelain` после прогона — те же, что
до: `f32c801`, три прежние правки владельца на месте.

## Чтение

`--check` — read-only: ни одного нового или изменённого файла. Красный
`exit 1` — состояние установки erp-demo (старая copy-раскладка, восемь
бандлов расходятся с текущим ядром, `migrate` отсутствует), а не мутация.
Обновление erp-demo в скоуп тикета не входит: живой потребитель не
трогается (решение 7 спеки — проба на `/tmp`-копии, erp-demo только
`--check`).