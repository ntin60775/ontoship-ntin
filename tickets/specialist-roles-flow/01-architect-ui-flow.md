# 01 — архитектор, UI-тестер и выпуск

Блокеры: нет.

**Спека:** [docs/plans/specialist-roles-flow.md](../../docs/plans/specialist-roles-flow.md)

**Зачем:** в потоке нет владельца границ и ручного UI-прохода. Спека
вводит роль архитектора, роль UI-тестера, обязательные разделы границ и
UI-сценарий, выравнивает порядок оркестратора по канону и выпускает
MAJOR с пакетом перехода. Живые пробы ролей идут отдельным тикетом 02.

## Что сделать

1. `skills/grilling/SKILL.md`: требуйте в «Рамках» вложенные разделы
   «Архитектурные границы» (группы изменений, владельцы, разрешённые
   связи, общие части) и «Интерфейсные поверхности» (список или явное
   отсутствие). Публичная граница — публичный API и внешние контракты.
   Архитектор решает технические споры внутри утверждённых границ; новую
   публичную границу, исключение и смену инварианта утверждает оператор.
2. `skills/to-tickets/SKILL.md`: каждый тикет получает раздел «Граница»
   с ответственностью, разрешёнными связями, общими частями и
   интерфейсными поверхностями. «Граница» уточняет рамки тикета. Новая
   ответственность вне границы получает блокирующий тикет на разбиение
   до фичевого. UI-сценарий создаётся только для тикета с непустыми
   интерфейсными поверхностями; формат — разделы «Окружение», «Пункты»
   (колонки «Пункт», «Шаги», «Ожидание», «Недопустимо») и «Принятые
   расхождения». Сценарий не входит в таблицу критериев.
3. `skills/to-tickets/validate_criteria.py`: требуйте разделы
   «Архитектурные границы» и «Интерфейсные поверхности» в спеке и раздел
   «Граница» в тикете. Требуйте `NN-ui-scenario.md` при непустых
   интерфейсных поверхностях и не требуйте при значении «нет». Исключите
   `NN-ui-scenario.md` из перебора тикетов, чтобы одинаковый номер не давал
   дубль. Сохраните нынешние шесть полей, вид и формы проверок.
4. `skills/orchestrator/SKILL.md` и `skills/ship/SKILL.md`: проверяйте
   маршрут `architect` при старте юнита и прохода, маршрут `ui-tester`
   только при наличии UI-сценария. Архитектора вызывайте при споре,
   сомнении ревью и выходе правки за границу; передавайте тикет, диапазон
   diff и исходные границы. UI-тестера запускайте после базового прогона
   тестов и до панели. Без протокола UI-прохода UI-тикет не принимается.
   Дефект UI-прохода входит в источник «проверки оркестратора» и считается
   красным гейтом. Сверяйте журнал вызовов UI-тестера по
   `$DSH_HOME/ontoship/routes.log` и журналу сессии. Проверки dev/prod и
   механические гейты идут после панели. В оркестраторе выровняйте схему и
   порядок по канону; правка после панели, меняющая пункт UI-сценария,
   запускает перепроверку пункта до merge.
5. Создайте бандл-справочник `skills/ship/references/flow-roles.md` и
   KB-зеркало `docs/reference/flow-roles.md`: контракты ролей `architect`
   и `ui-tester`, вход, выход, остановки, границы полномочий, термин
   «протокол UI-прохода», различие роли метода и архитектора проекта.
   Обновите `docs/reference/review-roles.md`, `docs/reference/testing.md`,
   `skills/init/SKILL.md` (уточнение проверки ролей без новых списков),
   канон `docs/decisions/ontoship-core.md` и методную секцию
   `skills/ship/references/method-phases.md`.
6. Ревизуйте закрытые спеки: `docs/plans/orchestrator-role.md` (схема в
   «Цели», абзац Г4, ожидаемый набор ролей), `docs/plans/delegation-roles.md`
   (рабочие роли и роли потока), `docs/plans/orchestrator-rework-sessions.md`
   (UI-проход в источнике «проверки оркестратора» и красный гейт в
   счётчике). Решения 16, 19, 20 спеки разрешают ревизию. Историю не
   пишите, действующий текст перезаписывайте.
7. Пакет `upgrade/packages/specialist-roles-flow/` с `kind: migrate`:
   шаг `check` находит активные юниты потребителя без разделов
   «Архитектурные границы» или «Интерфейсные поверхности», тикеты без
   «Границы» и интерфейсные тикеты без `NN-ui-scenario.md`, печатает пути
   и выходит с кодом 1. Закрытые юниты не проверяет. Спеки, тикеты и
   сценарии не переписывает. Сообщение называет ручные правки, коммит и
   порядок `apply --resume`; после коммита `--abort` не откатывает.
   Добавьте запись MAJOR `v5.0.0` с
   `packages: [specialist-roles-flow]` в `upgrade/ledger.yaml`; коммит
   записи идёт после всех правок `skills/**` и пакета. Юнит тег не ставит.
