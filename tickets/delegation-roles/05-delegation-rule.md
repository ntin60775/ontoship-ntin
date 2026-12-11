# Т5 — правило делегирования в управляемом блоке и в ship

Блокеры: 04.
Статус: влит 2026-12-11.

Зачем: инцидент 8.12 случился в сессии, которая не читала скилл `ship`.
Норма «делегируешь только ролью; роли нет — стоп; маршрут выбирает
`spawn_role`» должна стоять там, где её видит каждая основная сессия, —
в управляемом блоке `AGENTS.md`, который пишет `init`.

## Демо-путь

Новая сессия в проекте с `init` видит правило в блоке «Вход в работу»;
`skills/ship` повторяет его для своих спавнов. Мутация «маршрут
выбираешь сам» краснит тесты.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К5.1 | Г5 | `tickets/delegation-roles/05-evidence/block.log` | `probe tickets/delegation-roles/05-evidence/block.log` | блок «Вход в работу» в `skills/init/SKILL.md` и в `AGENTS.md` проекта несёт правило дословно одинаково; `grep` находит норму в обоих файлах |
| К5.2 | Г5 | `tickets/delegation-roles/05-evidence/carriers.log` | `probe tickets/delegation-roles/05-evidence/carriers.log` | `skills/ship/SKILL.md` несёт правило; в `docs/reference/harnesses.md` и `skills/ship/references/review-panel.md` правила нет — носителей ровно два |
| К5.3 | Г5 | `tickets/delegation-roles/05-evidence/tests.log` | `pytest tests/test_skill_init.py::test_entry_section_rules_are_pinned_and_mutation_reddens` | зелёный; мутация «маршрут выбираешь сам» краснит оба файла тестов — `tests/test_skill_init.py::test_entry_section_rules_are_pinned_and_mutation_reddens` и `tests/test_skill_ship.py::test_delegation_rule_is_pinned_and_mutation_reddens`; паритет формулировки блока и ship сторожит `tests/test_skill_ship.py::test_delegation_rule_parity_between_block_and_ship`, отсутствие третьего носителя — `tests/test_skill_ship.py::test_delegation_rule_has_no_third_normative_carrier` |

## Разбор расхождений

- Колонка «проверка» К5.1–К5.3 называет `probe <log>`; инструмента
  `probe` в этой сессии нет — артефактами служат сами логи, команды в их
  шапках воспроизводимы (`cmp`, `sha256sum`, `grep -n`, pytest, npm).
  Отсутствие `probe` — названный пробел окружения, не расхождение
  ожидания с фактом.
- «Носителей ровно два» (решение 5) — про нормативные носители, не про
  число файлов: текст правила физически лежит в трёх файлах —
  `skills/init/SKILL.md` (шаблон) и `AGENTS.md` (его установленная копия)
  — один носитель, `skills/ship/SKILL.md` — второй. Счётчики `grep -c`
  по пяти файлам: 1, 1, 1, 0, 0 (`05-evidence/carriers.log`).
- В `skills/ship/SKILL.md` раздела «Делегирование» не было; правило
  добавлено новым разделом `## Делегирование` сразу после «Вход по
  ролям» (пример тикета). Проза завернута по 80 колонкам; после свёртки
  переноса формулировка дословно равна строке блока
  (`05-evidence/carriers.log`).
- В блок правило добавлено одним пунктом списка, вторым пунктом «Входа в
  работу» — после пункта про ship-флоу; остальные пункты не менялись,
  блок по-прежнему живёт по правилу «один абзац на строку»: 24 строки,
  `cmp` exit 0, один `sha256` у шаблона и `AGENTS.md`
  (`05-evidence/block.log`).
- Спека (решение 5) пересказывает норму формой «делегируешь только
  ролью из активной раскладки; …», тикет и оба носителя несут императив
  «Делегируй только ролью из активной раскладки: …; маршрут выбирает
  `spawn_role`, не сессия.» Норма одна, носители между собой совпадают
  дословно; расхождение спека↔носитель оставлено как есть переводом
  императива.
- `docs/reference/harnesses.md` и
  `skills/ship/references/review-panel.md` не тронуты: `git show
  --name-only` перечисляет файлы коммита — пять файлов контракта, тикет и
  три лога, справочников в списке нет (`05-evidence/carriers.log`).
- Паков нет: `.agents/packs/` в окружении отсутствует, гейтов пака ноль;
  шаг назван «паков нет» — это пробел отчёта, не зелёный гейт.
- P3 панели Т5 закрыты правкой: паритет двух носителей сторожат
  постоянные тесты `test_delegation_rule_parity_between_block_and_ship` и
  `test_delegation_rule_has_no_third_normative_carrier` в
  `tests/test_skill_ship.py` (краснеют на расхождении формулировок и на
  третьем нормативном носителе); К5.3 называет оба файла тестов; шапка
  `05-evidence/carriers.log` приведена к прогону до коммита, `git show` из
  тела убран.
- Иных расхождений ожидания и факта не было.

## Что не входит

Доставка блока в проекты парка — при следующем `init`/`upgrade`;
глобальный `~/.agents/AGENTS.md`.