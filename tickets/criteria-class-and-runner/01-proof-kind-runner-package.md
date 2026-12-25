# 01 — вид доказательства, форма run и пакет перехода

Статус: влит 2026-12-25

Блокеры: нет.

**Спека:** [docs/plans/criteria-class-and-runner.md](../../docs/plans/criteria-class-and-runner.md)

**Зачем:** валидатор критериев принимает только формы `pytest` и `probe`.
Он не требует вид доказательства и не различает новое поведение,
инвариант и укрепление. Норма нарезки, ревью и канона сводит проверку к
красноте на базе. Тикет даёт явный вид доказательства, форму проектной
команды, сторожевые тесты и выпуск MAJOR с пакетом перехода.

## Что сделать

1. В `skills/to-tickets/validate_criteria.py`:
   - таблица «Критерии приёмки» имеет шесть полей: `ID`, `проверяет`,
     `вид`, `артефакт`, `проверка`, `ожидание`; строки из пяти полей дают
     нарушение категории «форма»;
   - поле `вид` принимает `spec`, `invariant`, `target`, `strengthen`;
     пустой или неизвестный вид даёт категорию «вид»;
   - для `spec` и `target` ожидание содержит `падает на базовом коммите`;
     для `invariant` — `зелёный на базе` и `падает на мутационной пробе`;
     для `strengthen` — `зелёный регресс` и `падает на мутации ожидания`;
     сверка идёт без учёта регистра и переносов строк; отсутствие фразы
     даёт категорию «вид»; критерий `invariant` без мутационной пробы
     отвергается;
   - поле `проверка` принимает `pytest <путь>::<тест>`, `probe <путь>` и
     `run <команда>`; `run` требует непустую команду; валидатор не
     исполняет команду и не разрешает её путь; на `--closure` для `run`
     проверяется только артефакт, отсутствующий тест-узел не даёт
     категорию «тест-ид»; `run` без команды даёт категорию «форма».
   - Сохраните маркеры `spec:`, `invariant:`, `target:` в docstring файла;
     новые тесты несут маркеры `spec: docs/plans/criteria-class-and-runner.md#Г<n>`.
2. В `tests/test_ticket_criteria.py`:
   - переведите фикстуры на шесть полей с видом и фразами ожидания;
   - замените негативную мутацию формы на `run` без команды;
   - добавьте `test_run_form_in_check_and_closure` для Г1: `run` на
     `--check` без нарушений; `--closure` с непустым артефактом; пустой
     артефакт даёт «закрытие»; отсутствующий тест-узел не даёт «тест-ид»;
   - добавьте `test_proof_kind_and_expectation_consistency` для Г2:
     четыре вида, пустой и неизвестный вид, рассогласование ожидания,
     другой регистр, перенос строки, `invariant` без мутационной пробы,
     старый пятипольный формат даёт «форма»;
   - сохраните красные прогоны новых тестов на базе и зелёные после правок
     в `tickets/criteria-class-and-runner/01-evidence/`.
3. В `skills/to-tickets/SKILL.md`:
   - в описании замените фразу о критериях, падающих на базовом коммите, на
     «критериями с проверкой на базе и мутациями по виду»;
   - в разделе о критерии как записи назовите шесть полей, значения вида,
     формы `pytest`, `probe`, `run` и требования к ожиданию по виду;
   - опишите `strengthen` как вид доказательства, а не цель теста; назовите
     критерий нового поведения видом `spec`.
4. В `skills/ship/references/review-panel.md` и
   `docs/reference/review-roles.md` замените строку чек-листа
   `reviewer-tests` на фразу: «обещанная краснота на базе показана для
   критериев нового поведения и target-тестов; инвариантные и укрепляющие
   тесты показывают падение на мутационной пробе». Для `strengthen`
   уточните, что мутационная проба — мутация ожидания.
