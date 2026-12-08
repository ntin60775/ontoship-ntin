# К9.4 — проба: ишью заводится в репозитории без origin

Спека: [dry-contract.md](../../../docs/plans/dry-contract.md), Г9; тикет
[09-local-autonomy.md](../09-local-autonomy.md). Проба реальная: копия
среза в `/tmp`, свой `git init`, origin не добавлялся; шаги — раздел
«Ишью» и «Синхронизация» скилла `ship`.

## Стенд

```sh
mkdir -p /tmp/dry-contract-09-probe/no-origin
tar -c --exclude=.git --exclude=.gitmark --exclude=.agents --exclude='*-map.html' . \
  | tar -x -C /tmp/dry-contract-09-probe/no-origin
cd /tmp/dry-contract-09-probe/no-origin && git init -q -b main
git -c user.name=probe -c user.email=probe@local add -A
git -c user.name=probe -c user.email=probe@local commit -qm "probe base: срез тикета 09 без origin"
git remote -v        # пусто
```

## Прогон

```
=== 1. git remote -v
(пусто: origin нет)

=== 2. заводим ишью локально по разделу «Ишью» скилла ship
issues/22-no-origin-probe.md: создан
index line: 1
статус в файле: Статус: open

=== 3. push не требуется и некуда
fatal: Не настроена точка назначения для отправки.  (rc=128)

=== 4. sync-gap
HEAD: 6a066e8 ишью 22: локальная заводка без origin
коммитов не отправлено: 2
sync: origin не настроен, 2 коммита не отправлено
PR-путь и CI: недоступны (origin нет)

=== 5. платформа не участвовала
gh issue create в скилле ship: 0 вхождений
```

Полный лог: [no-origin-probe.log](no-origin-probe.log).

## Что доказано

- Ишью заводится локально без remote: файл `issues/22-no-origin-probe.md`
  по контракту трекера плюс строка индекса; коммит лёг в локальный `main`.
- Платформа не требуется: `gh` не вызывался, ишью-файл — источник истины;
  проекция остаётся опциональной.
- Sync-gap назван строкой `sync: origin не настроен, 2 коммита не
  отправлено`; PR/CI — «недоступны (origin нет)», а не «не пройдены».
- Push не выполняется и не может: у репозитория нет точки назначения
  (`fatal`, rc=128); проход от этого не останавливается.
- Идемпотентность индекса: заводка ишью — одна строка; повторный прогон
  init-шага трекера файл не трогает (правило «файл есть — не трогай»).

Пробел стенда: проба — копия рабочего дерева среза, а не коммита; срез
фиксируется merge-коммитом тикета. Каталог `/tmp` эфемерный, в репозиторий
не попадает.