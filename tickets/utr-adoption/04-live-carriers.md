# Тикет 04 — Живые носители УТР

Блокеры: 02, 03.
Статус: влит 2026-12-21.

Зачем: довести УТР до всех живых носителей и их якорей. После тикета
правила, справочники, скиллы, канон, онтологии и шаблон `init` говорят
на одном языке, старые формы и лишние лимиты не возвращаются.

## Демо-путь

Поиск старых формулировок по живым носителям даёт ноль; канон и его
зеркало держат оговорку о приоритете УТР; управляемый блок `init` несёт
ядро и указатель; `pytest`, `gitmark index`, `lint --strict` и
`utr_lint` зелёные.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К4.1 | Г5 | `tickets/utr-adoption/04-evidence/carriers.log` | `pytest tests/test_utr_carriers.py::test_all_live_carriers_use_utr` | Все живые носители из списка Г5 переведены на УТР и правило маркера; императив единственного числа, запрет «вы»-форм, лимиты «30 слов» и «1–2 предложения» отсутствуют; интерфейсные лимиты ask и гейт сохранены; поиск и тест зелёные |
| К4.2 | Г5 | `tickets/utr-adoption/04-evidence/canon.log` | `pytest tests/test_utr_carriers.py::test_canon_priority_clause` | Канон и его зеркало явно говорят: язык и форма — по УТР, остальная цепочка приоритетов норм сохраняется; якоря `test_canon_sync.py` обновлены одним изменением во всех носителях; тест зелёный |
| К4.3 | Г5 | `tickets/utr-adoption/04-evidence/init.log` | `pytest tests/test_utr_carriers.py::test_init_managed_block_carries_utr` | Управляемый блок `skills/init/SKILL.md` несёт ядро УТР и указатель на установленный скилл и глоссарий; `test_operator_text_rule` и `test_skill_init` обновлены; повторный `init` блок не меняет; тест зелёный |
| К4.4 | Г5 | `tickets/utr-adoption/04-evidence/lint.log` | `probe tickets/utr-adoption/04-evidence/lint.log` | `utr_lint.py` по изменённым носителям и поиск старых формулировок записаны; `pytest`, `gitmark index`, `gitmark lint --strict` и `map` зелёные |
| К4.5 | Г5 | `tickets/utr-adoption/04-evidence/manual.md` | `probe tickets/utr-adoption/04-evidence/manual.md` | `docs/reference/model-comparison.md` переведён вручную, автоматического якоря нет; ручная проверка записана; остальные носители из Г5 проверены поиском |

## Что не входит

Ask-гейт и его проба — тикет 02. Закрытые спеки и отчёты — тикет 03.
Выпуск, аудит гейтов и потребители — тикет 05.

## Разбор расхождений

После слияния оператор указал на пробел в списке Г5. В него не входили
`skills/kb-search/SKILL.md`, `skills/kb-curate/SKILL.md`, корневой
`README.md`, `skills/README.md`, `plugins/dsh-ontoship/README.md` и живые
документы KB в `docs/` вне `docs/plans/`. Список Г5 и «Рамки» спеки
дополнены. Эти носители переведены, evidence пересчитано на 45 носителей.
Закрытые спеки, тикеты и ишью оставлены историей: массовой переписки
исторических записей нет.

## Панель

Панель: reviewer-spec → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-tests → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-code → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-kb → minimax-high (minimax-deepseek/DeepSeek-Flash), high.

Правки прохода по находкам панели. В `skills/to-tickets/SKILL.md`
восстановлено распределение обязанностей: файл несёт демо-путь, критерии
и блокирующие рёбра, критерии нового поведения падают на базе,
критерии-инварианты зелёные на базе. В `skills/ship/SKILL.md` исправлены
оборот «Исполнитель — панель» и императивы в шаге ревью. В
`skills/grilling/SKILL.md` агент снова выносит нарезку в ask-инструмент
хоста. Обращения на «ты» и «вы» в `pack`, `testing`, `to-tickets` и
`onto-doc` заменены нейтральными формулировками. Поиск императивов
единственного числа и форм второго лица в `tests/test_utr_carriers.py`
расширен на таблицы. Evidence дополнено прогоном плагина ask-формата,
пробой повторного init, полными командами и счётом 45 носителей.
Служебный симлинк `plugins/dsh-ontoship/node_modules` удалён до коммита.
