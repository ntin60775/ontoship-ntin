# no-chronicle — общий нулевой скан хроники

Спека: [dry-contract.md](../../../docs/plans/dry-contract.md), Г7;
критерий К6.2. Скан по ВСЕМ вычищаемым спекам: 26 = партия A (11) +
партия B (15). Вытесненные/архивные (`review-slices`,
`entry-and-continuity`) в корпус не входят и не сканируются
([archived-preserved.md](archived-preserved.md)).

Что краснит: ISO-дата в теле документа (frontmatter `updated:` — машинное
поле, не проза); раздел `## Ревизия…`; раздел `## Тикеты`; процессное
состояние в «Готово» (`принят…`, `исполнение впереди`, `включается после`,
`следующий шаг`, `нарезка пройдена/впереди`, `гейт пройден`). Текст в
«ёлочках» — упоминание правила, а не строка доказательства: снимается до
проверки тем же регексом, что у валидатора Г5
(`skills/to-tickets/validate_criteria.py`); корпус собирается живьём по
frontmatter (`unit: done` минус `status: archived` и два вытесненных имени).

Повтор в наборе:
`tests/test_assertion_diff.py::test_batch_b_has_no_chronicle` (К6.2),
`tests/test_assertion_diff.py::test_cleanable_specs_have_no_chronicle`
(общий скан, корпус 26),
`tests/test_assertion_diff.py::test_chronicle_scan_reddens_on_seeded_prose`
(негативная проба).

## Команда

```sh
python3 /tmp/scan_chronicle.py            # корпус: docs/plans, unit: done
python3 /tmp/scan_chronicle.py /tmp/scan-probe   # негативная проба
```

Скрипт — тот же предикат, что в тесте: тело без frontmatter, ISO-даты,
`^## Ревизия`, `^## Тикеты`, процессные состояния в «Готово» без
«ёлочек».

## Прогон

```
bundle-references          чисто
canon-section-in-bundles   чисто
continue-removal           чисто
core-kb                    чисто
core-team-boundaries       чисто
critic-canon               чисто
critic-consilium           чисто
deliver                    чисто
dsh-adaptation             чисто
evidence-verification      чисто
formal-convergence         чисто
harness-agnostic           чисто
install-dry-run            чисто
kb-scope                   чисто
onto-doc                   чисто
plan-gate-ask              чисто
registry-source            чисто
review-config              чисто
review-loose-ends          чисто
review-output              чисто
role-registry              чисто
ship-isolation             чисто
standards-autoship         чисто
to-tickets-agent           чисто
understanding-check        чисто
workflow-skills            чисто

спек в корпусе: 26; нечистых: 0
```

## Негативная проба: посев краснит

Копия `ship-isolation` в `/tmp/scan-probe/docs/plans/` с посевом: дата в
прозе, `## Ревизия 2026-12-01`, `## Тикеты`, «Гейт пройден» в «Готово».

```
ship-isolation             даты=2 ^##Ревизия ^##Тикеты состояния=['Гейт пройден']

спек в корпусе: 1; нечистых: 1
```

Приём тот же, что у партии A: скан не no-op — тот же предикат на посеве
даёт все четыре класса нарушений, на живом корпусе — ноль. Тест
`test_chronicle_scan_reddens_on_seeded_prose` держит это в наборе.

## Исход: ноль

Ноль по всем 26 вычищаемым спекам: дат в прозе, разделов
«Ревизия»/«Тикеты» и процессных состояний в «Готово» нет. Партия B
(15 спек) дала ноль с первого полного прохода; два остатка партии A были
сняты решением оператора в тикете 05 и в этот проход не входят.