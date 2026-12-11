---
node_type: plan
title: pytest-corpus — корневой прогон собирает только проектный набор
service: _platform
status: active
unit: open
updated: 2026-12-11
tags: [plan, tests, pytest, worktree, build-invariant]
links:
  part_of: [README.md]
  relates_to:
    - ship-isolation.md
    - ../reference/testing.md
    - ../reference/harnesses.md
---

# pytest-corpus — корневой прогон собирает только проектный набор

## Цель

Корневой `python3 -m pytest` собирает только `tests/` и остаётся зелёным,
пока в `.agents/worktrees/` живёт worktree прохода: дубли модулей из чужого
worktree больше не краснят контур. `norecursedirs` перестаёт отменять
умолчания pytest — для прогонов с явным путём скрытые каталоги,
`node_modules`, `build`, `dist` снова вне обхода, — а вендорные базовые тесты
остаются вне корпуса. Конфиг, который снова собирает worktree, `node_modules`
или вендорные тесты, краснит целевой тест: тот гоняет обе формы прогона — без
аргументов и с явным `.` — и сверяет точный состав собранных тестов.

## Решения

| # | решение | кто | альтернатива |
|---|---|---|---|
| 1 | Корпус корневого прогона ограничен `testpaths = tests`; `norecursedirs` держит умолчания pytest (`*.egg .* _darcs {arch} CVS node_modules venv build dist`) плюс `vendor`. Роли разные: `testpaths` задаёт корпус прогона без аргументов, восстановленные умолчания — обход для прогонов с явным путём, `vendor` нужен обоим | оператор, ask | только восстановленные умолчания — корпус остаётся сканом репозитория |
| 2 | Доказательство: целевой тест в `tests/` — две пробы `--collect-only` (без аргументов и с явным `.`) в дереве с приманками `.agents/worktrees`, `node_modules`, `vendor` и непустым каталогом вне `tests/`; плюс живая проба с настоящим worktree на копии чекаута в `/tmp` — общий чекаут не задет | оператор, ask | проба в живом чекауте; только тест без живой пробы |
| 3 | Имя юнита — `pytest-corpus`; комментарий `pytest.ini` называет правило корпуса и не ссылается на будущую работу | агент | имя по номеру ишью |

## Готово

- **Г1 — Корпус и умолчания.** `pytest.ini`: `testpaths = tests`; в
  `norecursedirs` — умолчания pytest и `vendor`; комментарий называет правило
  корпуса и причину, по которой вендор вне его, без отсылки к будущей работе.
  — Доказательство: `python3 -m pytest -q` из корня → `1085 passed`;
  `python3 -m pytest --collect-only -q | tail -1` → строка содержит
  `1085 tests collected`; `git diff pytest.ini`. Цена — секунды.
- **Г2 — Целевой тест.** `tests/test_pytest_corpus.py` строит временное
  дерево из настоящего `pytest.ini` (копирует файл, а не переписывает конфиг
  инлайном). Файлы дерева: `tests/test_same.py`; приманки —
  `.agents/worktrees/w/tests/test_same.py` (дубль имени, дефект ишью 15),
  `node_modules/test_nm.py`, `vendor/test_vendor.py` и непустой каталог
  `decoy/test_decoy.py` вне `tests/`. Две пробы `sys.executable -m pytest
  --collect-only -q` в корне дерева: без аргументов — код 0 и ровно
  `tests/test_same.py::test_same`; с аргументом `.` — код 0 и ровно
  `tests/test_same.py::test_same` плюс `decoy/test_decoy.py::test_decoy`. На
  базовом коммите обе пробы красные: без аргументов — `import file mismatch`,
  с явным `.` — собираются `.agents` и `node_modules`. Маркер трассировки в
  модуле — `spec: docs/plans/pytest-corpus.md#Г2`. — Доказательство: прогон
  теста на базовом коммите и после правки, оба лога в evidence тикета.
  Цена — секунда на прогон.
- **Г3 — Живая проба.** Копия чекаута с изменением в `/tmp`; внутри копии
  `git worktree add --detach .agents/worktrees/repro-pytest <база>`; корневой
  `python3 -m pytest -q` в копии при живом worktree → `1085 passed`, после
  `git worktree remove` — тот же результат; копия снесена после снятия логов.
  — Доказательство: логи обоих прогонов в `tickets/pytest-corpus/01-evidence/`
  и путь копии в записи тикета. Цена — минуты.