5. В `skills/ship/references/method-phases.md` и каноне
   `docs/decisions/ontoship-core.md` приведите требования видов: `spec` и
   `target` падают на базовом коммите, `invariant` зелёный на базе и падает
   на мутационной пробе, `strengthen` зелёный на базе и падает на мутации
   ожидания. Канон различает вид доказательства критерия и цель теста:
   `spec`, `invariant`, `target` остаются тремя целями теста, а
   `strengthen` — вид доказательства, не цель.
6. В закрытой спеке `docs/plans/formal-convergence.md` замените пять полей
   критерия на шесть, добавьте поле `вид`, формы `run` и проверки
   валидатора. Обновите определение критерия и решение 2. Ревизия разрешена
   решением 8 спеки юнита; историю не пишите.
7. В `tests/test_skill_to_tickets.py::test_criteria_table_shape` обновите
   проверку таблицы критериев: шесть полей, `вид`, форма `run`, требования
   к ожиданию, фраза описания.
   В `tests/test_canon_sync.py` добавьте
   `test_criteria_kind_rule_and_closed_spec`: канон и зеркало несут норму
   видов, `review-panel.md` и `review-roles.md` несут фразу чек-листа,
   `formal-convergence.md` несёт шесть полей, `вид` и `run`.
8. В `tests/test_assertion_diff.py` удалите `BATCH_A`, `BATCH_B`,
   `SELF_UNIT`, `LATER_CLOSED` и `test_batch_a_has_no_chronicle`.
   `test_cleanable_specs_have_no_chronicle` сканирует весь корпус
   `_cleanable_specs(REPO)`, проверяет его непустоту и не сравнивает с
   ручным списком. Закрытые спеки с упоминаниями `LATER_CLOSED` не
   переписывайте.
9. Создайте `upgrade/packages/criteria-class-runner/`:
   - манифест `manifest.yaml` с `id: criteria-class-runner`,
     `kind: migrate`, `applies_when: []`, `on_inapplicable: stop` и шагом
     `check`;
   - `apply.sh check <consumer>` находит активные юниты потребителя
     (`docs/plans/*.md` с `unit: open`), ищет в их тикетах таблицы
     критериев из пяти полей и печатает пути; при находке выходит с кодом
     1; без пятипольных таблиц выходит с кодом 0; закрытые юниты не
     проверяет. Скрипт тикеты не переписывает.
   - добавьте `tests/test_upgrade_criteria_class_runner.py` с
     `test_package_detects_active_old_tickets`: временный потребитель со
     старым активным тикетом даёт код 1 и путь; новый тикет даёт код 0;
     закрытый юнит не проверяется.
10. В `upgrade/ledger.yaml` добавьте одну запись MAJOR `v4.0.0` с
    `packages: [criteria-class-runner]` и непустой причиной. Коммит записи
    ставьте после правок `skills/**` и пакета. Юнит git-тег не ставит.
11. После изменения валидатора переведите таблицу критериев этого тикета
    на шесть полей и поле `вид`. Перезапустите
    `python3 skills/to-tickets/validate_criteria.py --check` с новым
    валидатором; запись `00-obligations.md` должна быть от нового формата.
    Никакого другого активного тикета у потребителей в этой задаче нет.

## Демо-путь

1. Запустить `validate_criteria.py --check` на фикстуре с `run` и видом
   `spec` — нарушения формы нет.
2. Запустить тот же расчёт на критерии `invariant` без мутационной пробы —
   категория «вид».
3. Показать новый текст скиллов, канона и `formal-convergence.md`.
4. Запустить тест пакета: активный старый тикет даёт код 1, новый — код 0.
5. Показать запись `v4.0.0` в реестре и лог `upgrade verify --release` до
   тега с кодом 2 и причиной «тега v4.0.0 нет в git».

## Критерии приёмки

