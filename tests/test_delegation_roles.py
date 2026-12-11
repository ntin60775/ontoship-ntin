"""Carriers of the delegation-roles plan in the reference layer.

spec: docs/plans/delegation-roles.md#Г8 — справочники, регламент и README
плагина: три рабочие роли и живой `maxDepth: 1` в `harnesses.md` (правило
делегирования туда не переезжает), матрица девяти ролей и `CORE_ROLES` в
регламенте переноса, управление ролями и инвариант набора в README плагина.

The docs are the artifact, so the carriers are read as text: no host, no
plugin and no network. `CORE_ROLES` comes from the registry through the parity
parser of `tests/test_role_registry.py` — the same source `init` checks — so a
second copy of the tuple in the suite is not created here.

Each test names one carrier and fails on the base tree, where the carriers
still promise `maxDepth: 3`, six roles and the `crisis-dry` layout, and the
plugin README does not know role management.
"""
from __future__ import annotations

import re
from pathlib import Path

import test_role_registry  # reuse: the registry tuple parser, not duplicated

REPO = Path(__file__).resolve().parent.parent
HARNESSES = REPO / "docs" / "reference" / "harnesses.md"
RUNBOOK = REPO / "docs" / "ops" / "registry-migration.md"
PLUGIN_README = REPO / "plugins" / "dsh-ontoship" / "README.md"
REGISTRY = REPO / "skills" / "init" / "roles.py"

WORKING_ROLES = ("worker", "mechanic", "scout")


def _section(text: str, start: str, end: str) -> str:
    """The body of one markdown section, from ``start`` to the next ``end``."""
    assert start in text, f"section {start!r} is missing"
    return text.split(start, 1)[1].split(end, 1)[0]


def _matrix_roles(text: str) -> list[str]:
    """Role rows of the delivery matrix: the first cell is a backticked name."""
    return re.findall(r"^\| `([a-z0-9][a-z0-9-]*)` \|", text, re.MULTILINE)


def test_harnesses_names_roles_and_depth() -> None:
    """spec: docs/plans/delegation-roles.md#Г8 — `harnesses.md` names the
    three working roles and the live `maxDepth: 1`; the delegation rule stays
    in its two carriers (the `AGENTS.md` block and `skills/ship`), so it is
    absent here."""
    text = HARNESSES.read_text("utf-8")
    for role in WORKING_ROLES:
        assert f"`{role}`" in text, f"harnesses.md misses the {role} role"
    assert "maxDepth: 1" in text
    assert "maxDepth: 3" not in text
    lowered = text.lower()
    assert "делегируй только" not in lowered, (
        "the delegation rule belongs to the AGENTS.md block and skills/ship, "
        "not to the reference")
    assert "роли нет — остановка" not in lowered


def test_runbook_has_nine_rows() -> None:
    """spec: docs/plans/delegation-roles.md#Г8 — the transfer runbook keeps a
    nine-row delivery matrix equal to `CORE_ROLES`, takes step 5 from that
    registry instead of a fixed list, says «в каждой раскладке файла» in
    step 4 and no longer knows `crisis-dry`."""
    text = RUNBOOK.read_text("utf-8")
    core = test_role_registry._parsed_tuple(
        REGISTRY.read_text("utf-8"), "CORE_ROLES")
    assert core is not None and len(core) == 9, core
    rows = _matrix_roles(_section(text, "## Матрица продюсера", "\n## Вход"))
    assert len(rows) == 9, rows
    assert sorted(rows) == sorted(core)
    assert "в каждой раскладке файла" in _section(text, "## 4.", "\n## 5.")
    assert "CORE_ROLES" in _section(text, "## 5.", "\n## 6.")
    assert "crisis-dry" not in text


def test_plugin_readme_documents_role_management() -> None:
    """spec: docs/plans/delegation-roles.md#Г8 — the plugin README documents
    adding a role («+ роль»: name format, route from the file, a row in every
    layout), removing it («×» from every layout) and the set invariant: the
    role set must match across layouts or the schema rejects the document."""
    text = PLUGIN_README.read_text("utf-8")
    assert "«+ роль»" in text
    assert "[a-z0-9][a-z0-9-]*" in text
    assert "маршрут выбирается из маршрутов файла" in text
    assert "во все раскладки" in text
    assert "«×» удаляет роль" in text
    assert "из всех раскладок" in text
    assert "набор ролей обязан совпадать во всех раскладках" in text
    assert "схема отвергает документ" in text
    assert "роли ядра" in text
    assert "`init`" in text and "`spawn_role`" in text
