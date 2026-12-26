# 03 — скиллы потока, справочники и явная ревизия восьми закрытых спек

Блокеры: 1, 2

**Спека:** [docs/plans/spawn-fresh-layout.md](../../docs/plans/spawn-fresh-layout.md)

**Зачем:** скиллы `orchestrator`, `ship`, `critic` и `onto-doc` и их
справочники требуют открывать пачку спавна, а восемь закрытых спек содержат
противоречащие снятию пачек нормы. Тикет приводит их к живому чтению в
`spawn_role` без повтора консилиума и переписывания истории тикетов.

## Что сделать

1. Обновите существующие тесты и добавьте новые проверки с docstring-маркером
   `spec: docs/plans/spawn-fresh-layout.md#Г5` до правки текстов и запишите
   их красный прогон на базе в `tickets/spawn-fresh-layout/03-evidence/base-red.log`
   (тесты падают на базовом коммите):
   - в `tests/test_canon_sync.py` добавьте тест
     `test_spawn_batch_revision_in_closed_specs`: для списка из восьми файлов
     `delegation-presets.md`, `delegation-roles.md`,
     `layouts-panel-creation.md`, `orchestrator-rework-sessions.md`,
     `orchestrator-role.md`, `orchestrator-supervision.md`,
     `upgrade-engine.md` и `specialist-roles-flow.md` в `docs/plans/`
     проверяет, что у каждого стоит `unit: done`, раздел `## Решения`
     содержит подстроку `](spawn-fresh-layout.md)`, а во всём тексте файла
     отсутствуют подстроки `spawn_batch_begin` и `spawn_batch_end`;
   - в `tests/test_skill_orchestrator.py` добавьте тест
     `test_orchestrator_spawns_roles_without_batches` (отсутствие снятых
     имён и слов про пачку спавна, сохранение правила новой сессии ребёнка
     на раунд через `spawn_role` с новым именем и запрет `send_message`
     прежней сессии);
   - обновите ожидания в `tests/test_kb_flow.py`,
     `tests/test_review_roles.py`, `tests/test_skill_ship.py` и существующих
     проверках `tests/test_skill_orchestrator.py` и `tests/test_canon_sync.py`,
     которые раньше требовали наличия пачек или снятых имён инструментов.
2. Перепишите тексты скиллов и справочников под снятие пачек спавна (без
   литералов `spawn_batch_begin` и `spawn_batch_end` и без фраз из списка
   негативного grep К3.3):
   - `skills/orchestrator/SKILL.md` — уберите открытие и закрытие пачки
     вокруг `spawn_role`, «новой пачке», «пакетом пачки» и прозу про пачку
     спавна; норму новой сессии ребёнка на каждый раунд работы воркера
     назовите «новой сессией ребёнка через новый вызов `spawn_role`».
     Сохранённые смыслы «пачки находок доработки» и «пачки панели» не
     относятся к спавну, но проверяемые фразы К3.3 в них быть не должно;
   - `skills/ship/SKILL.md` и `skills/ship/references/review-panel.md` —
     уберите «внутри пачки», «Откройте пачку», «роль, пачку» и снятые имена;
     панель стартует через `spawn_role` на маршрутах пула активной раскладки
     по кругу, `roles_check` вызывается для проверки покрытия ролей без
     открытия пачки;
   - `skills/critic/SKILL.md` — в предполётной сверке оставьте `roles_check`
     без открытия пачки; вместо «в открытой пачке» и «внутри пачки» пишите
     «на слоте пула активной раскладки». Сохраните раздачу `slot: "pool"`
     по кругу, старт живых членов одним сообщением и один консилиум на юнит;
   - `skills/onto-doc/SKILL.md` и
     `skills/onto-doc/references/ontodoc-run.md` — уберите «внутри пачки» и
     снятые имена у fan-out кураторов;
   - `docs/reference/harnesses.md` — замените «`spawn_role`, пачка» и «внутри
     пачки» на вызов `spawn_role` на маршруте активной раскладки из живого
     файла без пачки; у слотов пула уберите «внутри пачки».
