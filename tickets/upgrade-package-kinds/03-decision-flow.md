# 03: решение юнита в спеке и поток обновления

**Спека:** [docs/plans/upgrade-package-kinds.md](../../docs/plans/upgrade-package-kinds.md)

Блокеры: 01, 02.
Статус: влит 2026-12-16.

**Что построить.** Юнит объявляет, что отдаёт движку обновления, и поток
остаётся с одним владельцем правил.

1. Новый `tests/test_upgrade_decision.py`: спека с `unit: open` несёт
   `upgrade: none | record | package`; отсутствие поля и значение вне
   набора — красный тест; закрытая спека без поля — зелёная. Мутационная
   проба: временное удаление поля или подмена значения красит тест.
2. `skills/grilling/SKILL.md` требует поле при выходе в спеку; обе копии
   онтологии (`docs/ontology.md`, `skills/kb-curate/ontology.md`) называют
   поле и его значения.
3. `docs/reference/versioning.md` и `docs/ops/upgrade.md` описывают виды
   пакетов, поставляемую поверхность, поле `upgrade` и порядок выпуска:
   коммит записи → локальный тег → `verify --release` → push.
4. `docs/plans/upgrade-engine.md`: фрагмент «Поставляемая поверхность»
   получает «Заменено.» со ссылкой на `versioning.md`, полный текст
   определения остаётся в регламенте.
5. `docs/plans/plan-format.md`: заменить правила отбора по версии
   ссылкой на эту спеку (фразы об отборе в Цели, Г5, решение 8, пункт о
   принятых последствиях в Ограничениях, фразу о месте отбора в
   Контексте). Сохранить версию из реестра версий, правило «один `id` —
   одна запись», свой пакет, ограничение о неизменности поведения пакета
   с оговоркой про `kind` и принятые последствия/восстановление; тикет 04
   остаётся закрытым доказательством.
6. `tests/test_plan_format.py`: убрать хардкод числа проверенных спек;
   полный `pytest` и `gitmark lint --strict` зелёные, переиндексация
   сделана.

## Демо-путь

На временной спеке с `unit: open` без `upgrade` тест красный; после
добавления поля — зелёный. В спеке формата нет второго владельца отбора;
`versioning.md` и `ops/upgrade.md` называют порядок выпуска; полный
`pytest` и линт KB зелёные.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К3.1 | Г2 | `tickets/upgrade-package-kinds/03-evidence/field-mutation.log` | `probe tickets/upgrade-package-kinds/03-evidence/field-mutation.log` | мутационная проба: открытая спека без поля или с недопустимым значением красит `test_upgrade_decision`; закрытая спека без поля зелёная; текущие открытые спеки проходят |
| К3.2 | Г2, Г4 | `tickets/upgrade-package-kinds/03-evidence/carriers.log` | `probe tickets/upgrade-package-kinds/03-evidence/carriers.log` | `grilling`, обе копии онтологии, `versioning.md` и `ops/upgrade.md` называют поле и значения; `upgrade-engine.md` несёт «Заменено.» со ссылкой; в `plan-format` правила отбора заменены ссылкой, остальные правила и доказательства тикета 04 сохранены |
| К3.3 | Г4 | `tickets/upgrade-package-kinds/03-evidence/format-and-lint.log` | `probe tickets/upgrade-package-kinds/03-evidence/format-and-lint.log` | `tests/test_plan_format.py` не хардкодит число проверенных спек; полный `pytest` зелёный; `python3 .agents/skills/kb-search/gitmark.py index` и `lint --strict` — чисто |

## Разбор расхождений

Мутационная проба — `03-evidence/field-mutation.log`: на копии корпуса
удаление поля `upgrade` у открытой спеки и подмена значения на `hybrid`
красят `tests/test_upgrade_decision.py::test_current_open_specs_name_upgrade_decision`
(запущенный pytest, коды 1); текущие открытые спеки зелёные, закрытая
спека без поля зелёная. Носители и замена правил отбора —
`03-evidence/carriers.log`, полный `pytest` (1174 passed) и линт KB —
`03-evidence/format-and-lint.log`. Текущие открытые спеки несут
`upgrade`: `operator-text` — `package` (решение её юнита), `orchestrator-role`
и `upgrade-package-kinds` — `record`; все проходят проверку.

## Панель

Панель: reviewer-spec → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-tests → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-code → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-kb → q38 (qwen-token-plan/qwen3.8-flash), medium.

Обязательные замечания закрыты в этом проходе: противоречие порядка
выпуска в регламенте снято, в ограничении `plan-format` назван `kind` как
разрешённые метаданные отбора; мутационная проба идёт по копии корпуса на
диске и показана красным прогоном pytest. Необязательные замечания
закрыты: ожидание точного текста ошибки снято, якоря онтологии разведены
по пунктам спеки, дата и формулировка обеих копий онтологии
синхронизированы. Отчёт панели — `03-evidence/panel-report.md`.

## Проверки

- `python3 -m pytest -q` — 1174 passed, `03-evidence/format-and-lint.log`.
- `python3 .agents/skills/kb-search/gitmark.py index` и `lint --strict` —
  чисто, `03-evidence/format-and-lint.log`; на ветке обе копии онтологии
  сверялись её же копией.
- Механические гейты паков — паков нет (`.agents/packs` отсутствует),
  названный пробел.
- `sync`: main запушен в origin вместе с веткой тикета.
