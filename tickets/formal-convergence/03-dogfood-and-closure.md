# Тикет 03 — догфуд юнита и закрытие

Юнит: formal-convergence. Спека: [docs/plans/formal-convergence.md](../../docs/plans/formal-convergence.md).
Блокеры: 02, 01.

## Демо-путь

Логический гейт по тикетам юнита пишет `00-logic-report.md` с триажем;
`validate_criteria.py --check` по спеке и тикетам юнита печатает
«нарушений нет» и пишет `00-obligations.md`; `--closure` пишет
`00-closure.md` с таблицей «пункт → критерий → артефакт» и exit 0;
полный `pytest`, `lint --strict`, `run_gates.py` (строка «паков нет»),
пересобранные индекс и карта. Показываю: три отчёта в корне юнита и их
копии в `03-evidence/`, вывод suite и закрытие.

## Что делает

- Логический гейт (точка «спека и тикеты», решение 3) по трём тикетам
  юнита: отчёт `tickets/formal-convergence/00-logic-report.md`, триаж,
  вердикт; находки чинятся в этом проходе или уходят оператору.
- Прогон валидатора по своим тикетам: `--check` пишет
  `00-obligations.md`; `--closure` — `00-closure.md`; копии трёх
  записей кладутся в `tickets/formal-convergence/03-evidence/` (корень
  остаётся для сверки ship); доказательства критериев — в
  `tickets/formal-convergence/<NN>-evidence/`.
- Полный контур: `pytest tests/ -q`, `gitmark.py lint --strict`,
  `gitmark.py index`, `gitmark.py map`, `run_gates.py` (паков нет);
  `docs/ops/continue.md` получает состояние юнита.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К3.1 | Г7 | `tickets/formal-convergence/03-evidence/logic-report.md` | `probe tickets/formal-convergence/03-evidence/logic-report.md` | копия отчёта несёт прогон, маршрут, находки, триаж каждой, принятые риски и вердикт |
| К3.2 | Г7 | `tickets/formal-convergence/03-evidence/obligations.md` | `probe tickets/formal-convergence/03-evidence/obligations.md` | копия записи валидатора: «нарушений нет», покрытие всех `Г1–Г9` |
| К3.3 | Г9 | `tickets/formal-convergence/03-evidence/closure.md` | `probe tickets/formal-convergence/03-evidence/closure.md` | копия таблицы «пункт → критерий → артефакт» полная, `--closure` exit 0 |
| К3.4 | Г8 | `tickets/formal-convergence/03-evidence/suite.txt` | `probe tickets/formal-convergence/03-evidence/suite.txt` | полный pytest зелёный, `lint --strict` чист, `run_gates.py` печатает «паков нет», индекс и карта пересобраны |
| К3.5 | Г8 | `tickets/formal-convergence/03-evidence/continue.txt` | `probe tickets/formal-convergence/03-evidence/continue.txt` | `docs/ops/continue.md` несёт состояние юнита: гейт, тикеты, артефакты |

## Проверки dev и prod

- dev: полный `pytest tests/ -q`, набор зелёный.
- prod: `lint --strict` чист, `run_gates.py` без красных.

## Что не входит

Правки правил и валидатора — тикеты 01 и 02; финишная приёмка —
оператор после отчёта.