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
## Замер и расхождения

Живой замер (regex гварда `tests/test_traceability.py`, база `5d83bcd`)
против замера спеки (Context): spec: 435 против 425 (планы 417 против
407, канон/reference 18 = 18), invariant: 223 = 223, target: 28 против
27, не-Готово 52 против 51. Причины названы, не подогнаны:

- +10 plan-маркеров — тикеты 01/02, по два маркера в
  `test_canon_sync.py`, `test_skill_grilling.py`,
  `test_skill_kb_curate.py`, `test_ticket_criteria.py`,
  `test_traceability.py` (все на `dry-contract.md` Г1/Г5/Г6);
- +1 target: — `target: 01 review P2` в `test_ticket_criteria.py`
  (тикет 01);
- 51 → 52 не-Готово — критерий `#готово,` (опечатка с запятой,
  `harness-agnostic`) замер спеки счёл Готово-маркером.

Итог конверсии: 417 plan-маркеров базы → 418 адресов (один маркер нёс два
адреса планов — раздвоен; второй такой сведён к одному адресу), плюс два
маркера новых гейтов — живой счёт 420; не-Г якорей на `docs/plans/` —
ноль. Переатрибуцировано 52 маркера к пунктам «Готово» своих юнитов;
переклассификаций в `invariant:` — ноль (это решение оператора, не
исполнителя).

## Доказательства

| критерий | артефакт | итог |
|---|---|---|
| К3.1 | `03-evidence/numbering.md` | 181 пункт в 25 спеках получил Г-ID 1:1; тела 216 пунктов 29 спек побайтово равны базе (`пунктов сверено: 216, тел совпало: 216`) |
| К3.2 | `tests/test_traceability.py::test_spec_markers_use_gotovo_id` | 0 не-Г якорей на `docs/plans/`; на базе красный — 415 ошибок (`03-evidence/base-probe.md`) |
| К3.3 | `03-evidence/reattribution.md` | 52 маркера: было → стало → основание; 0 переклассификаций |
| К3.4 | `tests/test_traceability.py::test_invariant_target_canon_markers_unchanged` | 223 invariant:, 28 target: (27 замера + 1 тикета 01), 18 канон/reference — целы, формы не менялись |

Полный прогон: `1023 passed` (`03-evidence/pytest.log`); `gitmark.py
lint --strict` — чисто.
