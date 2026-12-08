# Тикет 01 — жанр спеки + валидаторы гигиены/единого источника

Блокеры: нет (базовый коммит).
Спека: docs/plans/dry-contract.md, Г1 (carriers жанра), Г5, Г6.
Статус: влит 2026-12-08

## Демо-путь

Новый жанр спеки работает end-to-end: пилот dry-contract проходит
валидаторы формы; якорные тесты жанра/гигиены/единого источника красные
на базе → зелёные после правки carriers. Показать: прогон валидатора на
пилоте + pytest якорных тестов.

## Скоуп

- grilling/SKILL.md, ontology.md, text-style.md: жанр = контрактная зона
  (Цель/Готово/Рамки/Ограничения/Контекст) + зона записей «Решения»
  (номер/решение/кто); хроника не пишется; даты решений — git.
- validate_criteria.py / test_ticket_criteria.py: гигиена «Готово» —
  процессное состояние/дата в пункте краснеет (Г5, скоуп новые спеки).
- test_traceability.py: единый источник — якорная формулировка правила
  встречается ровно один раз (счётчик), полная запись гейта в спеке
  отсутствует (Г6).
- Канон НЕ заменяется здесь (тикет 02); carriers жанра правятся, паритет
  онтологии I8 (test_skill_kb_curate) + test_canon_sync для канона/зеркала.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г1 | tickets/dry-contract/01-evidence/anchor-tests.md | pytest tests/test_skill_grilling.py::test_spec_genre_contract_and_records_zones | якоря жанра зелёные (на базе красные) |
| К1.2 | Г1 | tickets/dry-contract/01-evidence/anchor-tests.md | pytest tests/test_skill_kb_curate.py::test_plan_genre_ontology_parity | паритет жанра I8 зелёный (на базе красный) |
| К1.3 | Г5 | tickets/dry-contract/01-evidence/anchor-tests.md | pytest tests/test_ticket_criteria.py::test_process_state_in_gotovo_reds | фикстура процессного пункта/даты краснеет |
| К1.4 | Г6 | tickets/dry-contract/01-evidence/anchor-tests.md | pytest tests/test_traceability.py::test_single_source_rule_and_gate_link | дубль правила/полная запись гейта краснеет |
| К1.5 | Г1, Г5 | tickets/dry-contract/01-evidence/pilot-check.md | probe tickets/dry-contract/01-evidence/pilot-check.md | пилот dry-contract проходит форму (Г-ID, одна строка Доказательство, нет процессных состояний) |