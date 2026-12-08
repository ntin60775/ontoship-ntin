# К9.4 — проба: ишью заводится в репозитории без origin

Спека: [dry-contract.md](../../../docs/plans/dry-contract.md), Г9; тикет
[09-local-autonomy.md](../09-local-autonomy.md). Проба реальная: копия
среза в `/tmp`, свой `git init`, origin не добавлялся; шаги — разделы
«Ишью» и «Синхронизация» скилла `ship`. Лог и этот текст — один прогон.

## Стенд

```sh
tar -c --exclude=.git --exclude=.gitmark --exclude=.agents --exclude='*-map.html' \
    --exclude='__pycache__' . | tar -x -C /tmp/dry-contract-09-probe/no-origin
cd /tmp/dry-contract-09-probe/no-origin
git init -q -b main
git -c user.name=probe -c user.email=probe@local add -A
git -c user.name=probe -c user.email=probe@local commit -qm "probe base: срез тикета 09 без origin"
```

## Прогон

Дословно из [no-origin-probe.log](no-origin-probe.log):

```
### 1. remote
$ git remote -v
(пусто: origin нет)

### 2. ишью заводится локально по разделу «Ишью» скилла ship
$ cat > issues/13-no-origin-probe.md   # шапка: Статус/Метки/Источник/Проекция
$ printf '%s\n' '- [13 — ...](13-no-origin-probe.md) — open; метки: —' >> issues/README.md
файл: создан
строка индекса: 1
статус в файле: Статус: open

### 3. push не требуется и некуда
$ git push
fatal: Не настроена точка назначения для отправки.
rc=128

### 4. sync-gap назван
$ git log --oneline -1
84566fc ишью 13: локальная заводка без origin
коммитов в локальной ветке: 2
sync: origin не настроен, 2 коммита не отправлено
PR-путь и CI: недоступны (origin нет)

### 5. платформа не участвовала
$ grep -c 'gh issue create' skills/ship/SKILL.md
0
gh не вызывался: источник истины — issues/13-no-origin-probe.md
```

## Что доказано

- Ишью заводится локально без remote: файл по контракту трекера плюс
  строка индекса, коммит лёг в локальный `main`.
- Платформа не требуется: `gh` не вызывался, ишью-файл — источник истины;
  проекция осталась `—`.
- Sync-gap назван строкой `sync: origin не настроен, 2 коммита не
  отправлено`; PR/CI — «недоступны (origin нет)», а не «не пройдены».
- Push не выполняется и не может: у репозитория нет точки назначения
  (`fatal`, rc=128); проход от этого не останавливается.

## Названные пробелы пробы

- Идемпотентность шага init в пробе не упражнялась: трекер уже лежал в
  копии, и шаг «файл есть — не трогай» не запускался. Паритет шаблона и
  живого индекса сторожит
  `tests/test_skill_init.py::test_issue_tracker_template_matches_the_live_index`.
- Проба — срез рабочего дерева, а не коммит: точка среза фиксируется
  merge-коммитом тикета. Каталог `/tmp` эфемерный, в репозиторий не
  попадает.
