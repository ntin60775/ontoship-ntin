# archived-preserved — вытесненные спеки не переписаны

Спека: [dry-contract.md](../../../docs/plans/dry-contract.md), Г7;
критерий К6.4. Вытесненные/архивные спеки — `review-slices` и
`entry-and-continuity`: не переписываются, пометка вытеснения
сохраняется, в корпус вычистки и скана не входят (Г7, Ограничения спеки).

## Не переписаны

`git diff 9f85335 -- docs/plans/entry-and-continuity.md
docs/plans/review-slices.md` пуст, `git status --porcelain` по обоим
файлам пуст: ни одна строка не тронута этим проходом. Базис `9f85335` —
вершина `main` до среза; других правок в этих файлах в ветке
`dry-contract-06` нет.

## Пометка на месте

```
docs/plans/entry-and-continuity.md:15:> **Заменено.** Контракт входа исполнен и заменён: скелет
docs/plans/review-slices.md:5:status: archived
docs/plans/review-slices.md:16:> Superseded: [review-output.md](review-output.md) — гипотеза объёма
```

`entry-and-continuity` несёт блок-цитату «Заменено» с указателем на
`continue-removal` и записью «Текст спеки остаётся историей и не
переписывается»; `review-slices` — `status: archived` и «Superseded» с
указателем на `review-output` и причиной вытеснения.

## В корпус не входят

Корпус скана собирается живьём: `unit: done` минус `status: archived`
минус два вытесненных имени — 26 спек (11 партии A + 15 партии B).
Вытесненные не сканируются (иначе их история краснила бы нулевой скан) и
в `batch-b-diff` не входят.

Повтор в наборе:
`tests/test_assertion_diff.py::test_displaced_specs_keep_marks_and_stay_out_of_corpus`
— зелёный: пометка каждого на месте, имя вне корпуса;
`tests/test_assertion_diff.py::test_cleanable_specs_have_no_chronicle`
— корпус ровно `BATCH_A | BATCH_B`, пересечения с вытесненными нет.

Носители исключения из корпуса: `DISPLACED` и проверка `status: archived`
в `tests/test_assertion_diff.py`; тот же список в скрипте скана
([no-chronicle.md](no-chronicle.md)). Сканировать вытесненные спеки
запрещено ещё и потому, что их текст по определению историчен: даты,
«Superseded» и нарратив инцидента там — сама пометка вытеснения.
