# 02 — доставка и бриф init движка: ровно два инструмента плагина и перезагрузка

Блокеры: нет

**Спека:** [docs/plans/spawn-fresh-layout.md](../../docs/plans/spawn-fresh-layout.md)

**Зачем:** обновление потребителя идёт шагом движка (`install.sh` и бриф
`init`), а не через шаг 8 свежей раскатки `deliver`. Старый плагин в памяти
процесса тоже содержит `spawn_role` и `roles_check`, поэтому проверка только
наличия этих двух имён пропустит старый плагин, а последующий спавн без пачки
упадёт. Тикет требует ровный набор из двух инструментов плагина и перезагрузку
до `roles_check` во всех четырёх местах проверки.

## Что сделать

1. Сначала добавьте в `tests/test_skill_init.py` тест
   `test_init_requires_exact_plugin_tools_and_reload`, а в
   `tests/test_skill_deliver.py` тест
   `test_deliver_requires_two_tools_and_plugin_reload` и обновите старые
   ожидания списков инструментов в этих двух файлах. В docstring новых
   тестов укажите маркер `spec: docs/plans/spawn-fresh-layout.md#Г5`.
   Обновите `upgrade/engine/supply_test.go`. Запишите красные прогоны на
   старом коде в `tickets/spawn-fresh-layout/02-evidence/base-red.log`
   (тесты падают на базовом коммите).
2. В `skills/init/SKILL.md` в шаге 0 «Проверьте харнесс и плагин» перепишите
   проверку плагина раскладок:
   - проверка идёт до вызова `roles_check`: из инструментов плагина в сессии
     должны быть ровно два — `spawn_role` и `roles_check`, других
     инструментов этого плагина быть не должно. Литералы снятых имён в тексте
     не пишите — требование формулируется как ровное множество из двух;
   - если набор другой — стоп с причиной «плагин старой версии, не
     перезагружен или не установлен в профиль» до любых записей и до
     `roles_check`;
   - восстановление: назвать активный профиль и поставить бандл плагина
     каналом `dsh plugin --profile <профиль> add <каталог бандла>`; если CLI
     `dsh` нет в `PATH` (хост DSH запущен из исходников) — выполнить из
     каталога чекаута DSH команду
     `node --import tsx/esm <чекаут DSH>/apps/cli/src/bin.ts plugin --profile <профиль> add <каталог бандла>`;
     затем перезагрузить плагин в профиле хоста или перезапустить процесс DSH
     (профиль хоста) и повторить проверку набора инструментов и `roles_check`
     только после перезагрузки.
3. В `skills/deliver/SKILL.md`:
   - шаг 8 «Плагин и покрытие ролей»: требовать ровно `spawn_role` и
     `roles_check` без других инструментов плагина (без литералов снятых
     имён), до вызова `roles_check`; записать обязательную перезагрузку
     плагина в профиле или профиля хоста после доставки нового кода плагина
     и до `roles_check` и ту же команду установки через
     `node --import tsx/esm` на случай отсутствия `dsh` в `PATH`;
   - шаг 6 «Обновление движком»: записать, что при выполнении брифа `init`
     движка сессия проверяет ровно тот же набор двух инструментов плагина;
     при старом наборе доставляет бандл плагина в профиль, перезапускает
     процесс DSH (профиль хоста) и продолжает обновление в новом процессе
     командой `upgrade apply --consumer <путь> --resume` (до `roles_check`
     после перезагрузки). Норма перезагрузки до `roles_check` должна
     присутствовать явной фразой со словом «перезагруз».
4. В `upgrade/engine/supply.go` перепишите пункт 1 константы `initBrief`
   (пункты 2–4, блок `roles_check` в пункте 2 и финальную строку `--resume`
   не ломайте). Задайте ровно такой текст пункта 1 (одной строкой или с
   переносами, тест сравнивает без переносов через нормализацию пробелов):
   `1) Плагин раскладок: из инструментов плагина в сессии есть только spawn_role и roles_check, других инструментов плагина нет. Нет их или есть другие инструменты плагина — стоп: плагин старой версии, не перезагружен или не установлен в профиль <профиль>. Поставь бандл плагина в профиль и перезагрузи плагин в профиле или перезапусти процесс DSH, затем повтори проверку до roles_check и продолжи upgrade apply --consumer <путь> --resume.`
   В пункте 2 старый текст вызова `roles_check` оставьте, но проверка
   `roles_check` выполняется только после проверки набора из пункта 1. В
   `upgrade/engine/supply_test.go` проверьте наличие в брифе строки
   `из инструментов плагина в сессии есть только spawn_role и roles_check`,
   строки `перезагруз`, фразы `Покрытие ролей`, `раскладка не настроена`,
   `создать раскладку в панели` и отсутствие старого фрагмента
   `и roles_check. Нет хотя бы одного` (этот фрагмент не содержит подстроки
   `spawn_batch`). В обоих файлах `supply.go` и `supply_test.go` не должно
   быть подстроки `spawn_batch` (проверяется К2.4).
