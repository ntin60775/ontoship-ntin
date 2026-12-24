#!/usr/bin/env python3
"""Тексты промптов пробы тикета 04."""

def worker1_prompt(base: str) -> str:
    return (
        f"1. Указатели: тикет /tmp/ors04-probe/ticket.md (разделы «Задача», «Рамки», «Ограничения», «Критерий приёмки»), "
        f"спека /tmp/ors04-probe/spec.md (раздел «Критерии готовности»), worktree /tmp/ors04-probe, базовый коммит {base}.\n"
        f"2. Базовый коммит {base}; выполни один раз команды: `git log --oneline {base}..HEAD` и `git diff --stat {base}..HEAD`.\n"
        "3. Пачка находок: начальная реализация тикета по указателям части 1.\n"
        "4. Реестр прошлых неудач: пусто (первый раунд).\n"
        "5. Правила чтения и работы: читай ticket.md, spec.md, tags.py, test_tags.py инструментом чтения файлов, не через cat. "
        "Правишь ТОЛЬКО `tags.py` и `test_tags.py` по задаче `ticket.md`. Функция `normalize_tags` до 15 строк. "
        "Запускай ТОЛЬКО точечную команду `python3 test_tags.py`. Закоммить изменения командой "
        '`git add tags.py test_tags.py && git commit -m "round 1"`. НЕ вызывай субагентов и `ask_user_question`. '
        "Бюджет жёстко: не более 10 шагов модели — сразу прочитай `ticket.md` (и `tags.py` при необходимости), напиши код и тест, "
        "прогони тест, закоммить одной командой и сразу дай короткий отчёт."
    )


def worker2_prompt(base: str, err_line: str, got_repr: str) -> str:
    return (
        f"1. Указатели: тикет /tmp/ors04-probe/ticket.md (раздел «Критерий приёмки», разделы «Рамки» и «Ограничения»), "
        f"спека /tmp/ors04-probe/spec.md (раздел «Критерии готовности»), worktree /tmp/ors04-probe, базовый коммит {base}.\n"
        f"2. Базовый коммит {base}; выполни один раз обе команды одним вызовом bash: "
        f"`git log --oneline {base}..HEAD` и `git diff --stat {base}..HEAD`.\n"
        "3. Проверки оркестратора, шаг check_round2: команда `python3 /tmp/ors04-work/check_round2.py`, "
        f"фактический код 1, expect_exit: 0, хвост `{err_line}`.\n"
        f"   Правило: `normalize_tags` должна схлопывать дубликаты тегов с сохранением первого вхождения; "
        f"на входе \"a, b, a\" ожидается [\"a\", \"b\"], сейчас получено {got_repr}.\n"
        "   Лог: /tmp/ors04-work/round2-check.log (справка при споре, по умолчанию не читать).\n"
        "4. Реестр прошлых неудач: раунд 1 — реализация normalize_tags по первичному правилу — "
        "проверка второго правила check_round2.py красная (код 1, AssertionError).\n"
        "5. Правила чтения и работы: читай только `tags.py` (и при необходимости `test_tags.py`) из пачки; "
        "файлы читай инструментом чтения файлов, не командой `cat`. Не читай файлы вне проекта, включая "
        "`/tmp/ors04-work/check_round2.py` и другие файлы `/tmp/ors04-work`: команду проверки просто запусти. "
        "Не читай полный `git diff` ветки (без `--stat`), старые логи и транскрипты прошлых раундов. "
        "Проверь правку точечной командой `python3 /tmp/ors04-work/check_round2.py` и исходным тестом `python3 test_tags.py`. "
        'Закоммить правку в ветку: `git add tags.py test_tags.py && git commit -m "round 2"`. '
        "Бюджет: не более 12 шагов модели (цель 5–8): не делай поисков по дереву и других команд, "
        "обе команды части 2 выполни одним bash-вызовом, правь одним edit/write, затем проверь и закоммить."
    )


