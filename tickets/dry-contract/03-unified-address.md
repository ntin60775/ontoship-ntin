# Тикет 03 — единый адрес: нумерация + конверсия + переатрибуция

Блокеры: 01.
Спека: docs/plans/dry-contract.md, Г3.

## Демо-путь

Трассировка spec: на планы стоит на устойчивых Г-ID: 25 спек получили
номера 1:1, 407 plan-маркеров конвертированы, 51 не-Готово переатрибуцирован;
invariant:/target:/канон-маркеры целы. Показать: валидатор «ноль не-Г
spec:-якорей на docs/plans/» + test_traceability.

## Скоуп

- Retro-нумерация «Готово» 25 спек без Г-ID: 1:1 маркировка существующих
  пунктов (решение 5), не разбиение/переформулирование; ID стабильны.
- Конверсия 407 plan-маркеров tests/ к spec:<path>#Г<n>.
- Переатрибуция 51 не-Готово plan-маркера: к Г «Готово» того же юнита
  (переатрибуция доказательства) или переклассификация в invariant:
  решением оператора.
- invariant: (223), target: (27), 18 spec:-маркеров на канон/reference —
  не трогаются (формы канона целы).

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К3.1 | Г3 | tickets/dry-contract/03-evidence/numbering.md | probe tickets/dry-contract/03-evidence/numbering.md | 25 спек получили Г-ID 1:1, утверждения не изменены |
| К3.2 | Г3 | вывод pytest | pytest tests/test_traceability.py::test_spec_markers_use_gotovo_id | ноль не-Г spec:-якорей на docs/plans/ (на базе красный) |
| К3.3 | Г3 | tickets/dry-contract/03-evidence/reattribution.md | probe tickets/dry-contract/03-evidence/reattribution.md | 51 переатрибуцирован к Г или invariant: решением оператора |
| К3.4 | Г3 | вывод pytest | pytest tests/test_traceability.py::test_invariant_target_canon_markers_unchanged | 223 invariant:/27 target:/18 канон spec: целы |