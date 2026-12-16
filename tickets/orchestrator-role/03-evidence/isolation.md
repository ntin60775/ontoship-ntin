# 03 — изоляция worktree и мерж

## Вход в worktree

`enter_worktree` вызван с `name: toy-01-greeting` и `from` = tip целевой
ветки `68e5289d5519f09d66125765bf6370699b1a17a0` (seq 86):

```json
{"path":"/tmp/orch03/ready/.agents/worktrees/toy-01-greeting","branch":"toy-01-greeting","baseCommit":"68e5289d5519f09d66125765bf6370699b1a17a0","repositoryRoot":"/tmp/orch03/ready","created":true}
```

После входа оркестратор восстановил `.agents/skills` линками от корня
проекта; воркер коммитил код и тесты в ветку worktree, оркестратор —
evidence и строку `Панель:`.

## `git worktree list`

До сноса (seq 422):

```text
/tmp/orch03/ready                                    6663f24 [main]
/tmp/orch03/ready/.agents/worktrees/toy-01-greeting  c62fe7c [toy-01-greeting]
```

После сноса:

```text
/tmp/orch03/ready  6663f24 [main]
```

`git branch -a` после сноса:

```text
* main
```

## Состояние целевой ветки

До мержа `main` стояла на базовом коммите `68e5289`; первое изменение
`main` — мерж ветки тикета. Reflog:

```text
6663f24 main@{2026-12-16 15:04:18 +0200}: commit: T1: mark ticket merged
d9bfa59 main@{2026-12-16 15:04:09 +0200}: merge toy-01-greeting: Merge made by the 'ort' strategy.
68e5289 main@{2026-12-16 14:56:55 +0200}: commit (initial): base: фикстура ready с ядром
```

Коммиты ветки worktree, вошедшие в мерж:

```text
c62fe7c T1: record review panel run
12dc426 T1: add pytest evidence log
acd5852 T1: add greeting.txt and Greeting test
```

Мерж ветки в `main`:

```text
d9bfa59 Merge ticket T1 (toy): greeting and test

 greeting.txt                     |  1 +
 tests/test_greeting.py           |  8 ++++++++
 tickets/toy/01-evidence/test.log |  7 +++++++
 tickets/toy/01-greeting.md       | 10 ++++++++++
 4 files changed, 26 insertions(+)
```

Строка статуса на целевой ветке:

```text
6663f24 T1: mark ticket merged
 tickets/toy/01-greeting.md | 2 ++
 1 file changed, 2 insertions(+)
```

Строка `sync: origin не настроен, 5 коммитов не отправлено` записана
оркестратором до коммита статуса; после коммита статуса в `main` шесть
коммитов от базы.

`git status --short` после прогона:

```text
(вывода нет)
```

## Финальный тикет и лог доказательства

```markdown
# T1 — приветствие и тест

Блокеры: нет.

Зачем: игрушечный срез для живой пробы оркестратора.
Статус: влит 2026-12-16
sync: origin не настроен, 5 коммитов не отправлено
Панель: reviewer-spec → qmax, medium; reviewer-tests → cash-plan, max; reviewer-code → cash-plan, max; reviewer-kb — пропуск (пустая область, KB-документы не менялись)

## Демо-путь

`python3 -m pytest tests/test_greeting.py -q` зелёный; `greeting.txt` содержит
`hello`.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г1 | `tickets/toy/01-evidence/test.log` | `probe tickets/toy/01-evidence/test.log` | Вывод `python3 -m pytest tests/test_greeting.py -q` зелёный; `greeting.txt` содержит `hello`, тест проверяет содержимое файла |

## Разбор расхождений

не было

## Ревью-панель

Вердикты: reviewer-spec — принять с находками; reviewer-tests — принять; reviewer-code — принять.

Агрегат находок:
- P3 tickets/toy/01-greeting.md:16 — probe недоступен; ожидание проверено прямым прогоном

Триаж: P3 снята — `probe <путь>` в записи критерия означает осмотр артефакта, а не исполняемую команду; лог прочитан, прогон зелёный. Открытых зацепок нет.
```

```text
$ python3 -m pytest tests/test_greeting.py -q
.                                                                        [100%]
1 passed in 0.00s
exit code: 0

$ cat greeting.txt
hello
```

Запись сессии: `transcripts/ready.md`.