8. Тесты: `tests/test_skill_grilling.py`,
   `tests/test_ticket_criteria.py`, `tests/test_skill_ship.py`,
   `tests/test_skill_orchestrator.py`, `tests/test_flow_roles.py`,
   `tests/test_canon_sync.py`, `tests/test_upgrade_specialist_roles_flow.py`.
   Новые тесты несут маркеры `spec: docs/plans/specialist-roles-flow.md#Г<n>`.
   Проведите полный `python3 -m pytest` после записи и теста пакета,
   `gitmark.py index`, `gitmark.py lint --strict`, `go test ./...` в
   `upgrade/engine/`, сборку и запуск гейта до тега. Зелёный гейт после тега входит в закрытие юнита.

## Граница

- Ответственность: формат спеки, тикета и UI-сценария; роли архитектора и
  UI-тестера; порядок оркестратора; контракт доработок; справочники;
  выпуск MAJOR с пакетом перехода.
- Разрешённые связи: только файлы из «Рамок» и «Состава работ» спеки.
  Скиллы читают формат спеки и тикета по контракту; KB ссылается на
  скиллы; пакет только фиксирует изменения поставляемой поверхности.
- Общие части: имена разделов «Архитектурные границы», «Интерфейсные
  поверхности» и «Граница»; имена ролей `architect` и `ui-tester`; пути
  `NN-ui-scenario.md`, `NN-evidence/ui-pass.md`,
  `NN-evidence/architect-decision.md`; id пакета `specialist-roles-flow`.
- Интерфейсные поверхности: нет. Продукт юнита — метод и скиллы;
  служебная страница пробы относится к тикету 02.

## Демо-путь

1. Запустите `validate_criteria.py --check` на фикстуре: без разделов
   границ и UI-сценария проверка красная; с новыми разделами зелёная.
2. Вызовите `roles_check`: активная раскладка показывает роли `architect`
   и `ui-tester` с маршрутами; `gaps: none`.
3. Запустите контрактные тесты ship и оркестратора: спор вызывает
   архитектора, UI-тикет без протокола не принимается.
4. Запустите пакет на временном потребителе со старым активным юнитом:
   код 1 и путь; после ручной правки и коммита `apply --resume` проходит.
5. Полный `python3 -m pytest` зелёный; гейт выпуска до тега даёт код 2 и
   причину «тега v5.0.0 нет в git».

## Критерии приёмки

