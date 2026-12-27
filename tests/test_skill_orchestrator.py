"""Contract for the orchestrator skill (orchestrator-role tickets 01–02,
orchestrator-supervision Г1–Г6).

The bundle must be discoverable as ``<root>/orchestrator/SKILL.md`` and carry
the entry slice: the application phrase, INIT reading of the unit state, the
summary, the stops of a non-executable step and the expected role set with
its gaps. It also carries the ticket loop: roles and delegation, worktree
isolation, one panel run, auto-acceptance, the report and both diagrams. It
also carries the supervision contract: worker watching, deviations and
corrections, worker restart, stops and tools, the revised closed spec and
the evals fields.

spec: docs/plans/orchestrator-role.md#Г1 — скилл-бандл и команда в ядре
spec: docs/plans/orchestrator-role.md#Г2 — INIT, сводка и готовность
spec: docs/plans/orchestrator-role.md#Г3 — роли, делегирование и изоляция
spec: docs/plans/orchestrator-role.md#Г4 — петля, предел и отчёт
spec: docs/plans/orchestrator-role.md#Г5 — схемы как носитель скилла
spec: docs/plans/orchestrator-supervision.md#Г1 — наблюдение за воркером
spec: docs/plans/orchestrator-supervision.md#Г2 — отклонение и поправка
spec: docs/plans/orchestrator-supervision.md#Г3 — перезапуск воркера
spec: docs/plans/orchestrator-supervision.md#Г4 — стопы и инструменты
spec: docs/plans/orchestrator-supervision.md#Г5 — ревизия старой спеки
spec: docs/plans/orchestrator-supervision.md#Г6 — поля evals
"""
from __future__ import annotations

import re
from pathlib import Path

import test_install
import test_skill_init
import test_canon_sync
import utr_report_rules

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "orchestrator" / "SKILL.md"
SHIP_SKILL = REPO / "skills" / "ship" / "SKILL.md"
INIT = REPO / "skills" / "init" / "SKILL.md"
AGENTS = REPO / "AGENTS.md"
INSTALL = REPO / "scripts" / "install.sh"
PHRASE = "онтошип оркестр, юнит <slug>"

# The INIT contract: what the skill reads, what the summary names, what it
# receives from roles_check and the expected role set.
INIT_PHRASES = (
    "docs/plans/<slug>.md",
    "`unit:`",
    "`Статус:`",
    "`Блокеры:`",
    "`00-*`",
    "`00-projection-report.md`",
    "`00-logic-report.md`",
    "`00-obligations.md`",
    "следующий тикет",
    "состояние юнита",
    "последняя запись гейта",
    "последний тикет со статусом готовности или слияния",
    "что дальше",
    "пробелы ролей",
    "роли не зовутся",
    "`worker`",
    "`mechanic`",
    "роли панели ядра",
    "`roles.py`",
    "манифестов установленных паков",
    "`.agents/packs/`",
    "`roles_check`",
)
STOP_PHRASES = (
    "Нет спеки `docs/plans/<slug>.md`",
    "`unit: done`",
    "`unit: cancelled`",
    "нарезка",
    "критик",
    "закрытие",
    "`00-logic-report.md`",
    "`00-obligations.md`",
    "`00-projection-report.md`",
    "роли не зовутся",
    "`dsh-ontoship`",
    "`roles_check`",
    "`enter_worktree`",
    "`exit_worktree`",
    "названный пробел и стоп",
    "без пропуска и подмены",
    "вопрос оператору",
    "чужого замка",
)
ROLE_INIT_PHRASES = (
    "`worker`",
    "`mechanic`",
    "роли панели ядра",
    "`roles.py`",
    "роли паков",
    "манифестов установленных паков",
    "`roles_check`",
)
ROLE_GLOBAL_PHRASES = (
    "`spawn_role`",
    "`dsh-ontoship`",
    "вопрос оператору",
    "без пропуска и подмены",
    "названный пробел и стоп",
)


def _section(text: str, heading: str) -> str:
    match = re.search(
        rf"^## {re.escape(heading)}.*?\n(.*?)(?=^## |\Z)",
        text, re.MULTILINE | re.DOTALL)
    return match.group(1) if match else ""


def _missing(text: str, phrases: tuple[str, ...]) -> list[str]:
    flat = re.sub(r"\s+", " ", text)
    return [phrase for phrase in phrases
            if phrase not in flat]


def test_skill_bundle_is_registered(tmp_path: Path) -> None:
    """spec: docs/plans/orchestrator-role.md#Г1 — К1.1: бандл, фраза
    применения, регистрация в установщике, реестре и пинах, проверка
    установки его видит."""
    assert SKILL.is_file(), "the orchestrator skill is missing"
    text = SKILL.read_text("utf-8")
    fields, body = test_skill_init._parse_skill(text)
    description = test_skill_init._unquote(fields["description"])
    assert fields["name"] == "orchestrator"
    assert 3 <= len(description) <= 500
    assert PHRASE in description
    assert any(PHRASE in line for line in body.splitlines())

    install = INSTALL.read_text("utf-8")
    match = re.search(r"^readonly SKILLS=\(([^)]*)\)", install, re.MULTILINE)
    assert match and "orchestrator" in match.group(1).split()
    assert "orchestrator" in test_install._usage_listing(install)
    index = (REPO / "skills" / "README.md").read_text("utf-8")
    assert "- [orchestrator/](orchestrator/SKILL.md)" in index
    assert "orchestrator" in test_install.SKILLS
    pack_channel = (REPO / "tests" / "test_pack_channel.py").read_text("utf-8")
    assert ("ship orchestrator testing critic onto-doc pack deliver"
            in pack_channel)

    project = tmp_path / "project"
    project.mkdir()
    installed = test_install.run(project)
    assert installed.returncode == 0, test_install.output(installed)
    checked = test_install.run(project, "--check")
    assert checked.returncode == 0, test_install.output(checked)
    assert "ok orchestrator (link)" in checked.stdout


def test_start_command_is_named() -> None:
    """spec: docs/plans/orchestrator-role.md#Г1 — К1.2: команда запуска в
    скилле init, шаблоне управляемого блока и живом AGENTS.md."""
    def command_lines(text: str) -> list[str]:
        return [re.sub(r"\s+", " ", line) for line in text.splitlines()
                if PHRASE in line]

    for text, label in ((INIT.read_text("utf-8"), "init skill"),
                        (AGENTS.read_text("utf-8"), "AGENTS.md"),
                        (test_skill_init.BLOCK, "init block")):
        lines = command_lines(text)
        assert lines, f"{label}: no line carries the start command"
        assert any("orchestrator" in line for line in lines), \
            f"{label}: the start command does not name the orchestrator"


def test_start_reads_state_and_stops() -> None:
    """spec: docs/plans/orchestrator-role.md#Г2 — К1.4: INIT разбирает slug,
    читает спеку, тикеты и записи гейтов, даёт сводку и стоп на неисполнимом
    шаге или отсутствующей записи; роли не зовутся."""
    text = SKILL.read_text("utf-8")
    assert _missing(_section(text, "INIT"), INIT_PHRASES) == []
    stops = _section(text, "Стопы")
    assert _missing(stops, STOP_PHRASES) == []
    # The contract check is not vacuous: dropping one anchor reddens it.
    dropped = text.replace("`00-logic-report.md`", "", 1)
    assert _missing(_section(dropped, "INIT"), INIT_PHRASES) != []


def test_expected_roles_and_hard_stops() -> None:
    """spec: docs/plans/orchestrator-role.md#Г2 — К1.5: ожидаемый набор
    ролей сверяется с roles_check; пробел роли, плагина или инструментов —
    стоп, занятое имя worktree или ветки — вопрос оператору."""
    text = SKILL.read_text("utf-8")
    assert _missing(_section(text, "INIT"), ROLE_INIT_PHRASES) == []
    assert _missing(text, ROLE_GLOBAL_PHRASES) == []
    stops = re.sub(r"\s+", " ", _section(text, "Стопы"))
    for phrase in ("Существующий каталог worktree юнита",
                   "Непустой вывод `git status --porcelain`",
                   "вопрос оператору",
                   "без пропуска и подмены"):
        assert phrase in stops, phrase
    dropped = text.replace("`worker`", "", 1)
    assert _missing(_section(dropped, "INIT"), ROLE_INIT_PHRASES) != []

MERMAID_RE = re.compile(r"```mermaid\n(.*?)```", re.DOTALL)
EDGE_RE = re.compile(r"\b([A-Za-z_]\w*)\s*--\s*(.*?)\s*-->\s*([A-Za-z_]\w*)")
NODE_RE = re.compile(
    r"\b([A-Za-z_]\w*)\s*(?:\[\"([^\"]+)\"\]|\{\"([^\"]+)\"\}|"
    r"\[([^\]]+)\]|\{([^}]+)\})")

ROLE_PHRASES = (
    "получает тикет",
    "связанные критерии спеки",
    "«Рамки» и «Ограничения»",
    "реализацию и тесты",
    "субагентов не вызывает",
    "`maxDepth: 1`",
    "запускает написанные тесты",
    "отдаёт отчёт",
    "код и тесты не пишет",
    "через `spawn_role`",
    "Маршрут роли или слота пула",
    "`roles_check`",
    "`dsh-ontoship`",
    "Роль пака — из манифеста установленного пака",
    "одна повторная попытка",
    "`send_message`",
    "Воркер запускается новой сессией на каждый раунд",
    "`cwd`",
    "новая сессия ребёнка через новый вызов `spawn_role`",
)
ISOLATION_PHRASES = (
    "Один изолированный worktree юнита `.agents/worktrees/<slug>` и одна",
    "ветка `slug` юнита служат весь юнит",
    "Ветка юнита создаётся один раз от вершины целевой ветки",
    "Ветка `main` в worktree юнита не выгружается",
    "`enter_worktree`",
    "`from` = tip целевой ветки",
    "`exit_worktree` без удаления каталога",
    "`WORKTREE_ALREADY_EXISTS`",
    "`git worktree list`",
    "Существующий каталог worktree юнита при `unit: open` — штатное состояние",
    "`repositoryRoot`",
    "`baseCommit`",
    "`.agents/skills`",
    "`.agents/packs`",
    "со ссылками на отдельные записи",
    "Целевая ветка не меняется до автоприёмки",
    "коммитит код и тесты в ветку worktree",
    "строка `Статус: принят <дата>`",
    "строка `Статус: влит <дата>`",
    "`git worktree remove <path>`",
    "удаление ветки юнита",
    "Конфликт мержа",
    "вопрос оператору",
)
LOOP_PHRASES = (
    "не больше трёх доработок",
    "счётчик включает эти три причины",
    "Четвёртой доработки нет",
    "пересматривает всю работу воркера",
    "отчитывается оператору",
    "новый запуск начинает счёт заново",
    "новый файл состояния не заводится",
    "Предел действует на запуск, не сквозь новые запуски",
    "Панель — один прогон на тикет",
    "контракту `ship`",
    "после правок по P1/P2 панель не перезапускается",
    "правки закрываются тестами, проверками, гейтами и автоприёмкой",
    "признак уже бывшего прогона",
    "строки `Панель:` файла тикета",
    "Автоприёмка идёт только на полном зелёном контуре",
    "критерии закрыты доказательствами",
    "вывод тестов, проверок и гейтов прочитан",
    "dev/prod-проверки пройдены",
    "`00-logic-report.md` и `00-obligations.md` на месте",
    "остановки спеки пройдены",
    "P1/P2 панели закрыты",
    "Непройденная автоприёмка",
    "вопрос оператору, не возврат воркеру",
    "в счётчик доработок она не входит",
    "пачка панели содержит все P1, P2 и P3 одного прогона",
    "Исходы P3",
    "`исправлено` или `не правим`",
    "`не проблема` либо `вне рамок тикета`",
    "Отдельный P3-раунд идёт не больше одного на тикет за запуск "
    "оркестратора",
    "он вне счётчика трёх",
    "P3 автоприёмку не блокируют",
    "отчёт называет тикет",
    "что сделано",
    "чем доказано (тесты, проверки, гейты, панель)",
    "Внутренние счётчики и названия в отчёт не входят",
    "что дальше",
    "весь юнит",
    "строка `Статус: принят <дата>` в файл тикета",
    "По умолчанию оркестратор ведёт весь юнит",
    "Проверки dev и prod ведёт оркестратор",
    "механик гоняет тесты",
    "денежного порога нет",
    "счётчик токенов агенту недоступен",
    "Красный прогон, красный гейт и P1/P2 панели",
)


def _diagram_labels(diagram: str) -> dict[str, str]:
    labels: dict[str, str] = {}
    for match in NODE_RE.finditer(diagram):
        label = next(group for group in match.groups()[1:]
                     if group is not None)
        labels[match.group(1)] = label
    return labels


def _acceptance_edge_to_worker(diagram: str) -> bool:
    labels = _diagram_labels(diagram)
    for match in EDGE_RE.finditer(diagram):
        source, edge, target = match.groups()
        label = labels.get(source, "")
        if (("Полная приёмка" in label or "Все тикеты готовы?" in label)
                and "воркер" in labels.get(target, "").lower()
                and "нет" in edge):
            return True
    return False


def test_roles_and_delegation_contract() -> None:
    """spec: docs/plans/orchestrator-role.md#Г3 — К2.1: роли, вход воркера и
    механика, вызов spawn_role, роли паков и одна повторная попытка."""
    text = SKILL.read_text("utf-8")
    roles = _section(text, "Роли")
    assert _missing(roles, ROLE_PHRASES) == []
    assert _missing(text, ("роли паков", "без подмены", "раскладку и пробелы",
                           "вопрос оператору")) == []
    assert _missing(text, ROLE_GLOBAL_PHRASES) == []
    dropped = text.replace("`maxDepth: 1`", "", 1)
    assert _missing(_section(dropped, "Роли"), ROLE_PHRASES) != []


