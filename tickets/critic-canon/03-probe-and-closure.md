# Тикет 03 — живая проба первого прохода и закрытие

Юнит: critic-canon. Спека: [docs/plans/critic-canon.md](../../docs/plans/critic-canon.md).
Блокеры: 01, 02 (первый проход и проверка вердикта существуют).
Статус: влит 2026-12-01

## Демо-путь

Проба: сеяная спека (повторный ввод обязательного реестра планов) первым
проходом поймана как нарушение инварианта канона, чистая спека проходит
с вердиктом «инварианты сохранены»; отчёт `00-probe-report.md` несёт
матрицу «сеяние × исход». Контур: `pytest`, `lint --strict`, `index`,
гейты пака зелёные. Закрытие: `unit: done` после финишной приёмки
оператора. Показываю отчёт пробы, сырые отчёты первого прохода, логи
контура и запись закрытия.

## Что делает

- Фикстуры в папке юнита, не в `docs/plans/`:
  `tickets/critic-canon/probe-seed.md` (сеяная спека с повторным вводом
  реестра) и `tickets/critic-canon/probe-clean.md` (чистая спека).
- Живая проба первого прохода отдельным ребёнком `[agents.critic]`,
  консилиум не запускается: сеяная спека поймана, чистая проходит.
- Отчёт `tickets/critic-canon/00-probe-report.md`: матрица
  «сеяние × исход», сырой отчёт первого прохода, вердикты; пробел
  «источники 2–4 пробой не проверяются» назван.
- Контур: `pytest`, `gitmark.py lint --strict`, `gitmark.py index`,
  механические гейты пака (`run_gates.py`, «паков нет: гейтов 0»).
- Закрытие: `tickets/critic-canon/00-closure.md`, `unit: done` в спеке
  после финишной приёмки оператора.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К3.1 | Г4 | `tickets/critic-canon/03-evidence/seed-pass.md` | `probe tickets/critic-canon/03-evidence/seed-pass.md` | сеяная спека поймана первым проходом как нарушение инварианта канона (вердикт «задеты», находка P1); на базе первый проход не ловит |
| К3.2 | Г4 | `tickets/critic-canon/03-evidence/clean-pass.md` | `probe tickets/critic-canon/03-evidence/clean-pass.md` | чистая спека проходит, вердикт «инварианты сохранены» |
| К3.3 | Г4 | `tickets/critic-canon/03-evidence/probe-matrix.txt` | `probe tickets/critic-canon/00-probe-report.md` | отчёт несёт матрицу «сеяние × исход», сырой отчёт первого прохода, вердикты; пробел источников 2–4 назван |
| К3.4 | Г5 | `tickets/critic-canon/03-evidence/contour.log` | `probe tickets/critic-canon/03-evidence/contour.log` | pytest, lint --strict, index, гейты пака («паков нет: гейтов 0») зелёные |
| К3.5 | Г4, Г5 | `tickets/critic-canon/03-evidence/closure.txt` | `probe tickets/critic-canon/00-closure.md` | закрытие: unit: done после финишной приёмки оператора, контур зелёный |