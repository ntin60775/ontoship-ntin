# deliver install-only не тронут, миграция — отдельная процедура (К8.2)

Спека: [dry-contract.md](../../../docs/plans/dry-contract.md), Г8; тикет 08,
критерий К8.2. Ожидание: deliver остаётся install-only, миграция — отдельная
процедура со своим контрактом; контракты `deliver.md`/`continue-removal.md`
целы.

## Контракты deliver не изменены

База среза `e7aac56`, ветка `dry-contract-08`.

```
$ git diff --name-only e7aac56..HEAD -- \
    skills/deliver docs/plans/deliver.md docs/plans/continue-removal.md
(пусто)

$ git status --porcelain -- \
    skills/deliver docs/plans/deliver.md docs/plans/continue-removal.md
(пусто)
```

Ноль изменённых файлов: протокол deliver и договорные утверждения двух спек
не правились. Полный набор `tests/` зелёный, включая
`tests/test_skill_deliver.py` (5 passed).

## Миграция — отдельная команда и свой контракт

- Бандл `skills/migrate/SKILL.md` — отдельная команда со своим входом,
  инвариантами, шагами, остановками и актом; в установщике это отдельный
  элемент массива:

  ```
  readonly SKILLS=(kb-search kb-curate init grilling to-tickets ship \
  testing critic onto-doc pack deliver migrate)
  ```

  (`scripts/install.sh:26`); строка в индексе `skills/README.md`; паритет
  состава держат `tests/test_install.py` и `tests/test_pack_channel.py`.
- `docs/ops/migration-dry-contract.md` — runbook процедуры, строка в
  `docs/ops/README.md`.
- Контракт `migrate`, инвариант 2: контракт deliver не правится
  (`skills/deliver/SKILL.md` остаётся install-only); спеки `deliver.md` и
  `continue-removal.md` — обычные закрытые спеки потребителя, их договорные
  утверждения сохраняет assertion-diff, текст чистится по общим правилам
  Г7.

## Проба

На `/tmp`-копии спеки `deliver.md` и `continue-removal.md` вычищены как
закрытые спеки потребителя (это текст потребителя по Г7, не изменение
контракта deliver); assertion-diff по ним — 0 потерь, сам бандл deliver в
копии не правился. Числа и логи — [migration-probe.md](migration-probe.md).

## Чтение

deliver остаётся install-only: его протокол, шаг карты состояний и контракт
акта не менялись. Миграция не запускает deliver-акт и не переписывает его
контракт: у неё свой вход, свой акт `migration dry-contract` и свой отчёт.