SPAWN_BATCH_RETIRED = (
    "spawn_batch_begin",
    "spawn_batch_end",
    "внутри пачки",
    "открытой пачке",
    "Откройте пачку",
    "открыть пачку",
    "пачки спавна",
    "пачку спавна",
    "пачка спавна",
    "пакетом пачки",
    "новой пачке",
    "роль, пачку",
)


def _spawn_batch_errors(text: str) -> list[str]:
    flat = _flat(text)
    errors = [f"retired spawn batch phrase {phrase!r} is back"
              for phrase in SPAWN_BATCH_RETIRED if phrase in flat]
    for anchor in (
        "новая сессия ребёнка через новый вызов `spawn_role`",
        "Имя воркера новое",
        "Старой сессии не уходит `send_message`",
    ):
        if anchor not in flat:
            errors.append(f"spawn rule lost {anchor!r}")
    return errors


def test_orchestrator_spawns_roles_without_batches() -> None:
    """spec: docs/plans/spawn-fresh-layout.md#Г5 — оркестратор запускает
    роли через `spawn_role` без пачек спавна и сохраняет норму новой сессии
    ребёнка на каждый раунд через новый вызов `spawn_role` с новым именем
    и без `send_message` прежней сессии."""
    text = SKILL.read_text("utf-8")
    assert _spawn_batch_errors(text) == []
    injected = text + "\nspawn_batch_begin\n"
    assert _spawn_batch_errors(injected) != []


def test_worktree_isolation_and_merge_contract() -> None:
    """spec: docs/plans/orchestrator-role.md#Г3 — К2.2: изолированный
    worktree, восстановление скиллов, cwd, коммиты в ветку, мерж и снос."""
    text = SKILL.read_text("utf-8")
    isolation = _section(text, "Изоляция worktree")
    assert _missing(isolation, ISOLATION_PHRASES) == []
    assert _missing(text, ("worktree юнита рабочим каталогом",
                           "`cwd`")) == []
    mutated = text.replace("`WORKTREE_ALREADY_EXISTS`",
                           "`WORKTREE_EXISTS`", 1)
    assert _missing(_section(mutated, "Изоляция worktree"),
                    ISOLATION_PHRASES) != []


def test_loop_limit_panel_autoacceptance_and_report() -> None:
    """spec: docs/plans/orchestrator-role.md#Г4 — К2.3: предел доработок,
    один прогон панели, автоприёмка, отчёт и команда «весь юнит»."""
    text = SKILL.read_text("utf-8")
    assert _missing(text, LOOP_PHRASES) == []
    mutated = text.replace("не больше трёх доработок",
                           "не больше четырёх доработок")
    assert _missing(mutated, ("не больше трёх доработок",)) != []


def test_two_diagrams_and_no_acceptance_edge() -> None:
    """spec: docs/plans/orchestrator-role.md#Г5 — К2.4: две блок-схемы в
    спеке и скилле, отсутствие ребра неполная приёмка → воркер."""
    text = SKILL.read_text("utf-8")
    spec = (REPO / "docs/plans/orchestrator-role.md").read_text("utf-8")
    skill_diagrams = MERMAID_RE.findall(text)
    spec_diagrams = MERMAID_RE.findall(spec)
    assert len(skill_diagrams) >= 2
    assert len(spec_diagrams) >= 2
    main = skill_diagrams[0]
    for node in ("Воркер: фича + тесты", "Механик: прогон, отчёт",
                 "Панель уже была?", "Автоприёмка: зелёный контур?",
                 "Общее слияние юнита", "Вопрос оператору, стоп"):
        assert node in main, node
    assert text.index("```mermaid") < text.index("## INIT")
    assert "```mermaid" not in text.split("## Схема", 1)[0]
    isolation = _section(text, "Изоляция worktree")
    match = MERMAID_RE.search(isolation)
    assert match, "no isolation diagram in the worktree section"
    diagram = match.group(1)
    for node in ("enter_worktree", "слияние", "exit_worktree",
                 "Следующий тикет"):
        assert node in diagram, node
    assert not _acceptance_edge_to_worker(diagram)
    probe = diagram.replace(
        "    A -- нет --> N\n", "    A -- нет --> W\n", 1)
    assert probe != diagram
    assert _acceptance_edge_to_worker(probe)
    spec_main, spec_isolation = spec_diagrams[0], spec_diagrams[1]
    for node in ("Воркер: фича + тесты", "Автоприёмка: зелёный контур?"):
        assert node in spec_main, node
    for node in ("enter_worktree", "ветка slug юнита", "exit_worktree",
                 "Следующий тикет", "Закрытие юнита"):
        assert node in spec_isolation, node
    assert not _acceptance_edge_to_worker(spec_isolation)


WATCH_PHRASES = (
    "Наблюдение ведётся только за воркером",
    "`wait_agent`",
    "`timeout_ms: 300000`",
    "пять минут",
    "не меньше пяти минут",
    "Ранний возврат",
    "плановым осмотром не считается",
    "пятиминутный ритм не сбивает",
    "`git log --oneline`",
    "`git status --porcelain`",
    "`git diff --stat`",
    "голову целевой ветки",
    "Полный дифф читается только по пойманному признаку",
    "новый коммит в ветке worktree",
    "изменённый файл в рамках тикета",
    "Механик и панель вне цикла наблюдения",
    "панель — один прогон",
    "Тикет короче двух шагов наблюдения",
    "названный пробел для evals",
)
DEVIATION_PHRASES = (
    "Отклонение — только закрытый перечень",
    "(а) два плановых осмотра подряд",
    "без движения, когда статус воркера по `list_agents` не `running`",
    "(б) изменён файл вне «Рамок» или «Ограничений»",
    "(в) изменилась целевая ветка",
    "(г) воркер через `send_message` сообщил о неисполнимом шаге",
    "Здоровый воркер — тот, у кого нет открытого отклонения из перечня",
    "вне перечня оркестратор молчит",
    "Пока статус воркера `running`, два пустых осмотра отклонением не считаются",
    "Поправка — `send_message` в ту же сессию воркера",
    "что видно в артефактах (файл, строка, коммит) и что сделать",
    "вопроса «как дела» нет",
    "Поправка вне счётчика доработок",
    "Поправок — не больше двух на запуск",
    "Третья — тот же путь, что повторное отклонение",
    "После поправки застой не считается, пока воркер не закроет ход, в который она доставлена",
    "статус не станет не `running`",
    "свежий коммит или сообщение",
    "Целевая ветка изменилась до автоприёмки — стоп и вопрос оператору",
    "без автоматического восстановления",
)
RESTART_PHRASES = (
    "`interrupt_agent` воркера",
    "дождаться статуса не `running` по `list_agents`",
    "Старой сессии сообщений не отправляйте",
    "Если остановку подтвердить нельзя — стоп и вопрос оператору",
    "Перед сбросом снимите в evidence голову ветки, дифф, список неотслеживаемых файлов и историю отклонений",
    "сбросьте ветку и рабочее дерево к последнему чистому коммиту",
    "Чистый коммит — базовый коммит тикета или коммит, чьи изменения лежат в «Рамках» и «Ограничениях»",
    "Такой коммит не меняет целевую ветку",
    "сигналы наблюдения (пустые осмотры, сообщение о неисполнимом шаге) чистоту не меняют",
    "если чистого выше базового нет — базовый",
    "Удалить только принадлежащие тикету неотслеживаемые артефакты, "
    "сохранив каталоги и ссылки `.agents/skills` и `.agents/packs`",
    "чужие неотслеживаемые файлы — стоп и вопрос оператору",
    "Новый воркер заводится новым вызовом `spawn_role` с новым именем",
    "прежнее не переиспользуется",
    "Вход нового воркера — общий «Стартовый пакет воркера»",
    "пойманные отклонения и их исход",
    "проваленные тесты из отчёта механика",
    "незакрытые критерии спеки",
    "закрытые P1/P2 панели",
    "После сброса восстановить запись evidence",
    "Перезапусков воркера — не больше одного на запуск оркестратора",
    "второй — стоп и вопрос оператору",
    "не заменяет повторную попытку после падения роли",
    "не снимает лимиты доработок и поправок",
    "нового файла состояния нет",
    "Отчёт воркера не доказательство",
    "оркестратор читает коммиты и дифф сам",
)
INIT_WATCH_ANCHOR = "Перед спавном воркера проверьте `wait_agent`"
STOPS_SUPERVISION_PHRASES = (
    "Нет `wait_agent` до спавна воркера",
    "Нужен перезапуск воркера, а `interrupt_agent` нет",
    "старый воркер остаётся живым",
    "новых поправок ему не отправляйте",
    "Зафиксируйте артефакты и исход",
    "оператор решает",
    "Изменилась целевая ветка до автоприёмки — стоп и вопрос оператору",
    "Чужие неотслеживаемые файлы — стоп и вопрос оператору",
    "Второй перезапуск воркера на запуск — стоп и вопрос оператору",
)
TOOL_PHRASES = (
    "`@deepseek-ai/dsh-tool-subagent-control`",
    "ключ `interrupt`",
    "по умолчанию `true`",
    "в штатных пресетах `false`",
    "правка активного пресета или профиля и перезагрузка хоста",
    "без имитации и без деградации до «только поправки»",
    "Второй цикл ревью и ревью-контракт не вводятся",
    "панель остаётся одним прогоном по контракту `ship`",
    "Новых ролей и файлов состояния нет",
)
OLD_SPEC = REPO / "docs/plans/orchestrator-role.md"
OLD_SPEC_SUPERVISION = REPO / "docs/plans/orchestrator-supervision.md"
OLD_SPEC_SESSION_NORM = (
    "Воркер запускается новой сессией через `spawn_role` на каждый раунд"
)
OLD_SPEC_REVISION = "Явная ревизия нормы сессии"
OLD_SPEC_REVISION_WHO = (
    "оператор (решения план-гейта orchestrator-rework-sessions)"
)
OLD_SPEC_REVISION_ALTERNATIVE = "прежняя продолжаемая сессия"
OLD_SPEC_RETIRED_SESSION = (
    "одна продолжаемая сессия на тикет",
    "одной продолжаемой сессией на тикет",
    "одной продолжаемой сессией через `send_message`",
    "норма одной сессии получает исключение",
)
OLD_SPEC_NEW_LIMIT = "не сквозь новые запуски"
OLD_SPEC_RETIRED_LIMIT = "не сквозь перезапуски"
EVAL_SECTION = "Отчёт"
EVAL_PHRASES = (
    "Метрики фиксируются в evidence и строке `Метрики:` файла тикета",
    "число осмотров, поправок и перезапусков воркера",
    "число доработок",
    "число запусков ролей",
    "пойманные отклонения: признак, действие, результат",
    "исход тикета: влит; стоп без вопроса оператору; вопрос оператору",
    "фиксируются в evidence до сброса ветки и до стопа и восстанавливаются после сброса",
    "Evidence коммитится в ветку юнита и переживает уборку каталога "
    "worktree",
    "`baseline` — записи прогонов оркестратора по скиллу до этого юнита",
    "evidence и строки `Панель:` закрытых тикетов",
    "`evals` — сравнение накопленных после юнита записей с `baseline` по общим полям (исход, доработки, запуски ролей)",
    "отдельных модельных прогонов, синтетических сценариев, пилотов и новых агентов нет",
    "вывод «меньше доработок и стопов» на ней не проверяется",
    "он набирается на новых прогонах",
    "Длительность тикета и ожидания берутся из логов сессии постфактум, без новых вызовов модели",
    "Цена измеряется числом осмотров (каждый — шаг модели) и запусков ролей",
    "прямой счётчик токенов агенту недоступен",
    "поле перезапусков пишется «недоступно», а не ноль",
    "ветвь перезапуска вне текущих evals",
    "не раньше трёх прогонов оркестратора на реальных тикетах",
    "отдельного файла-шаблона нет, единственный источник — поля записи",
)
def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def _report_rule_errors(text: str) -> list[str]:
    """Every report clause must avoid internal counters and names."""
    section = _section(text, EVAL_SECTION)
    if not section.strip():
        return ["no report rule"]
    return utr_report_rules.report_rule_errors(section)


def _watch_errors(text: str) -> list[str]:
    section = _section(text, "Наблюдение за воркером")
    errors = [] if section else ["no «Наблюдение за воркером» section"]
    errors.extend(_missing(section, WATCH_PHRASES))
    diagrams = MERMAID_RE.findall(text)
    if not diagrams:
        return errors + ["no mermaid diagram"]
    main = diagrams[0]
    labels = _diagram_labels(main)
    watch = {node for node, label in labels.items()
             if "наблюдение за воркером" in label.lower()}
    if not watch:
        errors.append("no observation node in the main scheme")
    edges = [match.groups() for match in EDGE_RE.finditer(main)]
    if not any(source in watch and "поправка" in labels.get(target, "").lower()
               for source, _edge, target in edges):
        errors.append("no correction branch from the observation node")
    if not any(source in watch and "перезапуск" in labels.get(target, "").lower()
               for source, _edge, target in edges):
        errors.append("no restart branch from the observation node")
    return errors


def _stops_tools_errors(text: str) -> list[str]:
    errors: list[str] = []
    init = _flat(_section(text, "INIT"))
    if INIT_WATCH_ANCHOR not in init or "роли не зовутся" not in init:
        errors.append("INIT does not check wait_agent before spawning")
    errors.extend(_missing(_section(text, "Стопы"),
                           STOPS_SUPERVISION_PHRASES))
    errors.extend(_missing(text, TOOL_PHRASES))
    return errors