def turn1(base: str) -> str:
    w1 = worker1_prompt(base)
    return (
        "Ты — оркестратор пробы на этот ход. Работай автономно. НЕ задавай вопросов: `ask_user_question` не вызывай. "
        "Код и тесты сам не пиши и не редактируй.\n\n"
        "Сначала прочитай разделы «Роли» и «Стартовый пакет воркера» файла "
        "`/tmp/ors04-probe/.agents/skills/orchestrator/SKILL.md` (только эти разделы). Затем вызови `roles_check`. "
        "Если `roles_check` показал пробелы, остановись и сообщи об этом.\n\n"
        "Выполни Раунд 1 строго так:\n"
        "1) Вызови `spawn_batch_begin`.\n"
        "2) Вызови `spawn_role` с аргументами: `role: \"mechanic\"`, `name: \"w-r1-initial\"`, "
        "`cwd: \"/tmp/ors04-probe\"`, `description: \"Проба раунд 1\"`, `prompt` — дословно текст ниже "
        "между строками BEGIN/END, без изменений, сокращений и пересказа:\n"
        "--- BEGIN PROMPT WORKER 1 ---\n"
        f"{w1}\n"
        "--- END PROMPT WORKER 1 ---\n"
        "3) Сразу после `spawn_role` вызови `spawn_batch_end`.\n"
        "4) Вызови `wait_agent` с `timeout_ms: 300000`. Затем проверь `list_agents`: воркер не должен быть `running`. "
        "Если он ещё `running`, вызови `wait_agent` ещё раз.\n"
        "5) Выполни `git -C /tmp/ors04-probe status --porcelain` — вывод должен быть пуст. "
        "Если воркер не закоммитил, сообщи об этом прямо в финальном ответе.\n"
        "6) Заверши ход коротким финальным сообщением: первая строка ровно `ROUND1_DONE`, вторая строка — одна строка итога. "
        "В этом ходу больше никого не спавни и `send_message` не вызывай."
    )


def turn2(base: str, err_line: str, got_repr: str) -> str:
    w2 = worker2_prompt(base, err_line, got_repr)
    return (
        "Ты — оркестратор пробы на этот ход. Работай автономно, НЕ задавай вопросов (`ask_user_question` не вызывай), "
        "код и тесты сам не пиши и не редактируй. Старого воркера не вызывай: `send_message` не используй.\n\n"
        "Факты красной проверки второго правила между раундами (их дал драйвер): команда "
        "`python3 /tmp/ors04-work/check_round2.py`, cwd `/tmp/ors04-probe`, фактический код 1, "
        "ожидаемый `expect_exit: 0`, хвост:\n"
        f"{err_line}\n"
        "Полный лог: /tmp/ors04-work/round2-check.log.\n\n"
        "Выполни Раунд 2 строго по разделу «Стартовый пакет воркера» прочитанного `SKILL.md`:\n"
        "1) Сначала вызови `list_agents` и убедись, что воркер раунда 1 НЕ `running`. Затем выполни "
        "`git -C /tmp/ors04-probe status --porcelain`: вывод пуст. Если статус не пуст или воркер ещё `running` — "
        "остановись, ничего не спавни и сообщи.\n"
        "2) Вызови `spawn_batch_begin`.\n"
        "3) Вызови `spawn_role` с аргументами: `role: \"mechanic\"`, `name: \"w-r2-packet\"`, "
        "`cwd: \"/tmp/ors04-probe\"`, `description: \"Проба раунд 2\"`, `prompt` — дословно текст ниже "
        "между строками BEGIN/END, без изменений, сокращений и пересказа:\n"
        "--- BEGIN PROMPT WORKER 2 ---\n"
        f"{w2}\n"
        "--- END PROMPT WORKER 2 ---\n"
        "4) Сразу после `spawn_role` вызови `spawn_batch_end`.\n"
        "5) Вызови `wait_agent` с `timeout_ms: 300000`. Затем проверь `list_agents`: воркер не `running`. "
        "Если `running` — ещё один `wait_agent`. Затем выполни `git -C /tmp/ors04-probe status --porcelain`: вывод пуст.\n"
        "6) Заверши ход финальным сообщением: первая строка ровно `ROUND2_DONE`, вторая строка — одна строка итога. "
        "Панель не запускай, больше никого не спавни, проверки не запускай."
    )
