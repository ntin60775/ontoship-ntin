# 00-closure — закрытие юнита (--closure)

## Закрытие пунктов

| пункт | критерий | артефакт |
|---|---|---|
| Г1 | К1.1, К1.3, К1.5 | tickets/critic-canon/01-evidence/pytest-canon.txt, tickets/critic-canon/01-evidence/mutation.log, tickets/critic-canon/01-evidence/red-base.txt |
| Г2 | К1.2, К1.3, К1.4, К1.5 | tickets/critic-canon/01-evidence/pytest-critic.txt, tickets/critic-canon/01-evidence/mutation.log, tickets/critic-canon/01-evidence/pytest-kbflow.txt, tickets/critic-canon/01-evidence/red-base.txt |
| Г3 | К2.1, К2.2, К2.3, К2.4, К2.5, К2.6, К2.7 | tickets/critic-canon/02-evidence/pytest-tt.txt, tickets/critic-canon/02-evidence/mutation-resolution.log, tickets/critic-canon/02-evidence/mutation-absent.log, tickets/critic-canon/02-evidence/parity.txt, tickets/critic-canon/02-evidence/red-base.txt, tickets/critic-canon/02-evidence/mutation-no-resolution.log, tickets/critic-canon/02-evidence/mutation-saved.log |
| Г4 | К3.1, К3.2, К3.3, К3.5 | tickets/critic-canon/03-evidence/seed-pass.md, tickets/critic-canon/03-evidence/clean-pass.md, tickets/critic-canon/03-evidence/probe-matrix.txt, tickets/critic-canon/03-evidence/closure.txt |
| Г5 | К3.4, К3.5 | tickets/critic-canon/03-evidence/contour.log, tickets/critic-canon/03-evidence/closure.txt |

## Нарушения

нарушений нет

## Финишная приёмка

- Оператор, ask 2026-12-01: «принять юнит». `unit: done` в спеке.
- Тикеты 01–03 влиты (merge ff `ad506f2`, статусы `a31be19`), автоприёмка
  на полном зелёном контуре; worktree снесён, ветка удалена.
- Контур: 1007 passed, `lint --strict` чисто (65 файлов), index,
  гейты пака «паков нет: гейтов 0».
- Ревью-панель: 0 P1, 4 группы P2 + 12 P3 закрыты в проходе (`a57b0df`);
  агрегат — `03-evidence/review-panel.md`.
- Проба: сеяная спека поймана (P1, «инварианты задеты»), чистая прошла
  («инварианты сохранены», 25 действующих спек).
- Открытая зацепка: расхождение корпуса `dsh-adaptation` ↔ `review-output`
  (вне рамок юнита, решается оператором отдельно) — `leads.md`.
- Пробелы: проба проверяет источник 1 (источники 2–4 не сеются); ветки
  блокировки Г3 крыты контрактными тестами.
- Sync: main запушен в origin.
