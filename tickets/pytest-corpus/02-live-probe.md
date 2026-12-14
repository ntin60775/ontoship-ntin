# Т02 — живая проба настоящим worktree

Блокеры: 01.
Статус: влит 14.12.2026.

Зачем: target-тест доказывает поведение на синтетическом дереве; ишью 15
наблюдался на настоящем `git worktree` внутри чекаута. Тикет снимает
артефакт исходного сбоя и его исчезновение после правки — на копии
основного чекаута, чтобы общий не трогать.

## Демо-путь

Копия основного чекаута в `/tmp`, внутри неё `git worktree add --detach
.agents/worktrees/repro-pytest HEAD`: на базовом `pytest.ini` корневой
прогон падает сбором, после наложения правки — `1085 passed`, после сноса
worktree — тот же результат. Копия сносится после снятия логов.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К2.1 | Г3 | `tickets/pytest-corpus/02-evidence/live-probe-red.log` | `probe tickets/pytest-corpus/02-evidence/live-probe-red.log` | в копии с базовым `pytest.ini` и живым worktree корневой прогон даёт `Interrupted:` и ошибку сбора `import file mismatch` на каждом модуле `tests/*.py` (33 на базовом срезе); `git rev-parse HEAD` копии записан в шапке лога |
| К2.2 | Г3 | `tickets/pytest-corpus/02-evidence/live-probe-green.log` | `probe tickets/pytest-corpus/02-evidence/live-probe-green.log` | после наложения правки при живом worktree `1085 passed`; после `git worktree remove` тот же результат; в шапке лога — `git rev-parse HEAD` копии и путь копии |
| К2.3 | Г3 | `tickets/pytest-corpus/02-evidence/copy-isolation.log` | `probe tickets/pytest-corpus/02-evidence/copy-isolation.log` | копия сделана `git clone` с основного чекаута (`test -d .git` в копии — истина); `git worktree list` основного чекаута не знает `repro-pytest`; общего чекаута проба не касается |

## Разбор расхождений

- Копия linked worktree прохода запрещена: его `.git` — файл-указатель в
  общий репозиторий, и `git worktree add` из копии зарегистрировал бы
  worktree в оригинале.
- Прогон идёт только из корня копии, внутрь worktree ничего не пишется —
  `git worktree remove` без `--force` проходит.
- Число ошибок сбора в копии — 34, а не 33 из ишью: тикет 01 добавил
  `tests/test_pytest_corpus.py`, и он падает тем же `import file mismatch`.
  Ожидание критерия — «ошибка на каждом модуле `tests/*.py`», а не число;
  на срезе до тикета 01 модулей было 33. Спека (Г3) поправлена тем же
  проходом: пинила число, теперь называет правило.
- Копия снимается с текущего HEAD основного чекаута и не пинит коммит:
  тикет 01 уже влит, main движется соседними юнитами, а probe фиксирует
  `HEAD копии` в шапке каждого лога (здесь — `5f7fb90`, все три лога сняты
  одним прогоном на одном коммите).
