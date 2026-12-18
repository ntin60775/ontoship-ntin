"""Contract for the orchestrator skill (orchestrator-role tickets 01–02).

The bundle must be discoverable as ``<root>/orchestrator/SKILL.md`` and carry
the entry slice: the application phrase, INIT reading of the unit state, the
summary, the stops of a non-executable step and the expected role set with
its gaps. It also carries the ticket loop: roles and delegation, worktree
isolation, one panel run, auto-acceptance, the report and both diagrams.

spec: docs/plans/orchestrator-role.md#Г1 — скилл-бандл и команда в ядре
spec: docs/plans/orchestrator-role.md#Г2 — INIT, сводка и готовность
spec: docs/plans/orchestrator-role.md#Г3 — роли, делегирование и изоляция
spec: docs/plans/orchestrator-role.md#Г4 — петля, предел и отчёт
spec: docs/plans/orchestrator-role.md#Г5 — схемы как носитель скилла
"""
from __future__ import annotations

import re
from pathlib import Path

import test_install
import test_skill_init

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "orchestrator" / "SKILL.md"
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
    "последний влитый тикет",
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
    "тихого входа",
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
    for phrase in ("Занятое имя worktree или ветки", "без `Статус:`",
                   "вопрос оператору", "без пропуска и подмены"):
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
    "`spawn_batch_begin`",
    "`spawn_batch_end`",
    "`roles_check`",
    "`dsh-ontoship`",
    "Роль пака — из манифеста установленного пака",
    "одна повторная попытка",
    "`send_message`",
    "продолжаемая сессия",
    "`cwd`",
    "внутри пачки",
)
ISOLATION_PHRASES = (
    "Имя ветки и каталога выводится из юнита и номера тикета",
    "`enter_worktree`",
    "`from` = tip целевой ветки",
    "`WORKTREE_ALREADY_EXISTS`",
    "`repositoryRoot`",
    "`baseCommit`",
    "`.agents/skills`",
    "ссылки `.agents/skills` от `repositoryRoot`",
    "Целевая ветка не меняется до автоприёмки",
    "коммитит код и тесты в ветку worktree",
    "строка `Статус: влит <дата>`",
    "`exit_worktree`",
    "`git worktree remove <path>`",
    "удаление слитой ветки",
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
    "Предел действует на запуск, не сквозь перезапуски",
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
    "P3 панели — триаж",
    "отчёт называет тикет",
    "что сделано",
    "чем доказано (тесты, проверки, гейты, панель)",
    "число доработок",
    "число запусков ролей",
    "что дальше",
    "весь юнит",
    "мерж и push каждого принятого тикета",
    "По умолчанию один тикет",
    "Проверки dev и prod ведёт оркестратор",
    "механик гоняет тесты",
    "денежного порога нет",
    "счётчик токенов агенту недоступен",
    "Красный прогон, красный гейт и P1/P2 панели",
)
SUPERVISION_PHRASES = (
    "не ждёт молча его завершения",
    "`wait_agent`",
    "`timeout_ms: 300000`",
    "пять минут",
    "новый коммит в ветке worktree",
    "изменённый файл",
    "Два осмотра подряд без движения",
    "сообщение воркера о затыке",
    "Здоровый воркер поправок не получает",
    "`send_message` в ту же сессию воркера",
    "`interrupt_agent` воркера",
    "сброс ветки worktree",
    "последнему чистому коммиту",
    "новая сессия воркера через `spawn_role`",
    "Второго воркера рядом с живым не запускать",
    "не больше одного на тикет",
    "второй — стоп и вопрос оператору",
    "не заменяет повторную попытку после падения",
    "не снимает предел доработок",
    "Отчёт воркера не доказательство",
    "Поправки и перезапуски называются в отчёте",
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
        if ("Полная приёмка" in labels.get(source, "")
                and "воркер" in labels.get(target, "").lower()
                and "нет" in edge):
            return True
    return False


def test_roles_and_delegation_contract() -> None:
    """spec: docs/plans/orchestrator-role.md#Г3 — К2.1: роли, вход воркера и
    механика, пачка spawn_role, роли паков и одна повторная попытка."""
    text = SKILL.read_text("utf-8")
    roles = _section(text, "Роли")
    assert _missing(roles, ROLE_PHRASES) == []
    assert _missing(text, ("роли паков", "без подмены", "раскладку и пробелы",
                           "вопрос оператору")) == []
    assert _missing(text, ROLE_GLOBAL_PHRASES) == []
    dropped = text.replace("`maxDepth: 1`", "", 1)
    assert _missing(_section(dropped, "Роли"), ROLE_PHRASES) != []


def test_worktree_isolation_and_merge_contract() -> None:
    """spec: docs/plans/orchestrator-role.md#Г3 — К2.2: изолированный
    worktree, восстановление скиллов, cwd, коммиты в ветку, мерж и снос."""
    text = SKILL.read_text("utf-8")
    isolation = _section(text, "Изоляция worktree")
    assert _missing(isolation, ISOLATION_PHRASES) == []
    assert _missing(text, ("worktree рабочим каталогом", "`cwd`")) == []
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
                           "не больше четырёх доработок", 1)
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
                 "Мерж тикета, снос worktree", "Вопрос оператору, стоп"):
        assert node in main, node
    assert text.index("```mermaid") < text.index("## INIT")
    assert "```mermaid" not in text.split("## Схема", 1)[0]
    isolation = _section(text, "Изоляция worktree")
    match = MERMAID_RE.search(isolation)
    assert match, "no isolation diagram in the worktree section"
    diagram = match.group(1)
    for node in ("enter_worktree", "merge commit", "exit_worktree",
                 "Следующий тикет"):
        assert node in diagram, node
    assert not _acceptance_edge_to_worker(diagram)
    probe = diagram.replace("Вопрос оператору, стоп", "Воркер: работа", 1)
    assert _acceptance_edge_to_worker(probe)
    spec_main, spec_isolation = spec_diagrams[0], spec_diagrams[1]
    for node in ("Воркер: фича + тесты", "Автоприёмка: зелёный контур?"):
        assert node in spec_main, node
    for node in ("enter_worktree", "merge commit", "exit_worktree"):
        assert node in spec_isolation, node
    assert not _acceptance_edge_to_worker(spec_isolation)


def test_worker_supervision_contract() -> None:
    """spec: docs/plans/orchestrator-role.md#Г8 — наблюдение за воркером:
    пятиминутный wait_agent, осмотр worktree, поправка и перезапуск с
    пределом один на тикет, стопы без инструментов."""
    text = SKILL.read_text("utf-8")
    section = _section(text, "Наблюдение за воркером")
    assert section, "the supervision section is missing"
    assert _missing(section, SUPERVISION_PHRASES) == []
    stops = re.sub(r"\s+", " ", _section(text, "Стопы"))
    for phrase in ("Нет `wait_agent`", "`interrupt_agent` нет",
                   "названный пробел и стоп", "без имитации"):
        assert phrase in stops, phrase
    dropped = text.replace("`timeout_ms: 300000`", "", 1)
    assert _missing(_section(dropped, "Наблюдение за воркером"),
                    SUPERVISION_PHRASES) != []
    spec = (REPO / "docs/plans/orchestrator-role.md").read_text("utf-8")
    for carrier in (text, spec):
        diagram = MERMAID_RE.search(carrier).group(1)
        assert "Я: наблюдаю за воркером" in diagram
