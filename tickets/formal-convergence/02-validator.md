# Тикет 02 — валидатор критериев

Юнит: formal-convergence. Спека: [docs/plans/formal-convergence.md](../../docs/plans/formal-convergence.md).
Блокеры: 01.

## Демо-путь

`python3 skills/to-tickets/validate_criteria.py --check --spec
<tmp>/spec.md --tickets <tmp>/tickets` на чистой фикстуре — exit 0,
таблица «нарушений нет»; на каждой фикстуре-нарушении — exit 1 и строка
своей категории. `--closure` на закрытой фикстуре — exit 0 и
`00-closure.md`; на незакрытой — exit 1. `pytest
tests/test_ticket_criteria.py -q` зелёный; четыре мутационные пробы
краснят свои тесты. Показываю: прогоны на фикстурах, файлы отчётов,
красные мутации.

## Что делает

- `skills/to-tickets/validate_criteria.py`, стандартная библиотека:
  - `--check`: таблица «Критерии приёмки» в каждом тикете; поля непусты;
    `проверяет` ссылается на существующий `Г<n>` спеки; покрытие — каждый
    `Г` покрыт; рёбра `Блокеры:` ссылаются на существующие тикеты и
    ацикличны; демо-путь непуст; форма `проверка` — `pytest <путь>::<тест>`
    или `probe <путь>`; отсутствующий тест-узел называется отложенным до
    `--closure`; пишет `00-obligations.md`.
  - `--closure`: статическая разрешимость тест-идов (файл содержит
    `def <тест>(`), наличие непустого артефакта в
    `tickets/<slug>/<NN>-evidence/`, покрытие сохранено; пишет
    `00-closure.md`.
  - нарушения — таблицей, код выхода 1; чисто — 0.
- `tests/test_ticket_criteria.py`: фикстуры десяти категорий — дыра
  покрытия, критерий-сирота, неразрешимая проверка, цикл рёбер,
  несуществующий блокер, пустое ожидание, пустой артефакт,
  ненаблюдаемый артефакт (путь вне `evidence/`), тикет без демо-пути,
  незакрытый пункт — плюс чистый кейс; четыре мутационные пробы по
  механизмам (покрытие, разрешимость, рёбра, закрытие), вывод —
  `tickets/formal-convergence/02-evidence/mutation.txt`.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К2.1 | Г4 | `tickets/formal-convergence/02-evidence/check-clean.txt` | `probe tickets/formal-convergence/02-evidence/check-clean.txt` | `--check` на чистой фикстуре печатает «нарушений нет», exit 0, пишет `00-obligations.md` |
| К2.2 | Г4 | `tickets/formal-convergence/02-evidence/check-broken.txt` | `probe tickets/formal-convergence/02-evidence/check-broken.txt` | на фикстуре с дырой покрытия таблица называет категорию и пункт спеки, exit 1 |
| К2.3 | Г4 | `tickets/formal-convergence/02-evidence/closure.txt` | `probe tickets/formal-convergence/02-evidence/closure.txt` | `--closure` пишет `00-closure.md` с таблицей «пункт → критерий → артефакт»; незакрытый пункт даёт exit 1 |
| К2.4 | Г5 | `tickets/formal-convergence/02-evidence/pytest-criteria.txt` | `pytest tests/test_ticket_criteria.py::test_violation_categories` | десять категорий ловятся, чистый кейс зелёный, отложенный тест-узел не краснит `--check` |
| К2.5 | Г5 | `tickets/formal-convergence/02-evidence/mutation.txt` | `probe tickets/formal-convergence/02-evidence/mutation.txt` | каждая из четырёх мутаций отключает свой механизм и краснит его тесты; вывод записан |

## Проверки dev и prod

- dev: полный `pytest tests/ -q`.
- prod: `python3 skills/kb-search/gitmark.py lint --strict` чист.

## Что не входит

Правки скиллов — тикет 01; догфуд на своих тикетах и закрытие юнита —
тикет 03.