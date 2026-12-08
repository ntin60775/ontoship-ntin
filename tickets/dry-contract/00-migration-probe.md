# 00-migration-probe — живая проба миграции KB (К8.3)

Спека [dry-contract.md](../../docs/plans/dry-contract.md), Г8 называет отчётом пробы
этот адрес. Полный текст отчёта — [08-evidence/migration-probe.md](08-evidence/migration-probe.md);
тикет 08, критерий К8.3, называет артефактом `08-evidence/migration-probe.md`.
Расхождение адресов названо: один полный текст, второй адрес — ссылка.

Итог: прогон 3 (финальный регламент, продюсер стабилен) — 28 закрытых
спек учтены, 26 вычищено, 2 сохранены (entry-and-continuity,
review-slices), открытая dry-contract не тронута; assertion-diff 970
утверждений в базисе, 0 потерь; нулевой скан 0; тесты 1009 passed; акт
`migration dry-contract` result ok на `v0.8.0-194-g88e8e58`; вопросов к
автору 0. Прогоны 1 и 2 — в `08-evidence/probe-run1/`,
`08-evidence/probe-run2/`.