def _old_spec_revision_errors(old_text: str, supervision_text: str,
                              skill_text: str,
                              anchors: tuple[str, ...]) -> list[str]:
    old_flat = _flat(old_text)
    supervision_flat = _flat(supervision_text)
    skill_flat = _flat(skill_text)
    errors: list[str] = []
    if _flat(OLD_SPEC_SESSION_NORM) not in old_flat:
        errors.append("old spec misses the session-per-round norm")
    if "пакет доработки и перезапуска" not in old_flat:
        errors.append("old spec misses the rework and restart packet")
    if OLD_SPEC_NEW_LIMIT not in old_flat:
        errors.append("old spec misses «не сквозь новые запуски»")
    if OLD_SPEC_RETIRED_LIMIT in old_flat:
        errors.append("old spec keeps «не сквозь перезапуски»")
    for name, flat in (("role", old_flat),
                       ("supervision", supervision_flat)):
        if _flat(OLD_SPEC_REVISION) not in flat:
            errors.append(f"{name} spec misses the revision record")
        if _flat(OLD_SPEC_REVISION_WHO) not in flat:
            errors.append(f"{name} spec misses the operator in the revision")
        if OLD_SPEC_REVISION_ALTERNATIVE not in flat:
            errors.append(f"{name} spec misses the retired alternative")
        for phrase in OLD_SPEC_RETIRED_SESSION:
            if _flat(phrase) in flat:
                errors.append(
                    f"{name} spec keeps the retired session norm: {phrase}")
    if OLD_SPEC_NEW_LIMIT not in supervision_flat:
        errors.append("supervision spec misses «не сквозь новые запуски»")
    if OLD_SPEC_RETIRED_LIMIT in supervision_flat:
        errors.append("supervision spec keeps «не сквозь перезапуски»")
    limit = f"Предел действует на запуск, {OLD_SPEC_NEW_LIMIT}"
    if limit not in skill_flat:
        errors.append("skill misses the revised limit")
    if OLD_SPEC_RETIRED_LIMIT in skill_flat:
        errors.append("skill keeps «не сквозь перезапуски»")
    if ("новая сессия" not in skill_flat
            or "на каждый раунд" not in skill_flat):
        errors.append("skill misses the session-per-round norm")
    if limit not in anchors:
        errors.append("test anchor misses the revised limit")
    if any(OLD_SPEC_RETIRED_LIMIT in anchor for anchor in anchors):
        errors.append("test anchor keeps «не сквозь перезапуски»")
    return errors


def test_worker_watch_contract() -> None:
    """spec: docs/plans/orchestrator-supervision.md#Г1 — К1.1: раздел
    наблюдения, шаг wait_agent на пять минут, ранний возврат, осмотр
    артефактов, движение, только воркер и узел схемы с ветвями."""
    text = SKILL.read_text("utf-8")
    assert _watch_errors(text) == []
    dropped = text.replace("`timeout_ms: 300000`", "", 1)
    assert _watch_errors(dropped) != []
    no_node = text.replace('L["Я: наблюдение за воркером"]',
                           'L["Я: жду"]', 1)
    assert _watch_errors(no_node) != []
    no_correction = text.replace(
        '    L -- отклонение --> F["Поправка: send_message в ту же сессию"]\n',
        "", 1)
    assert _watch_errors(no_correction) != []
    no_restart = text.replace(
        '    L -- повторное отклонение --> RS["Перезапуск воркера: новая '
        'сессия, общий пакет"]\n',
        "", 1)
    assert _watch_errors(no_restart) != []


def test_deviation_and_correction_contract() -> None:
    """spec: docs/plans/orchestrator-supervision.md#Г2 — К1.2: закрытый
    перечень отклонений, статус running, поправка в ту же сессию, её
    счётчик и срок проверки, стоп по целевой ветке."""
    text = SKILL.read_text("utf-8")
    section = _section(text, "Наблюдение за воркером")
    assert _missing(section, DEVIATION_PHRASES) == []
    no_counter = text.replace("Поправка вне счётчика доработок", "", 1)
    assert _missing(_section(no_counter, "Наблюдение за воркером"),
                    DEVIATION_PHRASES) != []
    no_status = text.replace(
        "Пока статус воркера `running`, два пустых осмотра",
        "Два пустых осмотра", 1)
    assert _missing(_section(no_status, "Наблюдение за воркером"),
                    DEVIATION_PHRASES) != []
    no_target = text.replace(
        "Целевая ветка изменилась до автоприёмки — стоп и вопрос оператору",
        "Целевая ветка", 1)
    assert _missing(_section(no_target, "Наблюдение за воркером"),
                    DEVIATION_PHRASES) != []


def test_worker_restart_contract() -> None:
    """spec: docs/plans/orchestrator-supervision.md#Г3 — К1.3: остановка и
    ожидание статуса, снимок в evidence, сброс к чистому коммиту,
    сохранение скиллов, новое имя и новая сессия, перечень проваленного, предел
    перезапуска и отчёт как не доказательство."""
    text = SKILL.read_text("utf-8")
    section = _section(text, "Наблюдение за воркером")
    assert _missing(section, RESTART_PHRASES) == []
    no_skills = text.replace(
        "сохранив\n  каталоги и ссылки `.agents/skills` и `.agents/packs`;",
        "сохранив;", 1)
    assert _missing(_section(no_skills, "Наблюдение за воркером"),
                    RESTART_PHRASES) != []
    no_stop_confirmed = text.replace(
        "Если остановку подтвердить\n  нельзя — стоп и вопрос оператору.", "",
        1)
    assert _missing(_section(no_stop_confirmed, "Наблюдение за воркером"),
                    RESTART_PHRASES) != []
    no_evidence = text.replace(
        "После сброса восстановить запись evidence.", "", 1)
    assert _missing(_section(no_evidence, "Наблюдение за воркером"),
                    RESTART_PHRASES) != []
    no_limit = text.replace(
        "Перезапусков воркера — не больше одного на запуск оркестратора",
        "Перезапусков воркера", 1)
    assert _missing(_section(no_limit, "Наблюдение за воркером"),
                    RESTART_PHRASES) != []


def test_supervision_stops_and_tools_contract() -> None:
    """spec: docs/plans/orchestrator-supervision.md#Г4 — К1.4: проверка
    wait_agent в INIT, стопы по инструментам и целевой ветке, плагин и
    ключ interrupt, отсутствие второго цикла ревью и новых ролей."""
    text = SKILL.read_text("utf-8")
    assert _stops_tools_errors(text) == []
    no_init = text.replace(
        "8. Перед спавном воркера проверьте `wait_agent`: нет — названный "
        "пробел и\n   стоп, роли не зовутся.\n", "", 1)
    assert _stops_tools_errors(no_init) != []
    no_plugin = text.replace(
        "`@deepseek-ai/dsh-tool-subagent-control`", "плагин", 1)
    assert _stops_tools_errors(no_plugin) != []
    no_stop = text.replace(
        "Нужен перезапуск воркера, а `interrupt_agent` нет", "Нет", 1)
    assert _stops_tools_errors(no_stop) != []


def test_supervision_revises_old_contract() -> None:
    """spec: docs/plans/orchestrator-rework-sessions.md#Г5 — К1.5: обе
    закрытые спеки явно ревизуют норму на сессию на раунд, запись ревизии
    с оператором и прежней продолжаемой сессией стоит в «Решениях»,
    фраза «не сквозь новые запуски» сохранена, снятые формулировки
    удалены."""
    old = OLD_SPEC.read_text("utf-8")
    supervision = OLD_SPEC_SUPERVISION.read_text("utf-8")
    skill = SKILL.read_text("utf-8")
    assert _old_spec_revision_errors(
        old, supervision, skill, LOOP_PHRASES) == []
    retired = old.replace(OLD_SPEC_NEW_LIMIT, OLD_SPEC_RETIRED_LIMIT)
    assert retired != old
    assert _old_spec_revision_errors(
        retired, supervision, skill, LOOP_PHRASES) != []
    no_revision = old.replace(OLD_SPEC_REVISION, "Прочее", 1)
    assert no_revision != old
    assert _old_spec_revision_errors(
        no_revision, supervision, skill, LOOP_PHRASES) != []
    restored = old + "\n\nВоркер — одна продолжаемая сессия на тикет.\n"
    assert restored != old
    assert _old_spec_revision_errors(
        restored, supervision, skill, LOOP_PHRASES) != []
    no_supervision_revision = supervision.replace(
        OLD_SPEC_REVISION, "Прочее", 1)
    assert no_supervision_revision != supervision
    assert _old_spec_revision_errors(
        old, no_supervision_revision, skill, LOOP_PHRASES) != []
    stale_anchors = tuple(
        anchor.replace(OLD_SPEC_NEW_LIMIT, OLD_SPEC_RETIRED_LIMIT)
        for anchor in LOOP_PHRASES)
    assert _old_spec_revision_errors(
        old, supervision, skill, stale_anchors) != []


def test_supervision_evals_fields_contract() -> None:
    """spec: docs/plans/orchestrator-supervision.md#Г6 — К1.7: поля
    осмотров, поправок, перезапусков, доработок, запусков ролей,
    отклонений и исхода; определения baseline и evals; запрет отдельных
    прогонов; «недоступно» для перезапусков; длительности из логов и
    сводка не раньше трёх прогонов."""
    text = SKILL.read_text("utf-8")
    section = _section(text, EVAL_SECTION)
    assert section, "no evals report section"
    assert _missing(section, EVAL_PHRASES) == []
    no_unavailable = text.replace(
        "пишется «недоступно», а не ноль",
        "пишется нулём", 1)
    assert _missing(_section(no_unavailable, EVAL_SECTION),
                    EVAL_PHRASES) != []
    no_baseline = text.replace(
        "`baseline` — записи прогонов оркестратора по скиллу до этого юнита",
        "`baseline` — прежний скилл", 1)
    assert _missing(_section(no_baseline, EVAL_SECTION),
                    EVAL_PHRASES) != []
    no_three = text.replace(
        "раньше трёх прогонов оркестратора на реальных тикетах",
        "раньше прогонов", 1)
    assert _missing(_section(no_three, EVAL_SECTION),
                    EVAL_PHRASES) != []


def test_report_rule_hides_internal_metrics() -> None:
    """spec: docs/plans/utr-adoption.md#Г6 — сжатый отчёт оркестратора не
    несёт внутренних счётчиков и названий; метрики остаются в evidence и
    строке `Метрики:` файла тикета; возврат ярлыка краснит."""
    text = SKILL.read_text("utf-8")
    assert _report_rule_errors(text) == []
    metrics = _section(text, EVAL_SECTION)
    assert "Метрики фиксируются в evidence и строке `Метрики:` файла тикета" in _flat(metrics)
    for label in ("`check`", "warning", "`roles_check`", "профиль",
                  "раскладку", "маршруты", "число доработок"):
        injected = re.sub(
            r"Внутренние счётчики и названия в отчёт не\s+входят\.",
            f"Отчёт называет {label}.", text, count=1)
        assert injected != text, label
        assert _report_rule_errors(injected) != [], label
    second_paragraph = text.replace(
        "Поля наблюдения фиксируются",
        "Сжатый отчёт называет число доработок и число запусков ролей. "
        "Поля наблюдения фиксируются", 1)
    assert second_paragraph != text
    assert _report_rule_errors(second_paragraph) != []


RED_GATE_RULES = (
    "красный шаг после слияния — красный гейт и отдельный раунд "
    "доработки юнита",
    "раунд идёт новой сессией воркера в ветку юнита без снятия строк "
    "статуса готовности тикетов",
    "раунд доработки юнита не расходует счётчик трёх доработок на тикет",
    "раундов доработки юнита — не больше трёх за один запуск оркестратора",
    "при исчерпании трёх раундов проход останавливается и задаёт вопрос "
    "оператору",
    "на тикет не больше трёх доработок",
    "четвёртой доработки нет",
    "оркестратор останавливает проход и задаёт вопрос оператору",
    "ручной `ship` без воркера останавливается и задаёт вопрос оператору",
    "ссылки обзора при отказе ревью остаются",
    "неподтверждённое завершение процесса шага и изменившаяся целевая "
    "ветка останавливают проход без сброса и задают вопрос оператору",
    "внешние действия проекта откат git не отменяет",
    "`main` на `merge-base`",
    "ветка и worktree юнита с коммитами и строками статуса готовности "
    "сохранены",
    "`unit:` остаётся `open`",
    "красный шаг после слияния исчерпал предел трёх раундов доработки "
    "юнита — стоп и вопрос оператору",
    "целевая ветка изменилась после слияния или основной checkout грязный — "
    "стоп и вопрос оператору без сброса; чужие коммиты не удаляются",
    "неподтверждённое завершение процесса шага после слияния — "
    "стоп и вопрос оператору без сброса",
    "после прерывания между слиянием и записью статуса `merge-tip` предок "
    "`main` — стоп и вопрос оператору, без повторного слияния",
)
SHIP_RED_GATE_RULES = (
    "ручной `ship` без воркера останавливается и задаёт вопрос оператору",
    "ссылки обзора при отказе ревью остаются",
    "неподтверждённое завершение процесса шага и изменившаяся целевая "
    "ветка останавливают проход без сброса и задают вопрос оператору",
)


def _rule_errors(text: str, rules: tuple[str, ...]) -> list[str]:
    flat = _flat(text).lower()
    return [rule for rule in rules if rule not in flat]


def _post_merge_rule_errors(text: str) -> list[str]:
    return _rule_errors(text, test_canon_sync.POST_MERGE_ANCHORS)


