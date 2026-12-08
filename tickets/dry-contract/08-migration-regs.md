# Тикет 08 — регламенты миграции парка + проба на /tmp-копии

Блокеры: 07, 09 (механизм завершён, локальный трекер ишью Г9).
Спека: docs/plans/dry-contract.md, пункт «Готово» Г8.

Обозначения: Г<n> — пункт «Готово» спеки; К<n>.<m> — критерий приёмки.

## Демо-путь

Отдельный агент без автора гоняет полную миграцию на /tmp-копии этого
репо: обновление установки, вычистка 28 спек новым механизмом,
перетрассировка, акт — без вопросов к автору. Регламент самодостаточен.
Показать: отчёт пробы + runbook + install --check на erp-demo.

## Скоуп

- docs/ops/migration-dry-contract.md (node_type: runbook, первый в ops;
  строка в docs/ops/README.md) + отдельная команда/скилл миграции со
  своим контрактом. deliver НЕ трогается (install-only; контракты
  deliver.md/continue-removal.md целы).
- Процедура: фиксация истории в git потребителя до вычистки → обновление
  установки OntoShip → вычистка спек потребителя новым механизмом
  (Г1–Г7) → перетрассировка тестов → --check состояния → канал → акт.
- Скоуп процедуры: закрытые спеки (unit: done); открытые под идущими
  тикетами не трогаются. Однократность по акту/реестру. Грязное дерево —
  стоп и вопрос оператору. Мутация потребителя — с подтверждения.
- Проба: отдельный агент, /tmp-копия этого репо (все 28 спек с реальной
  хроникой), полная процедура включая мутацию, изолированно, без вопросов
  к автору; отчёт tickets/dry-contract/00-migration-probe.md. erp-demo —
  install --check read-only (не мутирует).

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К8.1 | Г8 | tickets/dry-contract/08-evidence/runbook-lint.md | probe tickets/dry-contract/08-evidence/runbook-lint.md | runbook node_type runbook, индекс связан, lint чист |
| К8.2 | Г8 | tickets/dry-contract/08-evidence/deliver-untouched.md | probe tickets/dry-contract/08-evidence/deliver-untouched.md | deliver install-only не тронут, миграция отдельная процедура |
| К8.3 | Г8 | tickets/dry-contract/08-evidence/migration-probe.md | probe tickets/dry-contract/08-evidence/migration-probe.md | процедура исполнена без вопросов к автору, 28 спек вычищены, акт |
| К8.4 | Г8 | tickets/dry-contract/08-evidence/erp-demo-check.md | probe tickets/dry-contract/08-evidence/erp-demo-check.md | --check read-only, потребитель не мутирован |
| К8.5 | Г8 | tickets/dry-contract/08-evidence/procedure-scope.md | probe tickets/dry-contract/08-evidence/procedure-scope.md | скоуп unit: done, однократность по акту, грязное дерево — стоп названы |