| ID | проверяет | вид | артефакт | проверка | ожидание |
|---|---|---|---|---|---|
| К1.1 | Г1 | `spec` | `tickets/specialist-roles-flow/01-evidence/g1-grilling.log` | `pytest tests/test_skill_grilling.py::test_grilling_requires_boundary_and_interface_sections` | Тест падает на базовом коммите: в скилле нет требований разделов. После правки скилл требует оба раздела «Рамок», их состав и фиксирование отсутствия поверхностей; в логе команда, код 0 и вывод |
| К1.2 | Г1, Г2, Г4 | `spec` | `tickets/specialist-roles-flow/01-evidence/g1-g2-g4-validator.log` | `pytest tests/test_ticket_criteria.py::test_boundary_sections_and_ui_scenario` | Тест падает на базовом коммите: валидатор не требует разделов и сценария. После правки валидатор контролирует границы спеки и тикета, требует UI-сценарий при непустых поверхностях, не требует при «нет», исключает `NN-ui-scenario.md` из перебора тикетов, сохраняет шесть полей, вид и формы проверок; в логе команда, код 0 и вывод |
| К1.3 | Г3, Г6 | `spec` | `tickets/specialist-roles-flow/01-evidence/g3-g6-ship.log` | `pytest tests/test_skill_ship.py::test_architect_contract` | Тест падает на базовом коммите: в `ship` нет вызова архитектора и проверки маршрута. После правки `ship` проверяет маршрут `architect` на старте, вызывает роль при споре, сомнении ревью и выходе за границу, передаёт тикет, diff и границы, останавливается без маршрута, границы или решения; на обычном тикете вызова нет |
| К1.4 | Г3, Г6 | `spec` | `tickets/specialist-roles-flow/01-evidence/g3-g6-orchestrator.log` | `pytest tests/test_skill_orchestrator.py::test_architect_contract` | Тест падает на базовом коммите: оркестратор не знает роль архитектора. После правки оркестратор проверяет маршрут на старте юнита, вызывает архитектора по тем же условиям и останавливается без маршрута, границы или решения |
| К1.5 | Г5, Г6 | `spec` | `tickets/specialist-roles-flow/01-evidence/g5-g6-ship-ui.log` | `pytest tests/test_skill_ship.py::test_ui_tester_contract` | Тест падает на базовом коммите: в `ship` нет UI-прохода. После правки `ship` запускает `ui-tester` при наличии сценария до панели, требует протокол UI-прохода, проверяет маршрут, сверяет журнал вызовов, останавливает UI-тикет без протокола, перепроверяет затронутый пункт после панели; без сценария проход не создаётся |
| К1.6 | Г5, Г6, Г7 | `spec` | `tickets/specialist-roles-flow/01-evidence/g5-g6-g7-orchestrator-ui-order.log` | `pytest tests/test_skill_orchestrator.py::test_ui_tester_and_order_contract` | Тест падает на базовом коммите: оркестратор не знает UI-роль и ставит проверки и гейты до панели. После правки UI-тикет без протокола не принимается, дефект входит в источник «проверки оркестратора» и считается красным гейтом, панель идёт до проверок dev/prod и гейтов, правка после панели запускает перепроверку пункта |
| К1.7 | Г6, Г7 | `spec` | `tickets/specialist-roles-flow/01-evidence/g6-g7-flow-roles.log` | `pytest tests/test_flow_roles.py::test_role_reference_and_init_check` | Тест падает на базовом коммите: файлов справочника ролей нет, init проверяет все роли метода. После правки бандл и KB-зеркало описывают роли, их входы, выходы и остановки; init проверяет роли ядра и паков, а роли потока проверяют оркестратор и ship |
| К1.8 | Г7 | `spec` | `tickets/specialist-roles-flow/01-evidence/g7-canon-sync.log` | `pytest tests/test_canon_sync.py::test_specialist_roles_carriers` | Тест падает на базовом коммите: носители не знают ролей и порядка. После правки канон, методная секция, grilling, to-tickets, ship, orchestrator, init, справочники ролей и доказательств и закрытые спеки описывают один порядок; ревизия `orchestrator-role.md`, `delegation-roles.md` и `orchestrator-rework-sessions.md` на месте |
| К1.9 | Г6 | `invariant` | `tickets/specialist-roles-flow/01-evidence/g6-role-lists.log` | `probe tickets/specialist-roles-flow/01-evidence/g6-role-lists.log` | Паритет `CORE_ROLES` и `PANEL_ROLES` зелёный на базе и падает на мутационной пробе: новая роль или пропавшая роль краснит паритет. После правки списки не изменились. В логе оба прогона и вывод |
| К1.10 | Г7, Г8 | `invariant` | `tickets/specialist-roles-flow/01-evidence/g7-full-pytest.log` | `probe tickets/specialist-roles-flow/01-evidence/g7-full-pytest.log` | Полный `python3 -m pytest` зелёный на базе и падает на мутационной пробе: удаление требования раздела или протокола краснит набор. После правок полный набор зелёный и прогнан после записи и теста пакета. В логе команды, коды и итоговые строки; `gitmark.py lint --strict` даёт «✓ чисто» |
| К1.11 | Г8 | `spec` | `tickets/specialist-roles-flow/01-evidence/g8-package.log` | `pytest tests/test_upgrade_specialist_roles_flow.py::test_package_transition` | Тест падает на базовом коммите: пакета нет. После правки пакет находит старый активный юнит, тикет без границы и интерфейсный тикет без сценария, печатает пути и даёт код 1; новый юнит даёт 0; закрытый юнит не проверяется; спеки, тикеты и сценарии не изменены |
| К1.12 | Г8 | `spec` | `tickets/specialist-roles-flow/01-evidence/g8-apply-resume.log` | `pytest tests/test_upgrade_specialist_roles_flow.py::test_apply_stops_and_resumes` | Тест падает на базовом коммите: полного прогона движка с пакетом нет. После правки `upgrade apply` на временном потребителе останавливается после поставки, ручная правка без коммита отвергается `--resume`, после коммита `--resume` проходит, `--abort` после коммита не откатывает; сообщение называет порядок |
| К1.13 | Г8 | `spec` | `tickets/specialist-roles-flow/01-evidence/g8-release-gate.log` | `probe tickets/specialist-roles-flow/01-evidence/g8-release-gate.log` | Критерий падает на базовом коммите по отсутствию записи `v5.0.0`; гейт до записи зелёный, красный индикатор — отсутствие записи. После правок `upgrade/ledger.yaml` несёт MAJOR `v5.0.0` с `packages: [specialist-roles-flow]`, `go test ./...` в `upgrade/engine/` зелёный, собранный бинарь до тега даёт код 2 и причину «тега v5.0.0 нет в git» |

