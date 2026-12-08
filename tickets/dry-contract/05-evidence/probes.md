# probes — сеяные пробы assertion-diff

Спека: [dry-contract.md](../../../docs/plans/dry-contract.md), Г7;
критерий К5.2. Инструмент:
[assertion_diff.py](../../../skills/to-tickets/assertion_diff.py).

Проба гоняется на `/tmp`-копии спеки-фикстуры: базис — коммит с
`before.md`, «после» — `loss.md` (потеря утверждения), `reformulated.md`
(переформулировка и слияние без потери) или `subtracted.md` (та же
переформулировка без уникальной клаузы — контроль выведения). Фикстуры
трекуются рядом: [`probes/before.md`](probes/before.md),
[`probes/loss.md`](probes/loss.md),
[`probes/reformulated.md`](probes/reformulated.md),
[`probes/subtracted.md`](probes/subtracted.md).

## Команды

```sh
rm -rf /tmp/ad-probe && mkdir -p /tmp/ad-probe/docs/plans && cd /tmp/ad-probe
git init -q && git config user.email t@e && git config user.name t
cp <evidence>/probes/before.md docs/plans/probe.md
git add -A && git commit -qm "базис"

# 1. база без изменений — ожидание exit 0
python3 <repo>/skills/to-tickets/assertion_diff.py --before HEAD docs/plans/probe.md

# 2. потеря утверждения: пункт Г2 удалён — ожидание exit 1
cp <evidence>/probes/loss.md docs/plans/probe.md
python3 <repo>/skills/to-tickets/assertion_diff.py --before HEAD docs/plans/probe.md

# 3. переформулировка без потери — ожидание exit 0
cp <evidence>/probes/reformulated.md docs/plans/probe.md
python3 <repo>/skills/to-tickets/assertion_diff.py --before HEAD docs/plans/probe.md

# 4. контроль выведения: та же спека без уникальной клаузы — ожидание exit 1
cp <evidence>/probes/subtracted.md docs/plans/probe.md
python3 <repo>/skills/to-tickets/assertion_diff.py --before HEAD docs/plans/probe.md

# 5. строка выведения снимает клаузу из базиса — ожидание exit 0
printf 'docs/plans/probe.md :: text :: меткой «красный-стоп»\n' > rules.txt
python3 <repo>/skills/to-tickets/assertion_diff.py --before HEAD \
    --subtract rules.txt docs/plans/probe.md

# 6. неприменимая строка выведения — ожидание exit 2
printf 'docs/plans/probe.md :: text :: такой клаузы нет\n' > rules.txt
python3 <repo>/skills/to-tickets/assertion_diff.py --before HEAD \
    --subtract rules.txt docs/plans/probe.md

# 7. порог вне (0, 1] — ожидание exit 2
python3 <repo>/skills/to-tickets/assertion_diff.py --before HEAD \
    --threshold 0 docs/plans/probe.md
```

## Прогон

```
=== 1. база: before.md без изменений (ожидание: exit 0)
потери утверждений: нет
exit=0

=== 2. негативная проба: loss.md, пункт Г2 удалён (ожидание: exit 1)
✗ docs/plans/probe.md :: 0.30 :: Г2 — потеря краснит. Потеря утверждения краснит прогон: инструмент выходит с кодом 1 и называет утв…
потери утверждений: есть
exit=1

=== 3. позитивная проба: reformulated.md, переформулировка без потери (ожидание: exit 0)
потери утверждений: нет
exit=0

=== 4. контроль выведения: subtracted.md без строки выведения (ожидание: exit 1)
✗ docs/plans/probe.md :: 0.00 :: Конвейер слияния блокируется меткой «красный-стоп», обхода нет.
потери утверждений: есть
exit=1

=== 5. выведение клаузы: та же спека со строкой выведения (ожидание: exit 0)
потери утверждений: нет
exit=0

=== 6. неприменимая строка выведения (ожидание: exit 2, отказ контракта)
assertion_diff: docs/plans/probe.md: правило выведения не совпало ни с одной единицей: text: такой клаузы нет
exit=2

=== 7. порог вне (0, 1] (ожидание: exit 2)
assertion_diff: порог покрытия вне (0, 1]: 0.0
exit=2
```

## Исход

- Потеря утверждения краснеет: удалённый пункт Г2 даёт покрытие 0.30
  (порог 0.7), exit 1, утверждение названо.
- Переформулировка без потери проходит: Г1 разбит на два пункта, решения
  переставлены, приписка слита в «Ограничения» — exit 0.
- Контроль выведения различает: та же спека без уникальной клаузы и без
  строки выведения — потеря 0.00 (exit 1), со строкой выведения — exit 0.
  Мутант «выведение ничего не выводит» краснеет.
- Неприменимая строка выведения и порог вне (0, 1] — названный отказ
  контракта (exit 2), а не тихий no-op.

Повторы покрыты тестами `tests/test_assertion_diff.py`:
`test_extract_and_compare_contract`,
`test_seeded_loss_reddens_and_reformulation_passes`,
`test_subtract_drops_a_clause_and_unused_rule_is_a_contract_error`,
`test_threshold_out_of_range_is_refused`,
`test_loss_report_is_deterministic`.
