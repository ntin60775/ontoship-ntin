# 02: Go-валидатор формата и миграция корпуса

**Спека:** [docs/plans/plan-format.md](../../docs/plans/plan-format.md)

Блокеры: 01.
Статус: влит 2026-12-16.

Причина ребра: парсеры должны узнавать оба имени до того, как мигратор
перепишет заголовки спек, — иначе валидатор критериев, трассировка и скан
ролей теряют раздел на мигрированном корпусе.

**Что построить.** Один срез на два пункта спеки: тест валидатора
красный до миграции, поэтому Г2 и Г3 не разделяются — иначе на основной
ветке остаётся красное окно.

1. Новый Go-модуль `tools/planformat/` (Go 1.27.1, только stdlib) даёт
   бинарь `planformat` с двумя подкомандами. `planformat check <project>`:
   обход `docs/plans/*.md` кроме `README.md`; исключение — явный список
   `entry-and-continuity`, `core-team-boundaries`, `review-slices` плюс
   `status: archived|deprecated`; обязательные разделы `##` «Цель»,
   «Критерии готовности», «Рамки», «Ограничения», «Контекст», «Решения»
   в этом порядке; запрет ISO-дат в теле (frontmatter не считается телом);
   печать `путь:строка: нарушение` и итог «проверено N, исключено M»;
   коды 0 — чисто, 1 — нарушения, 2 — отказ входа/чтения или нулевая
   выборка проверяемых спек. Частичные «Заменено» проверяются наравне со
   всеми.
2. `planformat migrate <project>`: детерминированно переименовывает
   `## Готово` в `## Критерии готовности`, переносит `## Решения` в конец,
   добавляет пустой `## Решения` там, где его нет; повторный запуск —
   no-op; исключённые спеки и фикстуры не трогает; печатает число
   изменённых и оставленных ручных. Механике не подлежит только спорное
   содержание: его называет мигратор, правит агент.
3. `tests/test_plan_format.py` собирает бинарь (`go build`), исполняет его
   как бинарь (не `go run` и не текст-скрипт); отсутствие Go в `PATH` —
   громкий отказ, не skip; прогон по репозиторию, мутации разделов,
   порядка, имени, ISO-даты и исключения, нулевая выборка, идемпотентность
   `migrate` на фикстуре.
4. `.github/workflows/go.yml` расширяется путями `tools/planformat/**`,
   чтобы Go-тесты нового модуля шли в CI, как тесты движка.
5. Прогнать `planformat migrate .` по репозиторию и привести 35
   проверяемых спек к жанру: механика мигратора плюс агентская правка
   только спорного содержания — «Цель» у `continue-removal` из
   существующих утверждений, живые упоминания имени раздела в теле.
   Три исключённые спеки и фикстуры старого жанра не меняются.

**Демо-путь.** В worktree среза: собрать бинарь, снять `check-before.log`
— на немигрированном корпусе нарушения по 35 спекам, итог «проверено 35,
исключено 3», код 1. Затем `migrate` и агентская правка спорного; повторный
`check` — ноль нарушений, код 0; повторный `migrate` — ни одного
изменения. Показывается: `git diff --stat` только по проверяемым спекам,
три исключённые не в diff, полный `pytest` зелёный, мутационные пробы
краснят по одной на раздел, порядок, имя, дату и исключение.

## Демо-путь

До миграции бинарь краснит корпус списком `путь:строка: нарушение` и
кодом 1; после механики и агентской правки спорного — код 0 и «проверено
35, исключено 3»; третье — повторный `migrate` не меняет ни одного файла.

Красная база до миграции — `tickets/plan-format/02-evidence/red-base.log`:
на дереве с текущими кодом и тестами и корпусом `docs/plans` базового
коммита `7cfe7f5615ec4e512c8d92c21a000dd4abe3b535` проба
`pytest tests/test_plan_format.py::test_current_corpus_is_clean` падает.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К2.1 | Г2 | `tickets/plan-format/02-evidence/build.log` | `probe tickets/plan-format/02-evidence/build.log` | `go build ./tools/planformat` даёт бинарь `planformat` с подкомандами `check` и `migrate`; `go.yml` несёт путь `tools/planformat/**`; тест запускает бинарь, а не `go run` |
| К2.2 | Г2 | `tickets/plan-format/02-evidence/check-before.log` | `probe tickets/plan-format/02-evidence/check-before.log` | на дереве до механики `planformat check .` печатает нарушения вида `путь:строка: нарушение` и итог «проверено 35, исключено 3», код 1 |
| К2.3 | Г2 | `tickets/plan-format/02-evidence/corpus.log` | `pytest tests/test_plan_format.py::test_current_corpus_is_clean` | после механики прогон по репозиторию — «проверено 35, исключено 3», код 0; каждая проверяемая спека несёт шесть разделов в канонном порядке и не несёт ISO-дат в теле |
| К2.4 | Г2 | `tickets/plan-format/02-evidence/mutations.log` | `pytest tests/test_plan_format.py::test_mutations_redden` | краснят по одной: удалённый обязательный раздел, переставленный порядок, чужое имя заголовка, ISO-дата в теле; исключённая спека не краснеет |
| К2.5 | Г2 | `tickets/plan-format/02-evidence/no-go.log` | `pytest tests/test_plan_format.py::test_missing_go_fails_loudly` | без Go в `PATH` проба падает с названной причиной, а не пропускается |
| К2.6 | Г2 | `tickets/plan-format/02-evidence/zero-corpus.log` | `pytest tests/test_plan_format.py::test_zero_corpus_refuses` | нулевая выборка проверяемых спек — код 2 и названный отказ, а не «чисто» |
| К2.7 | Г3 | `tickets/plan-format/02-evidence/migrate.log` | `pytest tests/test_plan_format.py::test_migrate_renames_and_is_idempotent` | `migrate` переименовывает раздел, переносит «Решения» в конец, добавляет пустой отсутствующий, повторный запуск — no-op, печатает изменённые и оставленные ручные, исключённые не трогает |
| К2.8 | Г3 | `tickets/plan-format/02-evidence/migration.log` | `probe tickets/plan-format/02-evidence/migration.log` | 35 проверяемых спек в жанре, `continue-removal` несёт «Цель», `critic-consilium` — «Решения» в конце; три исключённые не изменены; живые локаторы `#готово` в телах проверяемых спек (ссылка в `kb-scope.md` на пункт Г4 `core-kb.md`) переведены; diff только по проверяемым спекам |
| К2.9 | Г3 | `tickets/plan-format/02-evidence/full-pytest.log` | `probe tickets/plan-format/02-evidence/full-pytest.log` | полный `pytest` зелёный после миграции, включая якорные наборы канона и трассировку |

## Разбор расхождений

По правилу `docs/reference/testing.md`, «Артефакт доказательства»:

не было

## Панель

Панель: reviewer-spec → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-tests → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-code → cash-plan-high (qwen-token-plan-deepseek/deepseek-v4.1-flash-1214), high; reviewer-kb → q38 (qwen-token-plan/qwen3.8-flash), xhigh.
