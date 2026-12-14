# Ишью 15 — pytest в корне собирает `tests/` из `.agents/worktrees`

Статус: closed
Метки: bug, tests
Источник: tickets/delegation-roles/06-live-proof.md, 07-carriers.md (наблюдения исполнителей)
Проекция: —

## Проблема

Пока в `.agents/worktrees/` живёт worktree прохода (`enter_worktree`), корневой
`python3 -m pytest` из основного чекаута собирает и `tests/` этого worktree.
Модули с теми же именами импортируются дважды, прогон падает на
`import file mismatch` и не доходит до тестов:

```
$ git worktree add --detach .agents/worktrees/repro-pytest HEAD
$ python3 -m pytest -q
import file mismatch:
import file mismatch:
...
!!!!!!!!!!!!!!!!!!! Interrupted: 33 errors during collection !!!!!!!!!!!!!!!!!!!!
```

Рабочее дерево основного чекаута при этом чистое, а после
`git worktree remove` прогон снова зелёный (1084 passed). Значит, во время
ship-прохода корневой контур красный по причине, не связанной с изменением.

## Причина

`pytest.ini` задаёт `norecursedirs = vendor .scratch`. Явный `norecursedirs`
**перекрывает** умолчания pytest, в том числе исключение каталогов `.*`,
поэтому `.agents` попадает в обход. Заодно потеряны умолчания `node_modules`,
`build`, `dist`, `*.egg` и т. д.

Worktree под `.agents/worktrees` скрыт от git (`*` в
`.agents/worktrees/.gitignore`), так что источник шума — только сборка pytest.

## Что сделать

- сузить корпус pytest до проектного тест-каталога: `testpaths = tests`
  (все тесты репозитория лежат там) и вернуть умолчания `norecursedirs`
  либо
- явно исключить `.agents` и восстановить потерянные умолчания:
  `norecursedirs = .* *.egg _darcs build CVS dist node_modules venv {arch} vendor .scratch`;
- проверить: worktree жив → корневой `python3 -m pytest` собирает только
  `tests/` и зелёный; после сноса — тоже; число тестов не изменилось.

## Доказательство

Воспроизведение: detached-worktree под `.agents/worktrees/repro-pytest`,
корневой `python3 -m pytest` → 33 ошибки сбора `import file mismatch`;
`git worktree remove` → 1084 passed. Следов в дереве не осталось.
