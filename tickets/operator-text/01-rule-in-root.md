# T1 — Правило в корне, вычистка старых форм и пометка плана

Блокеры: нет.
Статус: влит 2026-12-16.

Зачем: полный текст правила текста оператору должен лежать там, где его
видит каждый агент, а старые копии и отдельный файл формы не должны
оставаться рядом с ним.

## Демо-путь

На чистом temp-проекте `init` пишет в `AGENTS.md` управляемый блок с
полным правилом; повторный `init` блок не меняет. В шести скиллах,
справочниках и каноне старых форм и ссылок на `message-form.md` нет,
вместо них одна строка-указатель; сам файл формы удалён; проектный
`AGENTS.md` держит правило в блоке, а не пересказ. Закрытый план
`ask-question-readability` помечает Г1–Г4 заменой, Г5 остаётся. Прогоны и
выводы поиска — в `tickets/operator-text/01-evidence/`.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г1 | `tickets/operator-text/01-evidence/rule-template.log` | `pytest tests/test_skill_init.py::test_operator_text_rule_in_init_template` | Шаблон блока несёт новый заголовок и полный текст: требования обеих форм и канонные «следствие выбора, не свидетельства», «стена отчёта — тот же дефект»; старых имён блоков нет; на базе тест красный; remove-мутация якоря краснит |
| К1.2 | Г1 | `tickets/operator-text/01-evidence/current-block.log` | `pytest tests/test_skill_init.py::test_repo_managed_block_matches_the_init_block` | Управляемый блок корневого `AGENTS.md` совпадает с шаблоном; тест зелёный |
| К1.3 | Г1 | `tickets/operator-text/01-evidence/init-repeat.log` | `probe tickets/operator-text/01-evidence/init-repeat.log` | Первый `init` на temp-проекте пишет блок с правилом, повторный не меняет файл; проект со старым блоком получает правило при следующем `init`; выводы сохранены |
| К1.4 | Г1 | `tickets/operator-text/01-evidence/format.log` | `pytest tests/test_skill_init.py::test_templates_keep_one_paragraph_per_line` | Формат машинного шаблона соблюдён: один абзац или пункт на физической строке; тест зелёный |
| К1.5 | Г2 | `tickets/operator-text/01-evidence/old-forms.log` | `pytest tests/test_operator_text_rule.py::test_old_forms_removed_and_pointers_present` | В рабочих носителях нет «Форма ask-вопроса», «Форма сообщения оператору», «Жанр ask-вопроса», «Жанр сообщения оператору» и `message-form`; полный текст в них не повторяется; старый пересказ в проектном `AGENTS.md` вне блока убран; `message-form.md` удалён; строка «Текст оператору — по правилу из AGENTS.md.» стоит в шести скиллах, `text-style.md`, каноне, зеркале, `review-panel.md`, `review-roles.md`, `pack-contract.md`, `skills/orchestrator/SKILL.md`, `docs/plans/orchestrator-role.md` и проектном `AGENTS.md` |
| К1.6 | Г2 | `tickets/operator-text/01-evidence/tests-anchors.log` | `pytest tests/test_operator_text_rule.py::test_contract_tests_and_anchors_updated` | Старые тесты формы удалены; пять якорей `test_canon_sync.py` и контрактные тесты ship, grilling, to-tickets обновлены под новое правило; суть якорей сохранена |
| К1.7 | Г2 | `tickets/operator-text/01-evidence/kb-gate.log` | `probe tickets/operator-text/01-evidence/kb-gate.log` | Поиск старых имён в рабочих носителях даёт ноль; изменения не выходят за перечисленные носители, личный файл не затронут; `gitmark index`, `lint --strict`, `map` и полный `pytest` зелёные; выводы сохранены |
| К1.8 | Г3 | `tickets/operator-text/01-evidence/old-plan.log` | `pytest tests/test_operator_text_rule.py::test_old_plan_marked_replaced` | В `docs/plans/ask-question-readability.md` Г1–Г4 помечены «Заменено.» с новым домом, Г5 остаётся; тест зелёный |

## Разбор расхождений

Расхождений ожидание/факт не было: все критерии закрыты доказательствами
из `01-evidence/`.

## Панель

Панель: reviewer-spec → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-tests → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-code → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-kb → q38 (qwen-token-plan/qwen3.8-flash), medium.

Обязательные замечания закрыты в этом проходе: регекс проверки ловит все
старые имена с переносом; в тикете есть разбор расхождений; спека юнита
не называет удалённый носитель действующим; у указателя в `text-style.md`
свой раздел; дата `updated` закрытого плана поднята. Необязательные
замечания: длинные строки `review-roles.md` перенесены, замечание к
«Цели» закрытого плана снято — закрытый план не переписывается,
критерии помечены «Заменено.». Отчёт панели —
`01-evidence/panel-report.md`.

## Проверки

- `python3 -m pytest tests/ -q` — 1164 passed, `01-evidence/kb-gate.log`.
- `python3 skills/kb-search/gitmark.py index`, `lint --strict`, `map` —
  чисто, `01-evidence/kb-gate.log`; `planformat check` — проверено 36,
  исключено 5.
- `init` на temp-проекте: первый прогон, повтор и обновление проекта со
  старым блоком — `01-evidence/init-repeat.log`.
- Механические гейты паков — паков нет (`.agents/packs` отсутствует),
  названный пробел.
- `sync`: main запушен в origin вместе с веткой тикета.
