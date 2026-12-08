# 03-evidence — красная проба на базовом коммите (К3.2)

Гейт «ноль не-Г spec:-якорей на `docs/plans/`» обязан краснеть на базе.
Проба: дерево базового коммита `5d83bcd` в `/tmp/dc03-base`
(`git archive 5d83bcd`), поверх — только новый `tests/test_traceability.py`
с гейтами тикета; база не менялась.

## Прогон

```
$ cd /tmp/dc03-base && python3 -m pytest tests/test_traceability.py -q
tests/test_traceability.py:302: AssertionError
=========================== short test summary info ============================
FAILED tests/test_traceability.py::test_spec_markers_use_gotovo_id - assert [...
1 failed, 4 passed in 0.09s
```

## Ошибки гейта на базе

```
errors: 416
  docs/plans/standards-autoship.md uses section address 'готово', expected #Г<n>
  docs/plans/standards-autoship.md uses section address 'решения', expected #Г<n>
  docs/plans/standards-autoship.md uses section address 'готово', expected #Г<n>
```

## Чтение

416 ошибок = 417 plan-маркеров базы, из них 2 уже несли `#Г6` (тикет 01)
и 415 адресовали секции; ещё один маркер нёс на той же строке второй
адрес плана (`test_skill_init.py::test_block_is_verbatim_and_has_one_marker_pair`)
— он даёт вторую ошибку, отсюда 416. На базе гейт красный по правильной
причине: пункты «Готово» 25 спек не несут Г-ID, plan-маркеры адресуют
секции. После конверсии тот же гейт зелёный — см. `pytest.log`.

Проба `test_invariant_target_canon_markers_unchanged` на базе зелёная:
формы `invariant:`/`target:`/канон-адресов конверсия не трогала — гейт
сторожит их сохранность, а не новое поведение.
