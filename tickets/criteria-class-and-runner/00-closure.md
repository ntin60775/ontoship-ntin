# 00-closure — закрытие юнита (--closure)

## Закрытие пунктов

| пункт | критерий | артефакт |
|---|---|---|
| Г1 | К1.1 | tickets/criteria-class-and-runner/01-evidence/g1-run-form.log |
| Г2 | К1.2 | tickets/criteria-class-and-runner/01-evidence/g2-kind.log |
| Г3 | К1.3, К1.4 | tickets/criteria-class-and-runner/01-evidence/g3-to-tickets.log, tickets/criteria-class-and-runner/01-evidence/g3-canon.log |
| Г4 | К1.5, К1.6 | tickets/criteria-class-and-runner/01-evidence/g4-corpus.log, tickets/criteria-class-and-runner/01-evidence/g4-full-pytest.log |
| Г5 | К1.7, К1.8 | tickets/criteria-class-and-runner/01-evidence/g5-package.log, tickets/criteria-class-and-runner/01-evidence/g5-release-gate.log |

## Нарушения

нарушений нет

## Доказательства выпуска и закрытия

- Тикет 01 влит в `main`: `495258c`, строка `Статус: влит` в файле тикета.
- Запись версии в реестре: `upgrade/ledger.yaml` — `v4.0.0`,
  `packages: [criteria-class-runner]`; коммит записи `d4c9ed6`.
- Гейт выпуска: `01-evidence/release-gate.log` — локальный тег `v4.0.0`
  на `495258c`, `verify: ok`, тег и ветка отправлены в `origin`.
- Проба с дерева тега: `01-evidence/tag-probe.log` — клон тега `v4.0.0`,
  `install.sh --copy` и `--check: ok`, 1290 passed, KB-линт, формат плана
  и валидатор критериев зелёные.
- Закрытие: ишью 44 закрыто, строка индекса обновлена, спека
  `criteria-class-and-runner` имеет `unit: done`.