3. Выполните явную ревизию восьми закрытых спек (сохраните `unit: done`,
   `status` и несвязанные нормы; действующие фрагменты про пачки спавна
   перепишите, а снятые формулировки удалите):
   - `docs/plans/delegation-presets.md` — в Г5 и определении «Активная
     раскладка» снимите фиксацию раскладки на пачку спавнов: активная
     раскладка — запись с `active: true` в живом файле, а маршрут роли или
     слота пула выбирается из неё на каждый вызов `spawn_role`. Пометки
     «Заменено.» других пунктов сохраните;
   - `docs/plans/delegation-roles.md` — в Г7, абзаце про открытую пачку и
     решении про последовательность пачки замените последовательность с
     инструментами пачки на прямые вызовы `spawn_role` (три независимых
     вызова для проб ролей в Г7 — количество и состав ролей не меняются);
   - `docs/plans/layouts-panel-creation.md` — перепишите как фрагменты про
     открытие пачки, так и отказные списки и строку закрытия, где назван снятый
     инструмент: в разделе «Цель», в критерии Г4 (отказы `spawn_role` при
     отсутствии раскладки и отсутствие пачки спавна), в строке закрытия про
     ишью 33 и в решении 1 таблицы «Решения». Во всех них при отсутствии живого
     файла с причиной «раскладка не настроена» отказывает `spawn_role` (и там,
     где перечислены вместе, `roles_check` и `init`), без снятого инструмента
     и без создания пачки спавна;
   - `docs/plans/orchestrator-rework-sessions.md` и
     `docs/plans/specialist-roles-flow.md` — перепишите только привязки к
     пачке спавна: в `orchestrator-rework-sessions.md` это Г1 (без фразы
     про пачку спавна), строки ревизии, где снятая фраза приводилась как
     действующая норма пачки, и формулировки «новая пачка спавна» / «новые
     пачки спавна» в описании повторных запусков воркера (замените на «новую
     сессию ребёнка» / «новые вызовы `spawn_role`» и обновите строку в
     «Решениях», фиксировавшую пачки спавна); в `specialist-roles-flow.md` это
     «в одной пачке» в Г9, разделе «Цена доказательства» и решении 13
     (замените на «двумя новыми независимыми сессиями ребёнка через
     `spawn_role` без общей пачки» — фразу «общей пачки» не используйте,
     пишите «двумя новыми вызовами `spawn_role`»). Нормы «пачки находок
     доработки», «пачки панели» и источников пачки находок не трогайте;
   - `docs/plans/orchestrator-role.md` и
     `docs/plans/orchestrator-supervision.md` — уберите открытие/закрытие
     пачки, «новую пачку» и «пачку» в значении пачки спавна в действующем
     тексте, пояснениях тестов и решениях, где пачка спавна описана как
     действующая норма; норму новой сессии ребёнка на раунд сохраните;
   - `docs/plans/upgrade-engine.md` — в критерии Г6 замените список четырёх
     инструментов в брифе `init` на проверку набора из `spawn_role` и
     `roles_check` и перезагрузки плагина до `roles_check`. Файл
     `tests/test_skill_deliver.py` этот тикет не правит (его ведёт тикет 02);
     если существующий тест сторожит старое упоминание в `upgrade-engine.md`,
     согласуйте его в `tests/test_canon_sync.py`, не трогая чужой файл;
   - в раздел `## Решения` каждой из восьми спек добавьте строку таблицы
     следующего свободного номера: решение о снятии пачек спавна и живом
     чтении маршрута в `spawn_role`, в колонке «кто» — `оператор, юнит
     spawn-fresh-layout`, в тексте решения дайте markdown-ссылку
     `[spawn-fresh-layout.md](spawn-fresh-layout.md)` (она даёт точную
     подстроку `](spawn-fresh-layout.md)` внутри раздела «Решения»). В самой
     строке решения не пишите литералы `spawn_batch_begin` и `spawn_batch_end` —
     называйте их «снятые инструменты пачек спавна».
4. Проверьте `docs/plans/README.md`: строка проекта должна быть ровно
   `- [spawn-fresh-layout.md](spawn-fresh-layout.md)` без пояснений после
   скобки. После правки документов `docs/` пересоберите индекс KB и линт:
   `python3 skills/kb-search/gitmark.py index` и
   `python3 skills/kb-search/gitmark.py lint --strict` («✓ чисто»).

## Демо-путь

1. Показать дифф восьми закрытых спек: действующие нормы пачек спавна
   переписаны, нормы пачек находок сохранены, в «Решениях» есть ссылки.