| ID | проверяет | вид | артефакт | проверка | ожидание |
|---|---|---|---|---|---|
| К1.1 | Г1 | `spec` | `tickets/criteria-class-and-runner/01-evidence/g1-run-form.log` | `pytest tests/test_ticket_criteria.py::test_run_form_in_check_and_closure` | Тест падает на базовом коммите. После правки валидатор принимает `run <команда>` на `--check` и `--closure`, пустую команду отвергает категорией «форма», а отсутствующий тест-узел не даёт «тест-ид». В логе есть команда, код и вывод |
| К1.2 | Г2 | `spec` | `tickets/criteria-class-and-runner/01-evidence/g2-kind.log` | `pytest tests/test_ticket_criteria.py::test_proof_kind_and_expectation_consistency` | Тест падает на базовом коммите. После правки валидатор проверяет шесть полей, четыре вида, пустой и неизвестный вид категорией «вид», регистр и перенос строки, отсутствие обязательной фразы, `invariant` без мутационной пробы и старый пятипольный формат |
| К1.3 | Г3 | `spec` | `tickets/criteria-class-and-runner/01-evidence/g3-to-tickets.log` | `pytest tests/test_skill_to_tickets.py::test_criteria_table_shape` | Тест падает на базовом коммите. После правки тест видит шесть полей, `вид`, формы `pytest`, `probe`, `run`, требования к ожиданию по виду и фразу описания «критериями с проверкой на базе и мутациями по виду» |
| К1.4 | Г3 | `spec` | `tickets/criteria-class-and-runner/01-evidence/g3-canon.log` | `pytest tests/test_canon_sync.py::test_criteria_kind_rule_and_closed_spec` | Тест падает на базовом коммите. После правки канон и зеркало несут требования видов, оба носителя чек-листа несут фразу о красноте, `formal-convergence.md` несёт шесть полей, `вид` и `run` |
| К1.5 | Г4 | `spec` | `tickets/criteria-class-and-runner/01-evidence/g4-corpus.log` | `pytest tests/test_assertion_diff.py::test_cleanable_specs_have_no_chronicle` | Тест падает на базовом коммите из-за ручного списка. После правки список юнитов удалён, корпус строится из всех `unit: done` без вытесненных, тест зелёный |
| К1.6 | Г4 | `spec` | `tickets/criteria-class-and-runner/01-evidence/g4-full-pytest.log` | `probe tickets/criteria-class-and-runner/01-evidence/g4-full-pytest.log` | Полный `pytest` падает на базовом коммите. После правок полный `python3 -m pytest` даёт 0 failed, `gitmark.py lint --strict` — «✓ чисто»; в логе есть команды, коды выхода и итоговые строки |
| К1.7 | Г5 | `spec` | `tickets/criteria-class-and-runner/01-evidence/g5-package.log` | `pytest tests/test_upgrade_criteria_class_runner.py::test_package_detects_active_old_tickets` | Тест падает на базовом коммите. После правки пакет находит активный пятипольный тикет, печатает путь и выходит с кодом 1; новый тикет даёт 0; закрытый юнит не проверяется |
| К1.8 | Г5 | `spec` | `tickets/criteria-class-and-runner/01-evidence/g5-release-gate.log` | `probe tickets/criteria-class-and-runner/01-evidence/g5-release-gate.log` | Критерий падает на базовом коммите по отсутствию записи `v4.0.0` в `upgrade/ledger.yaml`. Гейт `upgrade verify --release` на базовом коммите зелёный, потому что записи нет; красный индикатор — отсутствие записи. После правок `upgrade/ledger.yaml` несёт `v4.0.0` с `packages: [criteria-class-runner]`, `go test ./...` в `upgrade/engine/` зелёный, собранный бинарь до тега даёт код 2 и причину «тега v4.0.0 нет в git» |

## Что не входит

- Автоматическая перепись активных тикетов пакетом.
- Перенос закрытых тикетов на новый формат.
- Снятие или изменение трёх целей теста в правиле качества.
- Git-тег и push: тег ставит `release` при закрытии юнита.

## Ревью-панель