- **Г4 — Контур и индекс.** `docs/plans/README.md` знает юнит строкой
  индекса; `python3 skills/kb-search/gitmark.py lint --strict` зелёный; при
  закрытии спека получает `unit: done` и входит в корпус нулевого скана
  хроники — `LATER_CLOSED` в `tests/test_assertion_diff.py`; полный прогон,
  lint и смена метки — один коммит закрытия. — Доказательство: `git diff`
  индекса и корпуса плюс логи прогонов. Цена — секунды.
- **Г5 — Ишью 15 закрыт.** `issues/15-pytest-worktree-collection.md` несёт
  `Статус: closed`, строка индекса `issues/README.md` — `closed`; тело ишью
  не переписывается. — Доказательство: `git diff issues/` и
  `grep -n "15 —" issues/README.md`. Цена — секунды.

## Рамки

Входит: `pytest.ini`, `tests/test_pytest_corpus.py`, спека юнита и её строка
в `docs/plans/README.md`, `LATER_CLOSED` при закрытии, закрытие ишью 15.

Не входит: адаптация вендорных базовых тестов
(`vendor/ontoship-zcode/tests/`); npm-набор плагина
(`npm --prefix plugins/dsh-ontoship test`); CI — его в репозитории нет; текст
скилла `ship` — обхода «гонять набор после сноса worktree» в нём нет;
уборка `.pytest_cache` и `.scratch`; тестовые счётчики в закрытых тикетах и
документах.

## Ограничения

- `norecursedirs` в `pytest.ini` заменяет умолчания целиком, а не дополняет:
  список держится полным. Сокращение списка снова откроет обход скрытых
  каталогов — это и есть дефект ишью 15.
- `testpaths` действует на прогон без аргументов; явные пути
  (`python3 -m pytest tests/...`) работают как раньше и остаются каналом
  точечных прогонов.
- Вендорные тесты не запускаются на месте: юнит их не адаптирует и не
  гоняет — вне корпуса они и по `testpaths`, и по `norecursedirs`.
- Живая проба идёт на копии в `/tmp`: общий чекаут — не место одноразовых
  worktree, пока на нём работают другие сессии; строка индекса планов
  правится точечно, а не перезаписью файла.
- Ожидаемый счёт после юнита — 1085: 1084 базовых плюс один целевой тест.
  Другое число — сигнал потерянных тестов или лишнего сбора; красный прогон
  из-за счёта — точка остановки, а не повод править ожидание.
- Тест запускает pytest из `sys.executable`: окружение, где pytest стоит на
  другом интерпретаторе, получает названный пробел, а не подделку
  результата.

## Контекст

- Ишью — `../../issues/15-pytest-worktree-collection.md`; наблюдения
  исполнителей — `tickets/delegation-roles/06-live-proof.md` и
  `07-carriers.md`; ранняя зацепка и слово «инвариант сборки, отдельным
  решением» — `tickets/core-team-boundaries/leads.md` (тикет 06) и
  `06-evidence/03-checks.md`.
- Факты среды: pytest 9.1.1; умолчания `norecursedirs` по исходнику
  `_pytest/main.py` — `*.egg .* _darcs build CVS dist node_modules venv
  {arch}` (в `pytest.ini` тот же набор); база на базовом коммите — 1084
  passed за 18 с и 1084 собранных; 33 тест-модуля, все в `tests/`; вне
  `tests/` тестов нет (вендор — исключение, а не корпус); CI нет; ни один
  тест не пинит содержимое `pytest.ini`.
- Воспроизведение: временное дерево с дублем `test_a.py` в
  `.agents/worktrees/w/tests/` на текущем конфиге даёт `ERROR
  tests/test_a.py`, `import file mismatch`; с правкой — `1 passed`; приманка
  вне `tests/` собирается в прогоне без аргументов только без `testpaths`; `pytest .` обходит
  `.agents` только с восстановленным `.*`.
- Снятые варианты: `addopts = --import-mode=importlib` — дубли остаются в
  наборе и гоняются дважды, счёт растёт, падения worktree-копий остаются;
  исключение только `.agents` в `norecursedirs` — корпус остаётся сканом
  всего репозитория, и `node_modules`, `build`, `dist` снова не исключены.