5. В `docs/ops/upgrade.md` уберите `spawn_batch_begin` и `spawn_batch_end`
   из списка проверяемых инструментов (остаются `spawn_role` и `roles_check`)
   и добавьте явную норму: после доставки нового кода плагина в профиль
   хоста и до вызова `roles_check` выполняется перезагрузка плагина в
   профиле или перезапуск процесса DSH (профиль хоста). Проверьте, что в
   файле не осталось других инструкций про пачки спавна, а слово «перезагруз»
   встречается не меньше одного раза.

## Демо-путь

1. Показать `base-red.log` с красными прогонами новых тестов на базе.
2. Прогнать `pytest tests/test_skill_init.py tests/test_skill_deliver.py` и
   `go test ./...` в `upgrade/engine/` — всё зелёное с кодом 0.
3. Показать текст `initBrief` и шага 0 `init`: набор из двух инструментов и
   перезагрузка до `roles_check` видны прямо в тексте.

## Критерии приёмки

| ID | проверяет | вид | артефакт | проверка | ожидание |
|---|---|---|---|---|---|
| К2.1 | Г5 | `spec` | `tickets/spawn-fresh-layout/02-evidence/g5-init-skill.log` | `pytest tests/test_skill_init.py::test_init_requires_exact_plugin_tools_and_reload` | Тест падает на базовом коммите. После правки `skills/init/SKILL.md` требует ровно два инструмента плагина `spawn_role` и `roles_check` до `roles_check`, называет причину старого или неперезагруженного плагина, доставку через `dsh plugin` и через `node --import tsx/esm` при отсутствии `dsh` в `PATH` и перезагрузку плагина или профиля до `roles_check` |
| К2.2 | Г5 | `spec` | `tickets/spawn-fresh-layout/02-evidence/g5-deliver-skill.log` | `pytest tests/test_skill_deliver.py::test_deliver_requires_two_tools_and_plugin_reload` | Тест падает на базовом коммите. После правки `skills/deliver/SKILL.md` в шагах 6 и 8 требует ровно два инструмента плагина, перезагрузку до `roles_check`, установку через `node --import tsx/esm` без `dsh` в `PATH` и продолжение `upgrade apply --consumer <путь> --resume` после перезапуска процесса |
| К2.3 | Г5 | `spec` | `tickets/spawn-fresh-layout/02-evidence/g5-supply-brief.log` | `run bash -c 'cd upgrade/engine && go test ./...'` | Проверка падает на базовом коммите. После правки `go test` завершается кодом 0: `supply_test.go` подтверждает в `initBrief` строку `из инструментов плагина в сессии есть только spawn_role и roles_check`, требование перезагрузки до `roles_check`, продолжение через `--resume` и отсутствие старого фрагмента `и roles_check. Нет хотя бы одного` |
| К2.4 | Г5 | `spec` | `tickets/spawn-fresh-layout/02-evidence/g5-delivery-greps.log` | `run bash -c '! grep -rn -e spawn_batch_begin -e spawn_batch_end skills/init/SKILL.md skills/deliver/SKILL.md docs/ops/upgrade.md && test $(grep -c перезагруз skills/deliver/SKILL.md) -ge 1 && test $(grep -c перезагруз docs/ops/upgrade.md) -ge 1 && ! grep -l spawn_batch upgrade/engine/supply.go upgrade/engine/supply_test.go'` | Проверка падает на базовом коммите. После правки снятые имена инструментов не встречаются в `init`, `deliver` и `docs/ops/upgrade.md`, подстрока `spawn_batch` отсутствует в `supply.go` и `supply_test.go`, а слово «перезагруз» есть в `deliver` и `docs/ops/upgrade.md` |

## Граница

- Ответственность: проверка набора инструментов плагина и перезагрузки при
  поставке и обновлении в скиллах поставки и в брифе движка.
- Разрешённые связи: пишет только `skills/init/SKILL.md`,
  `skills/deliver/SKILL.md`, `docs/ops/upgrade.md`,
  `upgrade/engine/supply.go`, `upgrade/engine/supply_test.go`,
  `tests/test_skill_init.py`, `tests/test_skill_deliver.py` и свои evidence
  в `tickets/spawn-fresh-layout/02-evidence/`.
- Общие части: имена инструментов `spawn_role` и `roles_check`, флаги движка
  `--consumer` и `--resume`, команда CLI `plugin --profile ... add`.
- Интерфейсные поверхности: нет

## Что не входит

- Исходники и тесты плагина `plugins/dsh-ontoship/` (тикет 01).
- Скиллы `orchestrator`, `ship`, `critic`, `onto-doc`, `harnesses.md` и
  ревизии закрытых спек (тикет 03).
- Пакет перехода и запись в `upgrade/ledger.yaml` (тикет 04).