Панель: reviewer-spec → cash-plan-high (`qwen-token-plan-deepseek/deepseek-v4.1-flash-1214`), high; reviewer-tests → cash-plan-high (`qwen-token-plan-deepseek/deepseek-v4.1-flash-1214`), high; reviewer-code → cash-plan-high (`qwen-token-plan-deepseek/deepseek-v4.1-flash-1214`), high; reviewer-kb → cash-plan-high (`qwen-token-plan-deepseek/deepseek-v4.1-flash-1214`), high.

Профиль `web`, раскладка `qwen-day` (пачка
`qwen-day@5d27e03b540c#53`, `roles_check` без пробелов). Все четыре роли
стартовали в одном сообщении, пустых областей и пропусков нет. Паков нет:
ролей паков нет. Панель закрыта через `spawn_batch_end`.

Вердикты ролей: `reviewer-spec` — принять с находками (1 P2, 2 P3);
`reviewer-tests` — принять с находками (2 P2, 1 P3); `reviewer-code` —
принять с находками (1 P2); `reviewer-kb` — принять с находками (4 P2, 2 P3).

Агрегат находок (дедуплицирован, P1 нет):

1. P2 (`reviewer-code`): `upgrade/packages/criteria-class-runner/apply.sh:29`
   — CRLF-проверка идёт по `$0`, а не по очищенной строке `line`.
2. P2 (`reviewer-spec`, `reviewer-tests`):
   `tests/test_skill_to_tickets.py:918` — тест не проверяет формы
   `pytest`/`probe` и фразы ожидания по виду.
3. P2 (`reviewer-kb`): `docs/decisions/ontoship-core.md:6` и
   `docs/reference/review-roles.md:6` — `updated` не обновлён.
4. P2 (`reviewer-kb`): `docs/reference/review-roles.md:123` — длинная
   строка чек-листа; P3 (`reviewer-spec`, `reviewer-kb`):
   `skills/ship/references/review-panel.md:93` — та же ширина.
5. P2 (`reviewer-kb`): `docs/plans/formal-convergence.md:161` — не назван
   вид для каждой фразы ожидания.
6. P2 (`reviewer-tests`): `tickets/criteria-class-and-runner/01-proof-kind-runner-package.md:129`
   — нет раздела «Разбор расхождений».
7. P3 (`reviewer-kb`): `docs/plans/formal-convergence.md:171` — оговорка
   артефакта `probe` в evidence потеряна.
8. P3 (`reviewer-tests`): `tests/test_assertion_diff.py:343` — отбор
   корпуса не проверяет полноту и исключение вытесненных.

Триаж: все находки подтверждены и исправлены в коммите `79d8306` тем же
проходом. Доработка внесена воркером `w01-r2-panel`:
переведены проверки пакета на очищенную строку, добавлен CRLF-случай;
дополнены проверки форм и фраз ожидания; обновлены `updated`; строки
чек-листа разбиты; в `formal-convergence` названы виды и возвращена
оговорка артефакта; добавлен раздел «Разбор расхождений» и уточнено
ожидание K1.8; добавлен тест отбора корпуса. Логи
`g3-to-tickets.log`, `g3-canon.log`, `g4-corpus.log`,
`g4-full-pytest.log`, `g5-package.log` и `g5-release-gate.log`
обновлены. Открытых P1/P2 нет; открытых ишью из панели нет.

После доработки: точечные тесты — 288 passed, полный `pytest` — 1290
passed, `gitmark.py lint --strict` — «✓ чисто», `go test -count=1 ./...`
в `upgrade/engine` — ok, `validate_criteria.py --check` — «нарушений нет».
Панель повторно не запускалась.

## Разбор расхождений

- **К1.8 — ожидание и факт.** На базовом коммите `upgrade verify --release`
  зелёный: записи `v4.0.0` в `upgrade/ledger.yaml` нет, и гейт не жалуется
  на отсутствие записи. Красный индикатор критерия — отсутствие записи, а не
  код гейта. Ожидание К1.8 уточнено: критерий падает на базовом коммите по
  отсутствию записи, а гейт на базе зелёный.
- Остальные расхождения — не было.