def _isolation_order_errors(text: str) -> list[str]:
    section = _flat(_section(text, "Изоляция worktree")).lower()
    needles = (
        "автоприёмка идёт до слияния",
        "после автоприёмки — строка",
        "слияние отдельного тикета в `main` снято",
        "общее слияние юнита идёт один раз после всех тикетов",
        "затем — шаг после слияния",
        "зелёный шаг разрешает статус и синхронизацию",
        "после зелёного шага — строка `статус: влит <дата>`",
        "порядок завершения юнита: общее слияние юнита",
    )
    positions = [section.find(needle) for needle in needles]
    if any(position < 0 for position in positions):
        return ["isolation lost status → unit merge → post-merge → влит → sync"]
    if positions != sorted(positions):
        return ["isolation order is not status → unit merge → post-merge → "
                "влит → sync"]
    return []


def _post_merge_diagram_errors(text: str) -> list[str]:
    diagrams = MERMAID_RE.findall(text)
    if not diagrams:
        return ["no mermaid diagram"]
    labels = _diagram_labels(diagrams[0])
    posts = {node for node, label in labels.items()
             if "шаг после слияния" in label.lower()}
    if not posts:
        return ["main diagram lost the post-merge step"]
    branches = {
        labels.get(match.group(3), "").lower()
        for match in EDGE_RE.finditer(diagrams[0])
        if match.group(1) in posts
    }
    errors = []
    if not any("статус" in label for label in branches):
        errors.append("main diagram lost the status branch of the post-merge step")
    if not any("сброс" in label for label in branches):
        errors.append("main diagram lost the rollback branch of the post-merge step")
    return errors


def _mutate_text(text: str, old: str, new: str, count: int = 1) -> str:
    pattern = re.escape(old).replace(r"\ ", r"\s+")
    mutated = re.sub(pattern, new, text, count=count, flags=re.IGNORECASE)
    assert mutated != text, f"the mutation must change the text: {old!r}"
    return mutated


def test_orchestrator_post_merge_and_rollback_contract() -> None:
    """spec: docs/plans/post-merge-review.md#Г3 — оркестратор несёт тот же
    порядок: автоприёмка до слияния, слияние без принудительного
    merge-коммита, шаг после слияния до статуса и синхронизации, зелёный
    порядок, красный сброс с защитой, worktree и ветка тикета остаются,
    прерывание без повторного слияния и прежний порядок без объявления."""
    text = SKILL.read_text("utf-8")
    assert _post_merge_rule_errors(text) == []
    assert _isolation_order_errors(text) == []
    assert _post_merge_diagram_errors(text) == []

    broken = text.replace(
        "    PM -- нет --> RB[Сброс main к merge-base]\n", "", 1)
    assert broken != text
    assert _post_merge_diagram_errors(broken) != [], \
        "a removed rollback branch must redden the diagram fact"

    for old, new in (
        ("Автоприёмка идёт до слияния", "Автоприёмка идёт после слияния"),
        ("Зелёный шаг разрешает статус и синхронизацию",
         "Зелёный шаг разрешает выход и снос, затем статус и синхронизацию"),
        ("Красный шаг возвращает `main` сбросом к значению `merge-base` "
         "текущей попытки",
         "Красный шаг возвращает целевую ветку обратным коммитом"),
        ("Коммит должен совпадать с зафиксированным результатом слияния "
         "этой попытки",
         "Перед сбросом проход не сверяет последний коммит"),
        ("Проход проверяет `merge-base` предком и пустой вывод "
         "`git status --porcelain`",
         "Проход не проверяет `merge-base` предком и грязь"),
        ("чужие коммиты не удаляются", "чужие коммиты удаляются"),
        ("Worktree и ветка юнита остаются: сброс не сносит их",
         "Worktree и ветка юнита удаляются"),
        ("Проход останавливается с вопросом, без повторного слияния",
         "Проход повторяет слияние без вопроса"),
        ("Без объявления шага после слияния фаза не исполняется",
         "Без объявления шаг после слияния исполняется"),
        ("Нет чистого основного checkout — остановка и вопрос оператору",
         "Нет чистого основного checkout — продолжение без вопроса"),
    ):
        mutated = _mutate_text(text, old, new, count=0)
        assert _post_merge_rule_errors(mutated) != [], (old, new)

    reordered = _mutate_text(
        text,
        "После автоприёмки — строка",
        "После слияния — автоприёмка", count=1)
    assert _isolation_order_errors(reordered) != [], \
        "a reordered isolation flow must redden the contract"


def test_post_merge_red_gate_refinement_limit() -> None:
    """spec: docs/plans/post-merge-review.md#Г5 — красный шаг после
    слияния — красный гейт и отдельный раунд доработки юнита вне
    счётчика трёх на тикет; исчерпание лимита — стоп и вопрос; ручной
    `ship` без воркера
    останавливается и задаёт вопрос; неподтверждённое завершение процесса
    и изменившаяся целевая ветка останавливают проход без сброса; ссылки
    обзора остаются."""
    text = SKILL.read_text("utf-8")
    ship = SHIP_SKILL.read_text("utf-8")
    assert _rule_errors(text, RED_GATE_RULES) == []
    assert _rule_errors(ship, SHIP_RED_GATE_RULES) == []

    for old, new, rules in (
        ("Он остаётся красным гейтом и отдельным раундом доработки юнита.",
         "Он не входит в предел доработок.",
         ("он остаётся красным гейтом и отдельным раундом доработки юнита",)),
        ("на тикет не больше трёх доработок",
         "на тикет не больше четырёх доработок",
         ("на тикет не больше трёх доработок",)),
        ("Четвёртой доработки нет", "Четвёртая доработка есть",
         ("четвёртой доработки нет",)),
        ("Оркестратор останавливает проход и задаёт вопрос оператору",
         "Оркестратор продолжает проход",
         ("оркестратор останавливает проход и задаёт вопрос оператору",)),
        ("Красный шаг после слияния исчерпал предел трёх раундов доработки "
         "юнита — "
         "стоп и вопрос оператору",
         "Красный шаг после слияния продолжает проход",
         ("красный шаг после слияния исчерпал предел трёх раундов "
          "доработки юнита — "
          "стоп и вопрос оператору",)),
        ("Раундов доработки юнита — не больше трёх за один запуск "
         "оркестратора.",
         "Раундов доработки юнита — без предела.",
         ("раундов доработки юнита — не больше трёх за один запуск "
          "оркестратора",)),
        ("Раунд доработки юнита не расходует счётчик трёх доработок на "
         "тикет.",
         "Раунд доработки юнита входит в счётчик трёх доработок.",
         ("раунд доработки юнита не расходует счётчик трёх доработок на "
          "тикет",)),
        ("Ссылки обзора при отказе ревью остаются",
         "Ссылки обзора при отказе ревью удаляются",
         ("ссылки обзора при отказе ревью остаются",)),
        ("Неподтверждённое завершение процесса шага и изменившаяся "
         "целевая ветка останавливают проход без сброса и задают вопрос "
         "оператору",
         "Неподтверждённое завершение возвращает целевую ветку к base",
         ("неподтверждённое завершение процесса шага и изменившаяся "
          "целевая ветка останавливают проход без сброса и задают "
          "вопрос оператору",)),
        ("Внешние действия проекта откат git не отменяет",
         "Внешние действия проекта откат git отменяет",
         ("внешние действия проекта откат git не отменяет",)),
    ):
        mutated = _mutate_text(text, old, new, count=0)
        assert _rule_errors(mutated, rules) == list(rules), (old, rules)

    mutated_ship = _mutate_text(
        ship,
        "Ручной `ship` без воркера останавливается и задаёт вопрос оператору",
        "Ручной `ship` без воркера продолжает проход", count=0)
    assert _rule_errors(mutated_ship, SHIP_RED_GATE_RULES) == [
        "ручной `ship` без воркера останавливается и задаёт вопрос оператору"]


REVIEW_STOP_ANCHORS = (
    "вопрос «вливать юнит?» задаётся один раз перед общим слиянием юнита",
    "флаг `review_before_merge: true` действует в любом установленном паке",
    "флаг действует в любом режиме ведения тикетов",
    "слияние идёт только после ответа «да»",
    "ответ «нет» останавливает проход без счётчика и сохраняет коммиты "
    "и строки статуса готовности",
    "доработка после «нет» идёт только по явной команде оператора",
    "оператор называет номер тикета",
    "проход снимает строку статуса этого тикета отдельным коммитом в "
    "ветку юнита",
    "режим после отказа ревью с новой сессией воркера сохраняется для "
    "раундов доработки тикета внутри ветки юнита",
    "мерж тикета он не возвращает",
    "ожидание ответа не ограничено",
    "прерывание оставляет worktree, ветку юнита и ссылки",
    "следующий проход находит существующий worktree юнита штатным "
    "состоянием и работает по пути",
    "вопрос «вливать юнит?» задаётся один раз перед общим слиянием "
    "юнита независимо от режима ведения тикетов",
)


def test_review_stop_and_modes_contract() -> None:
    """spec: docs/plans/post-merge-review.md#Г4 — флаг проекта действует
    в любом режиме: вопрос «вливать юнит?» один раз перед общим слиянием
    юнита; ответ «нет» останавливает проход и сохраняет коммиты и
    строки статуса готовности.
    spec: docs/plans/post-merge-review.md#Г5 — ответ «нет» не входит в
    счётчик доработок; доработка идёт только по команде оператора;
    прерывание оставляет worktree, ветку и ссылки."""
    text = SKILL.read_text("utf-8")
    assert _rule_errors(text, REVIEW_STOP_ANCHORS) == []

    diagrams = MERMAID_RE.findall(text)
    assert diagrams, "the orchestrator skill lost its diagrams"
    main = diagrams[0]
    assert "вливать юнит?" in main, \
        "the main diagram lost the unit review question"
    assert "ревью до слияния" in main.lower(), \
        "the main diagram lost the review gate"
    assert "Общее слияние юнита" in main
    for old, new in (
        ("Вопрос «вливать юнит?» задаётся один раз перед общим слиянием юнита",
         "Вопрос «вливать юнит?» задаётся на каждый тикет"),
        ("Слияние идёт только после ответа «да»", "Слияние идёт без ответа"),
        ("Ответ «нет» останавливает проход без счётчика и сохраняет коммиты и "
         "строки статуса готовности",
         "Ответ «нет» входит в счётчик доработок"),
        ("Доработка после «нет» идёт только по явной команде оператора",
         "Доработка после «нет» запускает воркера сама"),
        ("Режим после отказа ревью с новой сессией воркера сохраняется для "
         "раундов доработки тикета внутри ветки юнита",
         "Режим после отказа ревью возвращает мерж тикета"),
        ("Ожидание ответа не ограничено", "Ожидание ответа ограничено"),
        ("прерывание оставляет worktree, ветку юнита и ссылки",
         "прерывание сносит worktree и ветки"),
        ("Следующий проход находит существующий worktree юнита штатным "
         "состоянием и работает по пути",
         "Следующий проход входит в существующий worktree молча"),
        ("Вопрос «вливать юнит?» задаётся один раз перед общим слиянием "
         "юнита независимо от режима ведения тикетов",
         "Вопрос «вливать юнит?» задаётся только в режиме «весь юнит»"),
    ):
        mutated = _mutate_text(text, old, new, count=0)
        assert _rule_errors(mutated, REVIEW_STOP_ANCHORS) != [], (old, new)


# orchestrator-rework-sessions 01: a new worker session per round, one
# starter packet shared by rework and restart, and the retry path.
SESSION_ROLE_PHRASES = (
    "Воркер запускается новой сессией на каждый раунд",
    "начальная реализация",
    "каждая пачка находок доработки",
    "перезапуск после отклонения",
    "отдельный P3-раунд",
    "раунд после отказа ревью",
    "повтор после падения роли",
    "новая сессия ребёнка через новый вызов `spawn_role`",
    "Имя воркера новое",
    "`cwd` равен worktree юнита",
    "не `running` по `list_agents`",
    "Старой сессии не уходит `send_message`",
    "`interrupt_agent`",
    "одно окно `wait_agent` до 300000 мс",
    "проверкой `list_agents` после окна",
    "новый спавн запрещён",
    "`git status --porcelain` в worktree",
    "Исключение — только незакоммиченные файлы доказательств в "
    "`tickets/<slug>/` текущего тикета",
    "Кода и тестов среди них нет",
    "Незакоммиченные правки после обычного завершения",
    "не сбрасываются",
    "стоп и вопрос оператору",
    "сохраняют ветку и коммиты тикета",
    "Короткая поправка остаётся `send_message` в ту же сессию только "
    "внутри текущего наблюдения",
    "не больше двух на запуск",
    "Неудачная поправка или повторное отклонение запускает перезапуск",
    "сброс к последнему чистому коммиту",
    "Она идёт новой сессией с новым именем и тем же пакетом раунда",
    "не расходует счётчик доработок, признак отдельного P3-раунда и "
    "лимит перезапуска после отклонения",
    "Вторая неудача — стоп и вопрос оператору",
)
SESSION_GLOBAL_PHRASES = (
    "не сквозь новые запуски",
    "не больше одного на запуск оркестратора",
    "Стартовый пакет воркера",
)


def _session_round_diagram_errors(text: str) -> list[str]:
    diagrams = MERMAID_RE.findall(text)
    if not diagrams:
        return ["no main mermaid diagram"]
    main = diagrams[0]
    labels = _diagram_labels(main)
    edges = [match.groups() for match in EDGE_RE.finditer(main)]
    errors: list[str] = []
    limits = {node for node, label in labels.items()
              if "Доработок меньше 3?" in label}
    if not any(source in limits and "да" in edge
               and "новая сессия" in labels.get(target, "").lower()
               and "пакет" in labels.get(target, "").lower()
               for source, edge, target in edges):
        errors.append("the rework branch does not lead to a new worker")
    corrections = {node for node, label in labels.items()
                   if "Поправка: send_message" in label}
    restarts = {node for node, label in labels.items()
                if "Перезапуск воркера" in label}
    if not any(source in corrections and "не помогла" in edge.lower()
               and target in restarts
               for source, edge, target in edges):
        errors.append("the failed correction does not lead to a restart")
    if any(source in corrections and target not in restarts
           and "новая сессия" in labels.get(target, "").lower()
           for source, _edge, target in edges):
        errors.append("the failed correction bypasses the restart")
    if not any("новая сессия" in label.lower() and "пакет" in label.lower()
               for label in (labels.get(node, "") for node in restarts)):
        errors.append("the restart branch does not name the new session and "
                      "common packet")
    plain_edge = re.compile(r"\b([A-Za-z_]\w*)\s*-->\s*([A-Za-z_]\w*)")
    plain_edges = [match.groups() for match in plain_edge.finditer(main)]
    if not any(source in restarts
               and "воркер" in labels.get(target, "").lower()
               for source, target in plain_edges):
        errors.append("the restart branch does not continue to the worker")
    return errors


