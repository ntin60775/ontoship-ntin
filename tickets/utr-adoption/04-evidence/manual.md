# К4.5 — ручной перевод `docs/reference/model-comparison.md`

## Автоматический якорь
Содержательного якоря у страницы нет. Новый `tests/test_utr_carriers.py` включает её в список живых носителей и проверяет общим поиском, формами УТР и линтером. Содержательную сверку это не заменяет.
$ grep -rn "model-comparison" tests/*.py
tests/test_utr_carriers.py:36:    REPO / "docs" / "reference" / "model-comparison.md",

## Ручная проверка перевода
$ git diff --stat -- docs/reference/model-comparison.md
 docs/reference/model-comparison.md | 133 +++++++++++++++++++------------------
 1 file changed, 69 insertions(+), 64 deletions(-)

Проверено чтением всего diff:
- Frontmatter, таблицы, команды, пути, имена моделей и чисел не изменены; изменения только в прозе.
- Абзацы разбиты на предложения без потери условий, чисел и оговорок.
- Утверждения о замерах, цене, времени и recall сверены с таблицами рядом.
- Ссылки на `tests/model-bench/**` и названия фикстур сохранены.
- Замороженные фикстуры `tests/model-bench/**` не правились.

## Поиск старых формулировок
$ grep -n -E "императив единственного числа|без «вы»-форм|«вы»-формы не используются|всего до 30 слов|1–2 предложения|1-2 предложения|императив или инфинитив, без" docs/reference/model-comparison.md
вывод пуст

## Упоминания «вы»-форм как описания замороженного замера
$ grep -n "«вы»" docs/reference/model-comparison.md
180:канцелярит, «вы»-форма, английская проза. Дальше идут битая ссылка в
307:`links` существуют, README, русская проза, отсутствие «вы»-форм,
Это не норма проекта: строки описывают критерий и нарушение фикстуры замороженного `tests/model-bench/**`; носитель нормы — `docs/reference/text-style.md` и управляемый блок.

## utr_lint.py по странице
$ python3 skills/simplified-technical-russian/scripts/utr_lint.py --fail-on error docs/reference/model-comparison.md

Итого: ошибок 0, предупреждений 40, подсказок 27.
Правила: python3 utr_lint.py --list-rules

## Остальные носители Г5
Остальные 27 носителей проверены поиском и линтером: см. `carriers.log` и `lint.log`.
