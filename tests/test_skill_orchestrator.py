"""Contract for the orchestrator skill (orchestrator-role ticket 01).

The bundle must be discoverable as ``<root>/orchestrator/SKILL.md`` and carry
the entry slice: the application phrase, INIT reading of the unit state, the
summary, the stops of a non-executable step and the expected role set with
its gaps. Roles, isolation, loop, report and diagrams are later slices.

spec: docs/plans/orchestrator-role.md#Г1 — скилл-бандл и команда в ядре
spec: docs/plans/orchestrator-role.md#Г2 — INIT, сводка и готовность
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