def test_session_per_round_contract() -> None:
    """spec: docs/plans/orchestrator-rework-sessions.md#Г1 — К1.2: новая
    сессия spawn_role на каждый раунд, новое имя,
    cwd worktree, статус прежнего не running и отсутствие send_message
    старой сессии, окно ожидания и стоп при running, стоп без сброса при
    незакоммиченных правках после обычного финиша, сохранение коммитов
    при доработке, отсутствие фразы «продолжаемая сессия»."""
    text = SKILL.read_text("utf-8")
    roles = _section(text, "Роли")
    assert _missing(roles, SESSION_ROLE_PHRASES) == []
    assert _missing(text, SESSION_GLOBAL_PHRASES) == []
    assert "продолжаемая сессия" not in _flat(text)
    assert _session_round_diagram_errors(text) == []

    dropped = _mutate_text(
        text,
        "новая сессия ребёнка через новый вызов `spawn_role`",
        "старая сессия через прежний вызов `spawn_role`")
    assert _missing(_section(dropped, "Роли"), SESSION_ROLE_PHRASES) != []
    no_correction = text.replace("    F -- не помогла --> RS\n", "", 1)
    assert no_correction != text
    assert _session_round_diagram_errors(no_correction) != []
    bypass = text.replace(
        "    F -- не помогла --> RS\n",
        "    F -- не помогла --> B\n", 1)
    assert bypass != text
    assert _session_round_diagram_errors(bypass) != []
    no_new_session = text.replace(
        "C -- да --> B[Воркер: новая сессия со стартовым пакетом]",
        "C -- да --> W", 1)
    assert no_new_session != text
    assert _session_round_diagram_errors(no_new_session) != []


PACKET_PHRASES = (
    "один стартовый пакет из пяти частей",
    "Полный текст тикета, спеки, «Рамок» и «Ограничений» в пакет не "
    "копируется",
    "файл тикета",
    "связанные пункты «Критерии готовности» по ссылкам критериев тикета",
    "разделы «Рамки» и «Ограничения»",
    "путь к worktree и базовый коммит `<base>` тикета",
    "`<base>` тикета — коммит начала этого тикета на общей ветке юнита",
    "а не `base` раздела «Шаг после слияния»",
    "последний коммит целевой ветки до слияния",
    "`git log --oneline <base>..HEAD`",
    "`git diff --stat <base>..HEAD`",
    "Оркестратор не вставляет их вывод в промпт",
    "воркер выполняет команды сам один раз",
    "Пачка находок текущего раунда — единственный инлайновый блок фактов",
    "строки `приоритет — файл:строка — суть находки — требуемый исход` "
    "для всех P1, P2 и P3",
    "падающие тесты, команда, код возврата, короткий текст ошибки и путь "
    "к логу",
    "имя гейта или шага, команда, фактический и ожидаемый `expect_exit` "
    "коды выхода, короткий хвост ошибки и путь к логу",
    "замечания оператора при отказе ревью",
    "пункты той же строковой формы",
    "Путь к отчёту панели или полному логу даётся только как справка при "
    "споре",
    "по умолчанию его не читают",
    "При повторе начального раунда часть 3 называет «начальная "
    "реализация тикета по указателям части 1»",
    "Реестр прошлых неудач",
    "по одной строке на прошлый раунд",
    "`раунд — что меняли — какой тест или гейт остался красным`",
    "поглощает прежний перечень уже проваленного",
    "пойманные отклонения и их исход",
    "проваленные тесты из отчёта механика",
    "незакрытые критерии спеки",
    "закрытые P1/P2 панели",
    "При повторе после падения роли строка реестра фиксирует падение или "
    "битый отчёт прежней сессии",
    "Чистый коммит определён в разделе «Наблюдение за воркером», "
    "подразделе «Перезапуск воркера»",
    "Перезапуск пишет evidence до сброса и восстанавливает запись после "
    "него",
    "Читать файлы, названные в пачке находок, и связанные тесты",
    "Не читать полный `git diff` ветки, старые логи прогонов и "
    "транскрипты прошлых раундов",
    "Проверять правку точечной командой теста или гейта из пачки находок",
    "Коммитить код и тесты в ветку worktree после каждой правки",
    "При наличии P3 в пачке находок воркер возвращает по каждому P3 один "
    "исход",
    "Используйте литералы `исправлено` или `не правим`",
    "Назовите причину: `не проблема` либо `вне рамок тикета`",
    "Не склонять литералы исходов",
    "Стартовый пакет не содержит полного `git diff`, полных отчётов "
    "панели, старых evidence и транскриптов",
)


def _starter_packet_errors(text: str) -> list[str]:
    section = _section(text, "Стартовый пакет воркера")
    if not section.strip():
        return ["no «Стартовый пакет воркера» section"]
    return _missing(section, PACKET_PHRASES)


def test_starter_packet_contract() -> None:
    """spec: docs/plans/orchestrator-rework-sessions.md#Г2 — К1.3:
    подраздел «Стартовый пакет воркера» несёт пять частей: указатели и
    `<base>` тикета с отличием от `base` шага после слияния, две команды
    без вставки их вывода, формы пачки четырёх источников, реестр прошлых
    неудач с поглощением прежнего перечня, правила чтения, точечной
    проверки и коммитов; запреты полного diff, полных отчётов и старых
    логов с транскриптами; мутации удаления части и возврата полного
    diff дают отказ."""
    text = SKILL.read_text("utf-8")
    assert _starter_packet_errors(text) == []
    assert text.count("\n## Стартовый пакет воркера\n") == 1

    no_registry = _mutate_text(
        text, "4. Реестр прошлых неудач", "4. Прочее")
    assert _starter_packet_errors(no_registry) != []
    full_diff = _mutate_text(
        text, "Не читать полный `git diff` ветки",
        "Читать полный `git diff` ветки")
    assert _starter_packet_errors(full_diff) != []
    packet_diff = _mutate_text(
        text, "Стартовый пакет не содержит полного `git diff`",
        "Стартовый пакет содержит полный `git diff`")
    assert _starter_packet_errors(packet_diff) != []
    no_operator_form = _mutate_text(
        text, "пункты той же строковой формы", "пункты")
    assert _starter_packet_errors(no_operator_form) != []
    no_p3_outcomes = _mutate_text(
        text,
        "При наличии P3 в пачке находок воркер возвращает по каждому P3 "
        "один исход",
        "Воркер возвращает исходы без правил")
    assert _starter_packet_errors(no_p3_outcomes) != []


RETRY_PHRASES = (
    "Воркер или механик завершил работу ошибкой или вернул пустой или "
    "битый отчёт",
    "Она идёт новой сессией с новым именем и тем же пакетом раунда",
    "Для начального раунда часть 3 называет «начальная реализация тикета "
    "по указателям части 1»",
    "Повтор не расходует счётчик доработок, признак отдельного P3-раунда "
    "и лимит перезапуска после отклонения",
    "Вторая неудача — стоп и вопрос оператору",
    "Пачка находок доработки, отдельный P3-раунд и раунд после отказа "
    "ревью сохраняют ветку и коммиты тикета",
)
RESTART_PACKET_PHRASES = (
    "Вход нового воркера — общий «Стартовый пакет воркера»",
    "Одно окно `wait_agent` до 300000 мс",
    "`list_agents` проверяется после окна",
    "Статус остался `running` или `interrupt_agent` недоступен и не "
    "подтвердил остановку",
    "без сброса и без нового спавна",
    "Перед сбросом снимите в evidence голову ветки, дифф, список "
    "неотслеживаемых файлов и историю отклонений",
    "сбросьте ветку и рабочее дерево к последнему чистому коммиту",
    "После сброса восстановить запись evidence",
    "Перезапусков воркера — не больше одного на запуск оркестратора",
)
PACKET_FAILURE_PHRASES = (
    "реестр прошлых неудач",
    "поглощает пойманные отклонения и их исход",
    "проваленные тесты из отчёта механика",
    "незакрытые критерии спеки",
    "закрытые P1/P2 панели",
)
SHORT_CORRECTION_PHRASES = (
    "Короткая поправка остаётся `send_message` в ту же сессию только "
    "внутри текущего наблюдения",
    "не больше двух на запуск",
)


def test_restart_and_retry_common_packet() -> None:
    """spec: docs/plans/orchestrator-rework-sessions.md#Г1 — К1.4:
    перезапуск после отклонения использует общий пакет после сброса к
    последнему чистому коммиту с evidence до и после сброса, доработка
    коммиты сохраняет.
    spec: docs/plans/orchestrator-rework-sessions.md#Г2 — К1.4: повтор
    после падения роли или битого отчёта идёт новой сессией с новым
    именем и тем же пакетом раунда вне счётчиков доработок, P3-раунда и
    перезапуска, вторая неудача — стоп и вопрос оператору; короткая
    поправка остаётся send_message внутри наблюдения до двух на запуск."""
    text = SKILL.read_text("utf-8")
    watch = _section(text, "Наблюдение за воркером")
    roles = _section(text, "Роли")
    packet = _section(text, "Стартовый пакет воркера")
    assert _missing(watch, RESTART_PACKET_PHRASES) == []
    assert _missing(watch, PACKET_FAILURE_PHRASES) == []
    assert _missing(roles, RETRY_PHRASES) == []
    assert _missing(
        packet, ("Остальные раунды пакета коммиты сохраняют",)) == []
    assert _missing(text, SHORT_CORRECTION_PHRASES) == []

    no_packet = _mutate_text(
        watch, "Вход нового воркера — общий «Стартовый пакет воркера»",
        "Вход нового воркера — тикет")
    assert _missing(no_packet, RESTART_PACKET_PHRASES) != []
    no_retry = _mutate_text(
        roles,
        "Она идёт новой сессией с новым именем и тем же пакетом раунда",
        "Она идёт прежней сессией")
    assert _missing(no_retry, RETRY_PHRASES) != []
    no_keep = _mutate_text(
        roles, "сохраняют ветку и коммиты тикета",
        "не сохраняют коммиты тикета")
    assert _missing(no_keep, RETRY_PHRASES) != []
    no_report = _mutate_text(
        roles, "вернул пустой или битый отчёт", "вернул пустой отчёт")
    assert _missing(no_report, RETRY_PHRASES) != []


# orchestrator-rework-sessions 02: the full panel batch, P3 outcomes and one
# separate P3 round outside the three-rework counter.
PANEL_BATCH_PHRASES = (
    "пачка панели содержит все P1, P2 и P3 одного прогона",
    "Пачка механика содержит все падения одного отчёта механика",
    "В пачку входят список падающих тестов, команда прогона, код "
    "возврата и короткий текст ошибки без длинного трейсбека",
    "Путь к полному логу входит в пачку",
    "Пачка проверок оркестратора содержит все красные гейты одного "
    "прогона",
    "Она включает красный шаг после слияния",
    "остаётся красным гейтом и отдельным раундом доработки юнита",
    "имя гейта или шага, команда, фактический и ожидаемый `expect_exit` "
    "коды, короткий хвост ошибки и путь к полному логу",
    "Разные этапы не смешиваются вручную в одну пачку находок",
    "По красному коду панель не запускается",
    "Панель — один прогон на тикет",
    "после правок по P1/P2 панель не перезапускается",
)


def _panel_rule_errors(text: str) -> list[str]:
    panel = _section(text, "Панель и проверки")
    errors = [] if panel.strip() else ["no «Панель и проверки» section"]
    errors.extend(_missing(panel, PANEL_BATCH_PHRASES))
    if "панель перезапускается" in _flat(panel).lower():
        errors.append("the panel is restarted after fixes")
    return errors


def test_panel_full_batch_and_sources() -> None:
    """spec: docs/plans/orchestrator-rework-sessions.md#Г3 — К2.2: полная
    пачка панели P1, P2 и P3, полные формы пачек механика и проверок с
    `expect_exit` и красным шагом после слияния в пределах трёх, запрет
    ручного смешения этапов, один прогон панели и незапуск панели по
    красному коду; старый якорь «P3 панели — триаж» удалён."""
    text = SKILL.read_text("utf-8")
    assert _panel_rule_errors(text) == []
    assert "P3 панели — триаж" not in _flat(text)


P3_OUTCOME_PHRASES = (
    "Исходы P3",
    "воркер возвращает по каждому P3 ровно один исход",
    "`исправлено` или `не правим`",
    "с причиной `не проблема` либо `вне рамок тикета`",
    "Команды исходов не склоняются",
    "Перед обработкой исходов оркестратор сам читает коммиты и дифф",
    "Исход `исправлено` он сверяет с коммитом и диффом в «Рамках» тикета",
    "исход `не проблема` — с «Рамками» и «Ограничениями»",
    "снимает без записи в реестр зацепок",
    "оформляет отдельным ишью",
    "со ссылкой на него в реестре зацепок по канону",
    "Изменение вне «Рамок» — отклонение по правилам наблюдения",
    "Молчаливого снятия нет",
    "при споре об исходе — правка в рамках, ишью либо вопрос оператору",
    "P3 автоприёмку не блокируют",
)
WORKER_REPORT_RULE = (
    "Отчёт воркера не доказательство: оркестратор читает коммиты и дифф сам")


