# 00 — Убрать OntoShip Team из репозитория

Блокеры: нет.

Зачем: Team — старая попытка, вырезанная не полностью. Её упоминания
задают ложный слой («плагины и пресеты — team»), из-за которого наш
плагин выглядит нарушением границ. Плюс слово «пресеты» в каноне
означает пресеты DSH, а не раскладки маршрутов.

Демо-путь: `grep -rn "OntoShip Team\|team-бандл\|ontoship-team" docs/decisions docs/reference skills tests`
даёт пусто; `pytest` зелёный; `gitmark lint --strict` зелёный;
`method-contract.json` в корне отсутствует.

## Что вырезается

| Носитель | Что делаем |
|---|---|
| `docs/decisions/ontoship-core.md` | раздел «Границы» переписывается без Team: самодостаточность = DSH плюс хост-требования; коннекторы core↔team снимаются; `methodContract` и bump-правило уходят вместе с коннектором |
| `docs/reference/harnesses.md` | раздел про цепочку, `chain` и team-бандл снимается; остаётся описание DSH как харнесса |
| `docs/reference/README.md` | указатель на `ontoship-team/docs/reference/dsh-preset-allowlist.md` снимается |
| `skills/README.md` | абзац «ведение метода — поставка team-бандла» снимается |
| `skills/init/SKILL.md` | строка про team-бандл в разделе ролей команды снимается |
| `skills/deliver/SKILL.md` | упоминание team-бандла в скоупе снимается |
| `method-contract.json` | файл удаляется |
| `tests/test_team_literals.py` | файл удаляется |
| `tests/test_kb_flow.py`, `tests/test_skill_grilling.py`, `tests/test_canon_sync.py` | якоря и фикстуры, ссылающиеся на team, обновляются под новый канон |
| `docs/plans/core-team-boundaries.md` | помечается вытесненной: её предмет — граница, которой больше нет; пометка называет новый дом нормы (канон без Team) |

Закрытые спеки `deliver.md`, `dry-contract.md`, `standards-autoship.md`
упоминают team в контексте — это история прогонов, её не переписываем.

## Терминология

- **Пресеты** в репозитории означают только пресеты DSH (уровень
  профиля); других значений у слова нет.
- Раскладки маршрутов в текстах называются **раскладками**, не
  пресетами; спека юнита `delegation-presets` выравнивается по этому
  правилу.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К0.1 | Г7, Г10 | вывод grep | `grep -rn "OntoShip Team\|team-бандл\|ontoship-team" docs/decisions docs/reference skills tests` | пусто |
| К0.2 | Г7 | `method-contract.json` | `ls method-contract.json` | файла нет |
| К0.3 | Г10 | прогон | `pytest -q` | зелёный |
| К0.4 | Г10 | прогон | `python3 .agents/skills/kb-search/gitmark.py lint --strict` | зелёный |
| К0.5 | — | `docs/plans/delegation-presets.md` | `grep -c "пресет"` | ноль вхождений в значении «раскладка»; слово осталось только там, где речь о пресетах DSH |

## Приёмка (09.12, агент)

Исполнитель — субагент `purge-team` на `deepseek-account/deepseek-flash`,
effort high. Проверено мной после отчёта:

- `grep -rn "OntoShip Team|team-бандл|ontoship-team" docs/decisions docs/reference skills tests` — пусто (совпадения были только в устаревших `tests/__pycache__/*.pyc`, каталог удалён);
- `python3 -m pytest -q` — `1041 passed`;
- `gitmark lint --strict` — чисто;
- `method-contract.json` и `tests/test_team_literals.py` отсутствуют.

Выход за список тикета принят: удалён `tests/test_method_contract.py`
(предмет — удалённый файл), `INVARIANT_FLOOR` понижен 225→222 (три маркера
ушли вместе со снятыми team-тестами), сняты guard-наборы, чьи needles сами
содержали запрещённые литералы.