2. Показать пустой вывод обоих grep из К3.3 и вывод теста К3.1 по всем
   восьми файлам.
3. Показать итоговую строку полного `python3 -m pytest -q` с кодом 0.

## Критерии приёмки

| ID | проверяет | вид | артефакт | проверка | ожидание |
|---|---|---|---|---|---|
| К3.1 | Г5 | `spec` | `tickets/spawn-fresh-layout/03-evidence/g5-closed-specs.log` | `pytest tests/test_canon_sync.py::test_spawn_batch_revision_in_closed_specs` | Тест падает на базовом коммите. После правки все восемь спек сохраняют `unit: done`, в разделе «Решения» каждой есть подстрока `](spawn-fresh-layout.md)`, ни в одной из восьми нет подстрок `spawn_batch_begin` и `spawn_batch_end`, включая отказные списки `layouts-panel-creation.md` |
| К3.2 | Г5 | `spec` | `tickets/spawn-fresh-layout/03-evidence/g5-orchestrator.log` | `pytest tests/test_skill_orchestrator.py::test_orchestrator_spawns_roles_without_batches` | Тест падает на базовом коммите. После правки `skills/orchestrator/SKILL.md` не содержит снятых инструментов, но сохраняет норму новой сессии ребёнка на раунд через `spawn_role` с новым именем и без `send_message` прежней сессии; обновлённые тесты `test_kb_flow.py`, `test_review_roles.py` и `test_skill_ship.py` зелёные в полном прогоне |
| К3.3 | Г5 | `spec` | `tickets/spawn-fresh-layout/03-evidence/g5-greps.log` | `run bash -c '! grep -rn -e spawn_batch_begin -e spawn_batch_end skills/ docs/reference/ docs/ops/ plugins/dsh-ontoship/README.md && ! grep -rn -e "внутри пачки" -e "открытой пачке" -e "Откройте пачку" -e "открыть пачку" -e "пачки спавна" -e "пачку спавна" -e "пачка спавна" -e "пакетом пачки" -e "новой пачке" -e "роль, пачку" skills/ docs/reference/harnesses.md docs/ops/upgrade.md plugins/dsh-ontoship/README.md'` | Проверка падает на базовом коммите. После правок обе команды grep дают пустой вывод (внутренний код 1 от `grep`, итоговый код команды 0): ни снятых имён, ни фраз прозы пачек спавна в скиллах, живых справочниках и README плагина не осталось |
| К3.4 | Г5 | `strengthen` | `tickets/spawn-fresh-layout/03-evidence/g5-full-pytest.log` | `run python3 -m pytest -q` | Зелёный регресс: полный `python3 -m pytest -q` завершается кодом 0 без падений, включая `test_no_session_state.py` и тесты скиллов. Падает на мутации ожидания: если вернуть строку `spawn_batch_begin` в `skills/critic/SKILL.md`, повторный запуск первой части проверки К3.3 краснеет |

## Граница

- Ответственность: тексты скиллов потока, живых справочников и явные ревизии
  восьми закрытых спек.
- Разрешённые связи: пишет `skills/orchestrator/SKILL.md`,
  `skills/ship/SKILL.md`, `skills/ship/references/review-panel.md`,
  `skills/critic/SKILL.md`, `skills/onto-doc/SKILL.md`,
  `skills/onto-doc/references/ontodoc-run.md`, `docs/reference/harnesses.md`,
  восемь названных спек в `docs/plans/`, `docs/plans/README.md`,
  `tests/test_kb_flow.py`, `tests/test_review_roles.py`,
  `tests/test_skill_orchestrator.py`, `tests/test_skill_ship.py`,
  `tests/test_canon_sync.py` и свои evidence.
- Общие части: канон `docs/decisions/ontoship-core.md` (не правится),
  форма чистых ссылок `docs/plans/README.md`, поле `unit: done` закрытых спек.
- Интерфейсные поверхности: нет

## Что не входит

- Файлы `skills/init/SKILL.md`, `skills/deliver/SKILL.md`,
  `docs/ops/upgrade.md`, `tests/test_skill_init.py` и
  `tests/test_skill_deliver.py` (тикет 02).
- Исходники плагина и `plugins/dsh-ontoship/README.md` (тикет 01).
- Исторические тикеты и evidence в `tickets/` прошлых юнитов и нормы про
  пачки находок доработки, приёмки или панели.