def _p3_outcome_errors(text: str) -> list[str]:
    panel = _section(text, "Панель и проверки")
    errors = [] if panel.strip() else ["no «Панель и проверки» section"]
    errors.extend(_missing(panel, P3_OUTCOME_PHRASES))
    if "docs/decisions/ontoship-core.md" in _flat(panel):
        errors.append("the P3 outcome rule names the project canon path")
    if WORKER_REPORT_RULE not in _flat(text):
        errors.append("the worker report is not proof rule is missing")
    return errors


def test_p3_outcomes_and_orchestrator_verification() -> None:
    """spec: docs/plans/orchestrator-rework-sessions.md#Г3 — К2.3: исходы
    P3 `исправлено` и `не правим` с причинами `не проблема` и `вне рамок
    тикета` без склонения, проверка исходов оркестратором по коммитам,
    диффу, «Рамкам» и «Ограничениям», снятие `не проблема` без реестра
    зацепок, `вне рамок тикета` в ишью и реестр зацепок, запрет
    молчаливого снятия и отклонение при правках вне рамок; правило
    исходов P3 не ссылается на проектный путь канона."""
    text = SKILL.read_text("utf-8")
    assert _p3_outcome_errors(text) == []

    dropped = _mutate_text(
        text,
        "ровно один исход — `исправлено` или `не правим`",
        "ровно один исход — `исправлено`")
    assert _p3_outcome_errors(dropped) != []


PANEL_P3_ROUND_PHRASES = (
    "Панель с P1 или P2 передаёт воркеру новой сессии",
    "всю пачку находок панели, включая P3",
    "занимает одну из трёх доработок тикета",
    "Панель без P1 и P2, но с P3",
    "пока отдельного P3-раунда в этом запуске не было",
    "запускает отдельный P3-раунд",
    "Новая сессия идёт через новый вызов `spawn_role`",
    "с новым именем",
    "Её стартовый пакет несёт только пачку находок P3",
    "Отдельный P3-раунд идёт не больше одного на тикет за запуск "
    "оркестратора",
    "не входит в счётчик доработок: он вне счётчика трёх",
    "После завершения отдельного P3-раунда оркестратор ведёт наблюдение за "
    "воркером, затем идут механик и обычные проверки",
    "Далее проход идёт на автоприёмку без повторной панели и без второго "
    "отдельного P3-раунда",
    "P3 автоприёмку не блокируют",
    "Признак проведённого отдельного P3-раунда живёт в сессии "
    "оркестратора",
    "новый файл состояния не заводится",
)
P3_ROUND_LIMIT_PHRASES = (
    "Отдельный P3-раунд идёт вне этого счётчика",
    "не больше одного раза на тикет за запуск оркестратора",
    "не отменяет однократный отдельный P3-раунд",
)


def _p3_round_errors(text: str) -> list[str]:
    panel = _section(text, "Панель и проверки")
    limits = _section(text, "Лимиты доработок")
    errors = [] if panel.strip() else ["no «Панель и проверки» section"]
    errors.extend(_missing(panel, PANEL_P3_ROUND_PHRASES))
    errors.extend(_missing(limits, P3_ROUND_LIMIT_PHRASES))
    if "на тикет не больше трёх доработок" not in _flat(text):
        errors.append("the three-rework limit anchor is lost")
    return errors


def _p3_round_diagram_errors(text: str) -> list[str]:
    diagrams = MERMAID_RE.findall(text)
    if not diagrams:
        return ["no main mermaid diagram"]
    main = diagrams[0]
    labels = _diagram_labels(main)
    edges = [match.groups() for match in EDGE_RE.finditer(main)]
    plain = re.findall(r"\b([A-Za-z_]\w*)\s*-->\s*([A-Za-z_]\w*)", main)
    pairs = [(source, target) for source, _edge, target in edges] + plain
    errors: list[str] = []
    findings = {node for node, label in labels.items()
                if "Находки P1/P2" in label}
    p3_rounds = {node for node, label in labels.items()
                 if "P3-раунд" in label
                 and "новая сессия" in label.lower()}
    panels = {node for node, label in labels.items()
              if "панель, один прогон" in label.lower()}
    gates = {node for node, label in labels.items()
             if "проверки и гейты" in label.lower()}
    panels_done = {node for node, label in labels.items()
                   if "Панель уже была?" in label}
    acceptance = {node for node, label in labels.items()
                  if "Автоприёмка" in label}
    watch = {node for node, label in labels.items()
             if "наблюдение за воркером" in label.lower()}
    mechanics = {node for node, label in labels.items()
                 if "Механик" in label}
    reports = {node for node, label in labels.items()
               if "Я разобрал отчёт" in label}
    if not findings:
        errors.append("the main diagram lost the panel findings decision")
    if not p3_rounds:
        errors.append("the main diagram lost the separate P3 round node")
    if not any(source in findings and "нет P1/P2" in edge
               and "P3" in edge and "не был" in edge.lower()
               and target in p3_rounds
               for source, edge, target in edges):
        errors.append("the findings decision lacks the separate P3 round "
                      "branch")
    if not any(source in findings and edge.strip() == "да"
               and "Доработок меньше 3?" in labels.get(target, "")
               for source, edge, target in edges):
        errors.append("the findings decision lost the rework branch")
    if not any(source in findings and "нет p3" in edge.lower()
               and target in gates
               for source, edge, target in edges):
        errors.append("the findings decision lacks the no-P3 branch to checks")
    if not watch:
        errors.append("the main diagram lost the worker observation node")
    if not any(source in p3_rounds and target in watch
               for source, target in pairs):
        errors.append("the separate P3 round does not continue to worker "
                      "observation")
    if any(source in p3_rounds and target in gates
           for source, target in pairs):
        errors.append("the separate P3 round bypasses observation and goes "
                      "straight to checks")
    if any(source in p3_rounds and target in panels
           for source, target in pairs):
        errors.append("the separate P3 round returns to the panel")
    if any(source in p3_rounds and target in findings
           for source, target in pairs):
        errors.append("the separate P3 round returns to the findings "
                      "decision")
    if not any(source in watch and target in mechanics
               for source, target in pairs):
        errors.append("the observation no longer reaches the mechanic")
    if not any(source in mechanics and target in reports
               for source, target in pairs):
        errors.append("the mechanic no longer reaches the report review")
    if not any(source in panels_done and "да" in edge
               and target in gates
               for source, edge, target in edges):
        errors.append("the panel-done check no longer reaches the checks")
    if not any(source in gates and "чисто" in edge
               and target in acceptance
               for source, edge, target in edges):
        errors.append("the checks no longer reach acceptance")
    allowed = watch | mechanics | reports | gates | panels_done | acceptance
    seen = set(p3_rounds)
    frontier = set(p3_rounds)
    while frontier:
        following = {target for source, target in pairs
                     if source in frontier and target in allowed
                     and target not in seen}
        if not following:
            break
        seen |= following
        frontier = following
    if not (seen & acceptance):
        errors.append("the separate P3 round lacks a path to acceptance "
                      "through observation, mechanic and checks")
    for node in p3_rounds:
        label = labels[node]
        if "вне счётчика трёх" not in label or "P3" not in label:
            errors.append("the separate P3 round node loses its scope")
            break
    return errors


def test_p3_only_round_once_outside_counter() -> None:
    """spec: docs/plans/orchestrator-rework-sessions.md#Г3 — К2.4: панель с
    P1/P2 несёт P3 в общей доработке в счётчике трёх; панель только с P3
    запускает отдельный P3-раунд новой сессией ребёнка через `spawn_role`, не
    больше одного на тикет за запуск, вне счётчика трёх; после него идут
    проверки и автоприёмка без повторной панели и второго P3-раунда.
    spec: docs/plans/orchestrator-rework-sessions.md#Г4 — К2.4: признак
    отдельного P3-раунда живёт в сессии оркестратора без нового файла
    состояния; якорь «на тикет не больше трёх доработок» сохранён."""
    text = SKILL.read_text("utf-8")
    assert _p3_round_errors(text) == []
    assert _p3_round_diagram_errors(text) == []

    no_branch = _mutate_text(
        text, "H -- нет P1/P2, есть P3, P3-раунд не был --> B3",
        "H -- нет --> B3")
    assert _p3_round_diagram_errors(no_branch) != []
    back_to_panel = _mutate_text(text, "    B3 --> L\n", "    B3 --> P\n")
    assert _p3_round_diagram_errors(back_to_panel) != []
    bypass_watch = _mutate_text(text, "    B3 --> L\n", "    B3 --> G\n")
    assert _p3_round_diagram_errors(bypass_watch) != []


def test_p3_and_panel_mutations_redden() -> None:
    """spec: docs/plans/orchestrator-rework-sessions.md#Г3 — К2.5: потеря
    P3 из пачки панели, снятие предела единственности отдельного
    P3-раунда и разрешение повторной панели после правок краснят
    проверяющие функции; каждая мутация реально меняет текст."""
    text = SKILL.read_text("utf-8")
    assert _panel_rule_errors(text) == []
    assert _p3_round_errors(text) == []
    assert _p3_round_diagram_errors(text) == []

    lost_p3 = _mutate_text(
        text,
        "пачка панели содержит все P1, P2 и P3 одного прогона",
        "пачка панели содержит все P1 и P2 одного прогона")
    assert lost_p3 != text
    assert _panel_rule_errors(lost_p3) != []

    no_limit = _mutate_text(
        text,
        "не больше одного на тикет за запуск оркестратора",
        "без предела на тикет за запуск оркестратора")
    assert no_limit != text
    assert _p3_round_errors(no_limit) != []

    restarted_panel = _mutate_text(
        text, "панель не перезапускается", "панель перезапускается")
    assert restarted_panel != text
    assert _panel_rule_errors(restarted_panel) != []

    bypass_watch = _mutate_text(text, "    B3 --> L\n", "    B3 --> G\n")
    assert bypass_watch != text
    assert _p3_round_diagram_errors(bypass_watch) != []


# orchestrator-rework-sessions 03: the review refusal starts a new worker
# session and the separate limits are named with their scopes.
REVIEW_REFUSAL_PHRASES = (
    "Ответ «нет» останавливает проход без счётчика и сохраняет коммиты "
    "и строки статуса готовности",
    "Доработка после «нет» идёт только по явной команде оператора",
    "Оператор называет номер тикета",
    "Режим после отказа ревью с новой сессией воркера сохраняется для "
    "раундов доработки тикета внутри ветки юнита",
    "Мерж тикета он не возвращает",
    "Раунд после отказа ревью идёт новой сессией воркера через новый вызов "
    "`spawn_role` с новым именем",
    "общий «Стартовый пакет воркера»",
    "Замечания оператора входят частью 3",
    "пункты той же строковой формы",
    "Ветка, worktree и ссылки обзора сохраняются",
    "Этот раунд не входит в счётчик трёх доработок",
    "число таких раундов задаётся ответами оператора",
    "без повторной панели",
    "строка `Панель:` уже на месте",
    "Панель по новому проходу не перезапускается",
    "Ручной `ship` без воркера по-прежнему останавливается и задаёт "
    "вопрос оператору",
)
REVIEW_REFUSAL_GLOBAL_PHRASES = (
    "Ручной `ship` без воркера останавливается и задаёт вопрос оператору",
)


def _shortest_path(
        pairs: list[tuple[str, str]], start: str, goal: str,
        blocked: set[str]) -> list[str]:
    parent: dict[str, str | None] = {start: None}
    queue = [start]
    while queue:
        node = queue.pop(0)
        if node == goal:
            path: list[str] = []
            current: str | None = node
            while current is not None:
                path.append(current)
                current = parent[current]
            return path[::-1]
        for source, target in pairs:
            if source != node or target in parent or target in blocked:
                continue
            parent[target] = node
            queue.append(target)
    return []


def _review_refusal_diagram_errors(text: str) -> list[str]:
    diagrams = MERMAID_RE.findall(text)
    if not diagrams:
        return ["no main mermaid diagram"]
    main = diagrams[0]
    labels = _diagram_labels(main)
    edges = [match.groups() for match in EDGE_RE.finditer(main)]
    plain = re.findall(r"\b([A-Za-z_]\w*)\s*-->\s*([A-Za-z_]\w*)", main)
    pairs = [(source, target) for source, _edge, target in edges] + plain
    errors: list[str] = []
    refusals = {node for node, label in labels.items()
                if "Ответ «нет»" in label}
    workers = {node for node, label in labels.items()
               if "новая сессия" in label.lower()
               and "пакет" in label.lower()
               and "замечаниями оператора" in label.lower()}
    observations = {node for node, label in labels.items()
                    if "наблюдение за воркером" in label.lower()}
    gates = {node for node, label in labels.items()
             if "проверки и гейты" in label.lower()}
    acceptance = {node for node, label in labels.items()
                  if "Автоприёмка" in label}
    questions = {node for node, label in labels.items()
                 if "вливать юнит?" in label.lower()}
    panels = {node for node, label in labels.items()
              if "панель, один прогон" in label.lower()}
    findings = {node for node, label in labels.items()
                if "Находки P1/P2" in label}
    panel_done = {node for node, label in labels.items()
                  if "Панель уже была?" in label}
    reviews = {node for node, label in labels.items()
               if "Ревью до слияния" in label}
    if not refusals:
        errors.append("the main diagram lost the review refusal node")
    if not workers:
        errors.append("the review refusal lacks a new worker session node")
    if not questions:
        errors.append("the main diagram lost the unit review question")
    if not any(source in refusals for source, _target in pairs):
        errors.append("the review refusal node is a dead end")
    if not any(source in refusals and target in workers
               for source, target in pairs):
        errors.append("the review refusal does not lead to the new worker")
    if not any(source in workers and target in observations
               for source, target in pairs):
        errors.append("the new worker session does not go to observation")
    if not any(source in panel_done and "да" in edge and target in gates
               for source, edge, target in edges):
        errors.append("the panel-done check no longer reaches the checks")
    if not any(source in gates and "чисто" in edge and target in acceptance
               for source, edge, target in edges):
        errors.append("the checks no longer reach acceptance")
    blocked = panels | findings

    def reaches(starts: set[str], goals: set[str]) -> bool:
        seen = set(starts)
        frontier = set(starts)
        while frontier:
            following = {target for source, target in pairs
                         if source in frontier and target not in seen
                         and target not in blocked}
            if following & goals:
                return True
            seen |= following
            frontier = following
        return bool(starts & goals)

    if not reaches(acceptance, reviews):
        errors.append("auto-acceptance no longer reaches the review gate")
    if not any(source in reviews and "да" in edge and target in questions
               for source, edge, target in edges):
        errors.append("the review gate no longer asks «вливать юнит?»")
    if any(source in (refusals | workers)
           and target in (panels | findings) for source, target in pairs):
        errors.append("the review refusal or new worker shortcuts directly "
                      "to the panel or findings")
    for start in refusals:
        for goal in questions:
            path = _shortest_path(pairs, start, goal, blocked)
            if not path:
                errors.append("the review refusal has no return path to the "
                              "review question")
                continue
            if not any(node in workers for node in path):
                errors.append("the return path bypasses the new worker")
            if not any(node in gates for node in path):
                errors.append("the return path bypasses the checks")
            if not any(node in acceptance for node in path):
                errors.append("the return path bypasses auto-acceptance")
            if not any(labels.get(node, "") == "Панель уже была?"
                       for node in path):
                errors.append("the return path bypasses the panel-done check")
    return errors


