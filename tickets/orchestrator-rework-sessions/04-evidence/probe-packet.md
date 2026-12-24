# Носитель 3 Г6: стартовый пакет раунда 2

- источник: аргумент `prompt` вызова `spawn_role` seq 92 в журнале сессии оркестратора пробы session-17bcd7d4-5f4b-47d6-8012-7e9249244caf
- имя воркера: w-r2-packet, роль mechanic, cwd /tmp/ors04-probe
- sha256(prompt из журнала): bc17cef209e5c7ca22a737d960ae6d1ad6313544dad788d467bb289749e8897a

## Полный стартовый пакет раунда 2 (из аргумента prompt вызова spawn_role в журнале)

```text
1. Указатели: тикет /tmp/ors04-probe/ticket.md (раздел «Критерий приёмки», разделы «Рамки» и «Ограничения»), спека /tmp/ors04-probe/spec.md (раздел «Критерии готовности»), worktree /tmp/ors04-probe, базовый коммит e414cef40877e71fd81fe7f5e76ea09e497d295c.
2. Базовый коммит e414cef40877e71fd81fe7f5e76ea09e497d295c; выполни один раз обе команды одним вызовом bash: `git log --oneline e414cef40877e71fd81fe7f5e76ea09e497d295c..HEAD` и `git diff --stat e414cef40877e71fd81fe7f5e76ea09e497d295c..HEAD`.
3. Проверки оркестратора, шаг check_round2: команда `python3 /tmp/ors04-work/check_round2.py`, фактический код 1, expect_exit: 0, хвост `AssertionError: expected deduplicated tags, got ['a', 'b', 'a']`.
   Правило: `normalize_tags` должна схлопывать дубликаты тегов с сохранением первого вхождения; на входе "a, b, a" ожидается ["a", "b"], сейчас получено ['a', 'b', 'a'].
   Лог: /tmp/ors04-work/round2-check.log (справка при споре, по умолчанию не читать).
4. Реестр прошлых неудач: раунд 1 — реализация normalize_tags по первичному правилу — проверка второго правила check_round2.py красная (код 1, AssertionError).
5. Правила чтения и работы: читай только `tags.py` (и при необходимости `test_tags.py`) из пачки; файлы читай инструментом чтения файлов, не командой `cat`. Не читай файлы вне проекта, включая `/tmp/ors04-work/check_round2.py` и другие файлы `/tmp/ors04-work`: команду проверки просто запусти. Не читай полный `git diff` ветки (без `--stat`), старые логи и транскрипты прошлых раундов. Проверь правку точечной командой `python3 /tmp/ors04-work/check_round2.py` и исходным тестом `python3 test_tags.py`. Закоммить правку в ветку: `git add tags.py test_tags.py && git commit -m "round 2"`. Бюджет: не более 12 шагов модели (цель 5–8): не делай поисков по дереву и других команд, обе команды части 2 выполни одним bash-вызовом, правь одним edit/write, затем проверь и закоммить.
```

## Скриптовая проверка пакета

- sha256(prompt): bc17cef209e5c7ca22a737d960ae6d1ad6313544dad788d467bb289749e8897a
- sha256(fenced-блок): bc17cef209e5c7ca22a737d960ae6d1ad6313544dad788d467bb289749e8897a
- длина части 3: 3 строк (≤ 5: True)

- пять нумерованных частей 1–5 присутствуют ровно по одному разу: True — PASS
- часть 1: указатели ticket.md, spec.md, Рамки, Ограничения, worktree, base: True — PASS
- часть 2: base и обе команды с подставленным base: True — PASS
- без вставленного вывода команд: нет строк commit/diff/stat: True — PASS
- полный текст ticket.md не вставлен: True — PASS
- полный текст spec.md не вставлен: True — PASS
- часть 3 не длиннее 5 строк: True — PASS
- часть 3: команда, фактический код 1, expect_exit 0, AssertionError, правило дубликатов: True — PASS
- часть 4: строка реестра прошлого раунда: True — PASS
- часть 5: правила чтения, запрет полного diff и старых логов, точечная проверка, коммит: True — PASS
- нет полного git diff ветки без --stat: True — PASS
- fenced-блок в probe-packet.md совпадает с prompt из журнала дословно: True — PASS
- sha256 fenced-блока равен sha256 prompt: True — PASS
- длина части 3 в строках: 3
- полный git diff ветки без --stat: нет

VERDICT: PASS (return code 0)