## Что не входит

- Живые пробы ролей (тикет 02).
- Git-тег и push: тег ставит `release` по команде оператора после слияния.
- Поставка в проекты парка и правка живого файла раскладок потребителей.
- Автоматическая перепись активных тикетов потребителей пакетом.

## Ревью-панель

Панель и её маршруты назначит активная раскладка на момент прохода.
Перед запуском проверьте `roles_check`; протокол панели и строка `Панель:`
пишутся в файл тикета. Роль без маршрута — остановка прохода.

Панель: reviewer-spec → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-tests → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-code → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-kb → minimax-high (minimax-deepseek/DeepSeek-Flash), high.

### Агрегат панели (один прогон)

Названных пропусков нет: области всех четырёх ролей непустые, рассрочки не было.

- P1 — `upgrade/packages/specialist-roles-flow/apply.sh:88` — шаблон `^[0-9]+-.*\.md$` захватывает записи гейтов `00-*.md` и даёт ложный код 1 на активном юните (reviewer-code, reviewer-spec).
- P1 — `skills/init/SKILL.md:179` — фраза «каждую роль метода» противоречит следующему абзацу об исключении ролей потока (reviewer-kb).
- P1 — `docs/reference/review-roles.md:86` — «каждая роль метода — ядро и роли установленных паков» смешивает роли потока с ядром и паками (reviewer-kb).
- P1 — `skills/orchestrator/SKILL.md:118` — перечень работ оркестратора ставит проверки и гейты раньше панели (reviewer-kb).
- P2 — `upgrade/packages/specialist-roles-flow/apply.sh:64` — поиск поля «Интерфейсные поверхности» подстрокой без флага регистра расходится с валидатором (reviewer-code).
- P2 — `upgrade/packages/specialist-roles-flow/apply.sh:76` — нечитаемый файл плана молча пропускается как неактивный (reviewer-code).
- P2 — `upgrade/packages/specialist-roles-flow/apply.sh:100` — приведение регистра `${surfaces,,}` зависит от локали (reviewer-code).
- P2 — `docs/plans/orchestrator-role.md:35` — абзац «Цели» хранит прежний порядок проверок и панели (reviewer-kb).
- P2 — `docs/plans/orchestrator-role.md:293` — ожидаемый набор ролей в «Ограничениях» не называет `architect` (reviewer-kb).
- P2 — `skills/ship/SKILL.md:54` — вход архитектора не называет вопрос/находку ревью и путь worktree (решение 12) (reviewer-kb).
- P2 — `skills/orchestrator/SKILL.md:162` — вход архитектора не называет вопрос/находку ревью и путь worktree (решение 12) (reviewer-kb).
- P2 — `tests/test_upgrade_specialist_roles_flow.py:141` — фикстура активного тикета без `00-*` не ловит дефект масок (reviewer-spec).
- P2 — `tests/test_upgrade_specialist_roles_flow.py:198` — повторный прогон по исправленному потребителю не сверяет неизменность UI-сценария (reviewer-tests).
- P2 — `tickets/specialist-roles-flow/01-architect-ui-flow.md:132` — нет записи о разборе расхождений ожидание/факт (reviewer-tests); закрывает оркестратор.
- P3 — `skills/to-tickets/validate_criteria.py:76` — `_section` принимает заголовок с хвостом, пакет требует точный (reviewer-code).
- P3 — `tests/test_skill_orchestrator.py:1887` — проверка фразы маршрута не привязана к разделу INIT (reviewer-tests).
- P3 — `tests/test_ticket_criteria.py:673` — docstring обещает проверку шести полей, вида и форм, тест её не делает (reviewer-tests).
- P3 — `docs/plans/orchestrator-role.md:364` — решение 4 в исторической таблице решений хранит прежний порядок (reviewer-kb).
- P3 — `docs/plans/orchestrator-role.md:374` — решение 14 в исторической таблице решений без `architect` (reviewer-kb).
- P3 — `docs/reference/README.md:6`, `docs/plans/delegation-roles.md:7`, `docs/plans/orchestrator-rework-sessions.md:7` — поле `updated` не обновлено (reviewer-kb).
- P3 — `tickets/specialist-roles-flow/01-evidence/g6-role-lists.log:52` — лог не показывает пустой дифф `roles.py` (reviewer-tests); закрывает оркестратор.