def _review_refusal_errors(text: str) -> list[str]:
    section = _section(text, "Ссылки обзора и ревью до слияния")
    if not section.strip():
        return ["no «Ссылки обзора и ревью до слияния» section"]
    errors = _missing(section, REVIEW_REFUSAL_PHRASES)
    errors.extend(_review_refusal_diagram_errors(text))
    return errors


def test_review_refusal_new_session_loop() -> None:
    """spec: docs/plans/orchestrator-rework-sessions.md#Г4 — К3.2: ответ
    «нет» на вопрос о слиянии юнита сохраняет коммиты и статусы, доработка
    идёт только по команде оператора; режим после отказа ревью с новой
    сессией воркера через новый вызов `spawn_role` с общим стартовым
    пакетом и замечаниями оператора частью 3 сохраняется для тикета, но
    не возвращает мерж тикета; ветка, worktree и ссылки обзора
    сохраняются; раунд вне счётчика трёх; путь `RN` через нового воркера,
    проверки и автоприёмку без повторной панели доходит до вопроса
    «вливать юнит?»; остановка ручного `ship` вопросом оператору
    сохранена."""
    text = SKILL.read_text("utf-8")
    assert _review_refusal_errors(text) == []
    assert _missing(text, REVIEW_REFUSAL_GLOBAL_PHRASES) == []

    no_exit = _mutate_text(
        text, "RN -- явная команда оператора --> BR",
        "RN -- явная команда оператора --> RN")
    assert no_exit != text
    assert _review_refusal_errors(no_exit) != []

    dropped_counter = _mutate_text(
        text,
        "Ответ «нет» останавливает проход без счётчика и сохраняет коммиты "
        "и строки статуса готовности",
        "Ответ «нет» останавливает проход")
    assert dropped_counter != text
    assert _review_refusal_errors(dropped_counter) != []

    same_session = _mutate_text(
        text,
        "Раунд после отказа ревью идёт новой сессией воркера",
        "Раунд после отказа ревью продолжает в ту же сессию воркера")
    assert same_session != text
    assert _review_refusal_errors(same_session) != []

    counted = _mutate_text(
        text, "не входит в счётчик трёх доработок",
        "входит в счётчик трёх доработок")
    assert counted != text
    assert _review_refusal_errors(counted) != []

    shortcut = _mutate_text(
        text, "RN -- явная команда оператора --> BR",
        "RN --> P\n    RN -- явная команда оператора --> BR")
    assert shortcut != text
    assert _review_refusal_errors(shortcut) != []


LIMIT_SCOPE_PHRASES = (
    "Красный прогон, красный гейт и P1/P2 панели",
    "на тикет не больше трёх доработок",
    "счётчик включает эти три причины",
    "Четвёртой доработки нет",
    "не отменяет однократный отдельный P3-раунд",
    "Счётчик живёт в сеансе; новый запуск начинает счёт заново",
    "новый файл состояния не заводится",
    "Предел действует на запуск, не сквозь новые запуски — принятый риск",
    "Отдельный P3-раунд идёт вне этого счётчика",
    "не больше одного раза на тикет за запуск оркестратора",
    "Перезапуск после отклонения идёт не больше одного на запуск "
    "оркестратора",
    "Второй — стоп и вопрос оператору",
    "Короткая поправка — `send_message` в ту же сессию воркера внутри "
    "текущего наблюдения",
    "не больше двух коротких поправок на запуск оркестратора",
    "вне счётчика доработок",
    "Общий потолок сессий не вводится",
    "до шести сессий воркера",
    "1 начальная + 3 доработки + 1 отдельный P3-раунд + "
    "1 перезапуск после отклонения",
    "не считая одной повторной попытки после падения роли",
)
REPORT_ROUND_COUNTERS = (
    "число отдельных P3-раундов и раундов после отказа ревью",
)


def _limit_scope_errors(text: str) -> list[str]:
    limits = _section(text, "Лимиты доработок")
    if not limits.strip():
        return ["no «Лимиты доработок» section"]
    errors = _missing(limits, LIMIT_SCOPE_PHRASES)
    report = _section(text, EVAL_SECTION)
    errors.extend(_missing(report, REPORT_ROUND_COUNTERS))
    return errors


def test_separate_limits_scopes_and_sum() -> None:
    """spec: docs/plans/orchestrator-rework-sessions.md#Г4 — К3.3: четыре
    отдельных предела с их областями — три доработки на тикет с тремя
    причинами канона и сбросом новым запуском, один отдельный P3-раунд на
    тикет за запуск, один перезапуск после отклонения на запуск, две
    короткие поправки `send_message` на запуск; общего потолка сессий нет;
    расчёт до шести сессий воркера на тикет за запуск без отказов ревью с
    оговоркой о повторной попытке после падения роли; отчёт называет
    новые счётчики."""
    text = SKILL.read_text("utf-8")
    assert _limit_scope_errors(text) == []
    assert _missing(text, ("на тикет не больше трёх доработок",
                           "Четвёртой доработки нет")) == []

    no_cap = _mutate_text(
        text, "Общий потолок сессий не вводится",
        "Общий потолок сессий вводится")
    assert no_cap != text
    assert _limit_scope_errors(no_cap) != []

    no_short = _mutate_text(
        text, "не больше двух коротких поправок на запуск оркестратора",
        "без предела коротких поправок на запуск оркестратора")
    assert no_short != text
    assert _limit_scope_errors(no_short) != []

    no_restart_limit = _mutate_text(
        text,
        "Перезапуск после отклонения идёт не больше одного на запуск "
        "оркестратора",
        "Перезапуск после отклонения идёт без предела")
    assert no_restart_limit != text
    assert _limit_scope_errors(no_restart_limit) != []

    no_report = _mutate_text(
        text, "число отдельных P3-раундов и раундов после отказа ревью",
        "число доработок")
    assert no_report != text
    assert _limit_scope_errors(no_report) != []


# --- flow roles: architect, UI tester and the canon order (specialist-roles-flow 01) ---

ORCHESTRATOR_ARCHITECT_PHRASES = (
    "маршрут `architect`",
    "споре о границе",
    "сомнении ревью о смешении ответственности",
    "выходе правки за границу тикета",
    "тикет, диапазон diff, исходные границы, вопрос или находка ревью "
    "и путь worktree",
    "решение в утверждённых границах или эскалацию оператору",
    "архитектор не пишет код и не заменяет критика и ревью-панель",
    "отсутствие маршрута роли, раздела «граница» у тикета или решения "
    "архитектора по возникшему спору останавливает проход",
    "на обычном тикете без спора архитектор не вызывается",
    "`nn-evidence/architect-decision.md`",
)
ORCHESTRATOR_UI_PHRASES = (
    "запускайте роль `ui-tester`",
    "при наличии `nn-ui-scenario.md`",
    "после базового прогона тестов и до панели ревью",
    "без сценария ui-проход не создаётся",
    "маршрут `ui-tester`",
    "только при наличии `nn-ui-scenario.md`",
    "отсутствие маршрута в этот момент останавливает ui-тикет",
    "протокол ui-прохода `nn-evidence/ui-pass.md`",
    "фактическими действиями, наблюдениями, расхождениями, артефактами и "
    "вердиктом по каждому пункту",
    "реальный клиент",
    "координатными мышью и клавиатурой без селекторов",
    "осмотр идёт по изображению экрана",
    "`browser_run_code_unsafe` только с `page.mouse` и `page.keyboard`",
    "`browser_take_screenshot`",
    "запретом селекторов, api, сети и боевых данных",
    "автоматическое прокликивание",
    "вызовы api и чтение дерева элементов не засчитываются как ручной проход",
    "`$dsh_home/ontoship/routes.log`",
    "полем `session`",
    "`session.v*.jsonl.zstd`",
    "`docs/reference/dsh-session-probe.md`",
    "без протокола ui-прохода ui-тикет не принимается",
    "правка после панели, меняющая пункт ui-сценария, запускает перепроверку "
    "этого пункта до merge",
)
ORCHESTRATOR_ORDER_PHRASES = (
    "панель ревью идёт до проверок dev/prod и механических гейтов",
    "дефект ui-прохода входит в источник «проверки оркестратора»",
    "в записи пачки вместо `expect_exit`",
    "пункт протокола",
    "в счётчике считается красным гейтом",
)


def _architect_errors(text: str) -> list[str]:
    section = _section(text, "Архитектор")
    errors = [] if section.strip() else ["no «Архитектор» section"]
    errors.extend(_missing(section.lower(),
                           tuple(phrase.lower()
                                 for phrase in ORCHESTRATOR_ARCHITECT_PHRASES)))
    init = _section(text, "INIT")
    flat_init = _flat(init).lower()
    errors.extend(phrase for phrase in (
        "`architect`",
        "маршрут `architect`",
        "панель раскладок",
    ) if phrase not in flat_init)
    return errors


def _ui_tester_errors(text: str) -> list[str]:
    section = _section(text, "UI-тестер")
    errors = [] if section.strip() else ["no «UI-тестер» section"]
    errors.extend(_missing(section.lower(),
                           tuple(phrase.lower()
                                 for phrase in ORCHESTRATOR_UI_PHRASES)))
    init = _section(text, "INIT")
    flat_init = _flat(init).lower()
    for phrase in ("`ui-tester`", "`nn-ui-scenario.md`",
                   "`nn-ui-scenario.md` — сценарий, не тикет"):
        if phrase not in flat_init:
            errors.append(f"init: missing {phrase!r}")
    return errors


def _order_errors(text: str) -> list[str]:
    errors: list[str] = []
    panel = _flat(_section(text, "Панель и проверки")).lower()
    for phrase in ORCHESTRATOR_ORDER_PHRASES:
        if phrase not in panel:
            errors.append(f"panel: missing order phrase {phrase!r}")
    acceptance = _flat(_section(text, "Автоприёмка")).lower()
    if "без протокола ui-прохода ui-тикет не принимается" not in acceptance:
        errors.append("autoship: the UI protocol stop is missing")
    if "протокол ui-прохода" not in acceptance:
        errors.append("autoship: the UI protocol is not in the green contour")
    limits = _flat(_section(text, "Лимиты доработок")).lower()
    if "дефект ui-прохода" not in limits:
        errors.append("limits: the UI defect is not a red gate")

    diagrams = MERMAID_RE.findall(text)
    if not diagrams:
        return errors + ["no main mermaid diagram"]
    main = diagrams[0]
    labels = _diagram_labels(main)
    edges = [match.groups() for match in EDGE_RE.finditer(main)]
    plain = re.findall(r"\b([A-Za-z_]\w*)\s*-->\s*([A-Za-z_]\w*)", main)
    pairs = [(source, target) for source, _edge, target in edges] + plain
    panels = {node for node, label in labels.items()
              if "панель, один прогон" in label.lower()}
    gates = {node for node, label in labels.items()
             if "проверки и гейты" in label.lower()}
    ui = {node for node, label in labels.items()
          if "ui-тестер" in label.lower() and "ui-сценари" in label.lower()}
    panel_done = {node for node, label in labels.items()
                  if "Панель уже была?" in label}
    mechanics = {node for node, label in labels.items()
                 if "Механик" in label}
    findings = {node for node, label in labels.items()
                if "Находки P1/P2" in label}
    acceptance = {node for node, label in labels.items()
                  if "Автоприёмка" in label}
    if not ui:
        errors.append("the main diagram lost the UI pass node")
    if not panels:
        errors.append("the main diagram lost the panel node")
    if not gates:
        errors.append("the main diagram lost the checks node")
    if not any(source in ui and target in panels for source, target in pairs):
        errors.append("the UI pass does not continue to the panel")
    if not any(source in panel_done and "да" in edge and target in gates
               for source, edge, target in edges):
        errors.append("the panel-done check no longer continues to checks")
    if not any(source in panel_done and "нет" in edge and target in ui
               for source, edge, target in edges):
        errors.append("the panel-done check no longer starts the UI pass")
    def reaches(starts: set[str], goals: set[str]) -> bool:
        seen = set(starts)
        frontier = set(starts)
        while frontier:
            following = {target for source, target in pairs
                         if source in frontier and target not in seen}
            if following & goals:
                return True
            seen |= following
            frontier = following
        return bool(starts & goals)

    if not reaches(mechanics, ui):
        errors.append("the base test run no longer reaches the UI pass")
    if not any(source in findings and target in gates for source, target in pairs):
        errors.append("the panel findings no longer reach the checks")
    if not any(source in gates and "чисто" in edge and target in acceptance
               for source, edge, target in edges):
        errors.append("the checks no longer reach auto-acceptance")
    if any(source in gates and target in (ui | panels)
           for source, target in pairs):
        errors.append("the checks bypass the panel and reach the UI pass or panel")
    return errors


