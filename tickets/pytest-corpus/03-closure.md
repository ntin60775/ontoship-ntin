# Т03 — закрытие юнита и ишью

Блокеры: 01, 02.
Статус: влит 14.12.2026.

Зачем: юнит закрывается механически и проверяемо: спека входит в корпус
нулевого скана хроники, ишью 15 получает статус `closed`, контур зелёный.
Один коммит — иначе сторож корпуса красный между коммитами.

## Демо-путь

После коммита закрытия `test_cleanable_specs_have_no_chronicle` зелёный и
видит `pytest-corpus` в корпусе, `lint --strict` чистый, а diff коммита
меняет только статусы: `unit: open` → `unit: done`, строка `LATER_CLOSED`,
`Статус: open` → `Статус: closed` в ишью и его строка в индексе.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К3.1 | Г4 | `tickets/pytest-corpus/03-evidence/closure-run.log` | `pytest tests/test_assertion_diff.py::test_cleanable_specs_have_no_chronicle` | тест зелёный; `pytest-corpus` входит в корпус нулевого скана через `LATER_CLOSED`, дат и процессных состояний в прозе спеки нет; коммит закрытия один и меняет ровно три вещи — `unit: done`, слаг в `LATER_CLOSED`, статус ишью с его строкой индекса (`git show --stat`) |
| К3.2 | Г4 | `tickets/pytest-corpus/03-evidence/contour.log` | `probe tickets/pytest-corpus/03-evidence/contour.log` | `gitmark.py lint --strict` чистый; `grep -n "pytest-corpus.md" docs/plans/README.md` находит строку индекса; полный прогон `1085 passed` |
| К3.3 | Г5 | `tickets/pytest-corpus/03-evidence/issue.log` | `probe tickets/pytest-corpus/03-evidence/issue.log` | `issues/15-pytest-worktree-collection.md` несёт `Статус: closed`, строка индекса `issues/README.md` — `closed`; `git show` коммита закрытия меняет в `issues/` только эти две строки, тело ишью не переписано |

## Разбор расхождений

- Строка `LATER_CLOSED` общая с соседним юнитом: слаг дописывается к
  состоянию целевой ветки на момент закрытия, юниты закрываются
  последовательно.
- Ишью закрывается здесь, а не в Т02: тело ишью требовало проверки с живым
  worktree, она снята в Т02.