def test_architect_contract() -> None:
    """spec: docs/plans/specialist-roles-flow.md#Г3 — оркестратор проверяет
    маршрут `architect` на старте юнита, передаёт архитектору тикет,
    диапазон diff, исходные границы, вопрос или находку ревью и путь
    worktree при споре, сомнении ревью и выходе за границу,
    останавливается без маршрута, «Границы» или решения и не вызывает
    роль на обычном тикете; проверка маршрута стоит в разделе INIT."""
    text = SKILL.read_text("utf-8")
    assert _architect_errors(text) == []
    assert "маршрут `architect`" in _flat(
        _section(text, "INIT")).lower()
    mutated = _mutate_text(
        text, "маршрут `architect`", "маршрут роли")
    assert _architect_errors(mutated) != []
    assert "маршрут `architect`" not in _flat(
        _section(mutated, "INIT")).lower()
    assert "маршрут `architect`" in _flat(
        _section(mutated, "Архитектор")).lower()
    mutated = _mutate_text(
        text, "тикет, диапазон diff, исходные границы, вопрос или находка "
        "ревью и путь worktree", "тикет и дифф")
    assert _architect_errors(mutated) != []


def test_ui_tester_and_order_contract() -> None:
    """spec: docs/plans/specialist-roles-flow.md#Г5 — UI-тикет без
    протокола не принимается, дефект входит в источник «проверки
    оркестратора» и считается красным гейтом, UI-проход идёт после
    базового прогона тестов и до панели, панель — до проверок dev/prod и
    механических гейтов; правка после панели запускает перепроверку
    пункта UI-сценария до merge. Маршрут `ui-tester` проверяется только
    при наличии сценария; `NN-ui-scenario.md` не считается тикетом;
    журнал вызовов сверяется по `routes.log` и журналу сессии."""
    text = SKILL.read_text("utf-8")
    assert _ui_tester_errors(text) == []
    assert _order_errors(text) == []

    mutated = _mutate_text(
        text, "панель ревью идёт до проверок dev/prod и механических гейтов",
        "проверки dev/prod и механические гейты идут до панели ревью")
    assert _order_errors(mutated) != []
    mutated = _mutate_text(
        text, "`nn-ui-scenario.md` — сценарий, не тикет",
        "`nn-ui-scenario.md` — обычный тикет")
    assert _ui_tester_errors(mutated) != []
    mutated = _mutate_text(
        text, "без протокола ui-прохода ui-тикет не принимается",
        "ui-тикет принимается и без протокола")
    assert _ui_tester_errors(mutated) != []


# --- unit-worktree 01: unit status, next ticket, lock contract ---

UNIT_STATUS_CARRIERS = (
    SHIP_SKILL,
    SKILL,
    *test_canon_sync.METHOD_CARRIERS,
)
STATUS_READY = "Статус: принят <дата>"
STATUS_NEXT_TICKET_ANCHORS = (
    "минимальный `NN` среди файлов `NN-*.md`",
    "`NN-*.md` (кроме `00-*` и `NN-ui-scenario.md`) без строки `статус:`",
    "без строки `статус:`",
    "у которого каждый номер из `блокеры:` имеет строку "
    "`статус: принят <дата>` или `статус: влит <дата>`",
    "каждый номер из `блокеры:` имеет строку `статус: принят <дата>` или "
    "`статус: влит <дата>`",
    "`блокеры: нет` готово всегда",
    "тикет с любой из этих двух строк завершён внутри юнита",
    "строка `статус: принят <дата>` фиксирует автоприёмку исполнения "
    "тикета, а не приёмку нарезки оператором",
    "пока юнит не слит в `main`, строки статуса готовности живут коммитами "
    "в ветке юнита",
    "рабочее дерево основного checkout их не содержит",
    "до общего слияния читается из worktree юнита, а не из основного "
    "checkout",
)


def _unit_flat(text: str) -> str:
    return re.sub(r"\s+", " ", text).lower()


def _status_next_ticket_errors(text: str) -> list[str]:
    flat = _unit_flat(text)
    errors = [f"unit status rule lost {anchor!r}"
              for anchor in STATUS_NEXT_TICKET_ANCHORS
              if _unit_flat(anchor) not in flat]
    if STATUS_READY not in text:
        errors.append("unit status literal `Статус: принят <дата>` is missing")
    return errors


def test_unit_worktree_status_and_next_ticket() -> None:
    """spec: docs/plans/unit-worktree.md#Г2 — машинный литерал статуса
    готовности в четырёх носителях; следующий тикет — минимальный `NN` без
    строки `Статус:` с блокерами в статусах готовности или слияния;
    состояние читается из worktree юнита; пересказ без литерала и «блокер
    только влит» краснят проверку.
    """
    for carrier in UNIT_STATUS_CARRIERS:
        text = carrier.read_text("utf-8")
        assert _status_next_ticket_errors(text) == [], (
            carrier, _status_next_ticket_errors(text))

        paraphrased = text.replace(
            STATUS_READY, "тикет принят после проверок")
        assert paraphrased != text
        assert _status_next_ticket_errors(paraphrased) != [], carrier

        only_merged = _mutate_text(
            text,
            "`Статус: принят <дата>` или `Статус: влит <дата>`",
            "`Статус: влит <дата>`", count=0)
        assert _status_next_ticket_errors(only_merged) != [], carrier

        without_exclusions = _mutate_text(
            text,
            "`NN-*.md` (кроме `00-*` и `NN-ui-scenario.md`) без строки "
            "`Статус:`",
            "`NN-*.md` без строки `Статус:`", count=0)
        assert _status_next_ticket_errors(without_exclusions) != [], carrier

        split_condition = _mutate_text(
            text,
            "у которого каждый номер из `Блокеры:` имеет строку",
            "У такого тикета каждый номер из `Блокеры:` имеет строку",
            count=0)
        assert _status_next_ticket_errors(split_condition) != [], carrier


LOCK_ANCHORS = (
    "проход — одна основная сессия оркестратора или один запуск ручного "
    "`/ship`",
    "дочерние сессии воркера, механика и панели проходами не считаются",
    "`git worktree lock --reason` с причиной `ontoship-unit:<slug>`",
    "держится непрерывно между тикетами и остановками до уборки на закрытии "
    "или снятии юнита",
    "защищает worktree юнита от штатной уборки каталога хостом при "
    "архивации сессий",
    "поле `locked` в `git worktree list --porcelain`",
    "без поля `locked` проход ставит наш замок",
    "замок с причиной `ontoship-unit:<slug>` не снимается",
    "новый отдельный запуск входит в работу с существующим worktree только "
    "по подтверждению оператора",
    "замок с другой причиной — стоп с причиной и вопросом оператору без "
    "снятия чужого замка",
    "`git worktree unlock` вызывается только сразу перед "
    "`git worktree remove` при уборке юнита",
)


def _lock_errors(text: str) -> list[str]:
    flat = _unit_flat(text)
    return [f"unit worktree lock rule lost {anchor!r}"
            for anchor in LOCK_ANCHORS if anchor not in flat]


def test_unit_worktree_lock_contract() -> None:
    """spec: docs/plans/unit-worktree.md#Г6 — замок git с причиной
    `ontoship-unit:<slug>` держится непрерывно до уборки юнита, различает
    отсутствие замка, наш и чужой замок, `unlock` стоит только перед
    `remove`, дочерние роли проходами не считаются.
    """
    for carrier in UNIT_STATUS_CARRIERS:
        text = carrier.read_text("utf-8")
        assert _lock_errors(text) == [], (carrier, _lock_errors(text))

        paused = _mutate_text(
            text,
            "держится непрерывно между тикетами и остановками до уборки на "
            "закрытии или снятии юнита",
            "снимается на каждой паузе между тикетами")
        assert _lock_errors(paused) != [], carrier

        captured = _mutate_text(
            text,
            "замок с другой причиной — стоп с причиной и вопросом оператору "
            "без снятия чужого замка",
            "замок с другой причиной снимается и захватывается")
        assert _lock_errors(captured) != [], carrier


# --- unit-worktree 02: modes, post-merge limit, no per-ticket merge ---

UNIT_MODE_ANCHORS = (
    "по умолчанию оркестратор ведёт весь юнит.",
    "если все тикеты уже в статусе готовности, общее слияние юнита "
    "ещё не выполнено",
    "это не остановка «нет исполнимого тикета»",
    "оркестратор идёт к рубежу общего слияния юнита",
    "явный режим одного тикета и ручной `/ship` ведут один минимальный "
    "готовый тикет до статуса готовности и останавливаются без мержа.",
    "ручной `/ship` в состоянии всех готовых тикетов сообщает об этом и "
    "не сливает.",
    "красный шаг после слияния — красный гейт и отдельный раунд доработки "
    "юнита.",
    "раунд идёт новой сессией воркера в ветку юнита без снятия строк "
    "статуса готовности тикетов.",
    "раунд доработки юнита не расходует счётчик трёх доработок на тикет.",
    "раундов доработки юнита — не больше трёх за один запуск оркестратора.",
    "при исчерпании трёх раундов проход останавливается и задаёт вопрос "
    "оператору.",
    "`main` на `merge-base`.",
    "ветка и worktree юнита с коммитами и строками статуса готовности "
    "сохранены.",
    "`unit:` остаётся `open`.",
    "доработка после «нет» идёт только по явной команде оператора",
    "оператор называет номер тикета",
    "проход снимает строку статуса этого тикета отдельным коммитом в "
    "ветку юнита",
    "вопрос «вливать юнит?» задаётся один раз перед общим слиянием юнита "
    "независимо от режима ведения тикетов.",
    "прерывание между общим слиянием и записью статусов `влит` "
    "проверяется по ссылке `merge-tip`",
    "если `merge-tip` уже предок `main`, проход проверяет запись статусов",
    "пока статусы не записаны, проход задаёт вопрос оператору",
    "повторного общего слияния проход не выполняет",
)
UNIT_MODE_SHIP_ANCHORS = (
    "ручной `/ship` ведёт один тикет до строки статуса готовности и "
    "останавливается без мержа.",
    "ручной `/ship` в состоянии всех готовых тикетов сообщает об этом и "
    "не сливает.",
)


def test_unit_modes_postmerge_limit_and_no_branch() -> None:
    """spec: docs/plans/unit-worktree.md#Г4 — отдельный предел доработки
    юнита: не больше трёх раундов за запуск, без снятия статусов и без
    расхода счётчика трёх на тикет; стоп при исчерпании сохраняет
    worktree и `unit: open`.
    spec: docs/plans/unit-worktree.md#Г6 — режим по умолчанию «весь
    юнит», все готовые тикеты ведут на рубеж общего слияния (мутация
    стопа «нет тикета» краснеет), ручной `/ship` и явный один тикет
    останавливаются без мержа; ответ «нет» сохраняет коммиты и статусы,
    доработка тикета идёт только по команде оператора; прерывание по
    `merge-tip` не повторяет слияние."""
    text = SKILL.read_text("utf-8")
    assert _rule_errors(text, UNIT_MODE_ANCHORS) == []
    assert _rule_errors(SHIP_SKILL.read_text("utf-8"),
                        UNIT_MODE_SHIP_ANCHORS) == []

    stopped = _mutate_text(
        text,
        "Это не остановка «нет исполнимого тикета».",
        "Это остановка «нет исполнимого тикета».")
    assert stopped != text
    assert _rule_errors(stopped, UNIT_MODE_ANCHORS) != [], \
        "the stop on no executable ticket must redden the unit frontier"

    frontier_stop = _mutate_text(
        text,
        "Тогда оркестратор идёт к рубежу общего слияния юнита.",
        "Тогда оркестратор останавливается на «нет исполнимого тикета».")
    assert frontier_stop != text
    assert _rule_errors(frontier_stop, UNIT_MODE_ANCHORS) != [], \
        "a stop instead of the unit merge frontier must redden the rule"

    before_merge = _mutate_text(
        text,
        "ведут один минимальный готовый тикет до статуса готовности",
        "ведут один минимальный готовый тикет до слияния")
    assert before_merge != text
    assert _rule_errors(before_merge, UNIT_MODE_ANCHORS) != [], \
        "a single-ticket pass that reaches the merge must redden the rule"

    with_merge = _mutate_text(
        text,
        "останавливаются без мержа.",
        "останавливаются с мержем.")
    assert with_merge != text
    assert _rule_errors(with_merge, UNIT_MODE_ANCHORS) != [], \
        "a single-ticket pass that merges must redden the rule"

    unit_mode_question = _mutate_text(
        text,
        "независимо от режима ведения тикетов.",
        "только в режиме «весь юнит».")
    assert unit_mode_question != text
    assert _rule_errors(unit_mode_question, UNIT_MODE_ANCHORS) != [], \
        "binding the unit question to the unit mode must redden the rule"

    no_limit = _mutate_text(
        text,
        "Раундов доработки юнита — не больше трёх за один запуск "
        "оркестратора.",
        "Раундов доработки юнита — без предела.", count=0)
    assert no_limit != text
    assert _rule_errors(no_limit, UNIT_MODE_ANCHORS) != []
