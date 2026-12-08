"""Migration command contract (ticket 08, «Готово» Г8).

The migration of a consumer's KB to the dry-contract genre is a separate
procedure: a runbook in ``docs/ops/`` plus the shipped ``migrate`` skill.
These tests read the artifacts, not the executor's story: the runbook is a
linked ``node_type: runbook`` document, the contract names the scope,
once-only act and the dirty-tree stop, and deliver stays install-only.

spec: docs/plans/dry-contract.md#Г8 — регламенты миграции: runbook
      docs/ops/migration-dry-contract.md со строкой в индексе + отдельная
      команда миграции; скоуп unit: done, однократность по акту,
      грязное дерево — стоп; deliver не трогается
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RUNBOOK = REPO / "docs" / "ops" / "migration-dry-contract.md"
SKILL = REPO / "skills" / "migrate" / "SKILL.md"
OPS_INDEX = REPO / "docs" / "ops" / "README.md"
SKILLS_INDEX = REPO / "skills" / "README.md"
INSTALL = REPO / "scripts" / "install.sh"


def _frontmatter(text: str) -> dict[str, str]:
    assert text.startswith("---\n"), "frontmatter is missing"
    end = text.find("\n---", 4)
    assert end > 0, "frontmatter is not closed"
    fields: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if not line.strip() or line.startswith((" ", "-")):
            continue
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    return fields


def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def test_runbook_is_a_linked_runbook() -> None:
    """Г8: runbook на месте, несёт node_type runbook и связан с индексом;
    индекс ops называет его строкой."""
    assert RUNBOOK.is_file(), "docs/ops/migration-dry-contract.md is missing"
    text = RUNBOOK.read_text("utf-8")
    fields = _frontmatter(text)
    assert fields.get("node_type") == "runbook", fields
    assert fields.get("status") == "active", fields
    assert re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",
                        fields.get("updated", "")), fields
    assert "part_of: [README.md]" in text
    assert "skills/migrate/SKILL.md" in text, "runbook does not name the command"
    index = OPS_INDEX.read_text("utf-8")
    assert "migration-dry-contract.md" in index
    assert "Готовых runbook'ов сейчас нет" not in index


def test_contract_names_scope_once_and_dirty_tree() -> None:
    """Г8: контракт называет скоуп unit: done, однократность по акту,
    грязное дерево — стоп, шов issues/ и полную offline-процедуру."""
    runbook = _flat(RUNBOOK.read_text("utf-8"))
    skill = _flat(SKILL.read_text("utf-8"))
    contract = (runbook + " " + skill).lower()
    for needle in (
        "unit: done",
        "однократност",
        "migration dry-contract",
        "грязное дерево",
        "issues/",
        "exclude_prefixes",
        "assertion-diff",
        "spec:",
        "#г<n>",
        "--check",
        "акт",
        "sync-gap",
        "origin",
        "deliver",
        "install-only",
    ):
        assert needle in contract, f"contract misses {needle!r}"
    assert "вопросов к автору" in skill
    assert "вопросов к автору" in runbook or "пробел" in runbook


def test_migration_is_a_shipped_command_separate_from_deliver() -> None:
    """Г8: отдельная команда миграции — бандл migrate в установщике,
    строке индекса и контракте; deliver остаётся install-only."""
    installer = INSTALL.read_text("utf-8")
    assert re.search(r"^readonly SKILLS=\(.*\bmigrate\b.*\)$",
                     installer, re.MULTILINE), "install.sh misses migrate"
    assert "migrate" in SKILLS_INDEX.read_text("utf-8")
    assert SKILL.is_file()
    fields = _frontmatter(SKILL.read_text("utf-8"))
    assert fields.get("name") == "migrate", fields
    description = fields.get("description", "").strip('"')
    assert 3 <= len(description) <= 500, len(description)
    skill = _flat(SKILL.read_text("utf-8"))
    assert "deliver" in skill and "install-only" in skill
    deliver = _flat((REPO / "skills" / "deliver" / "SKILL.md").read_text("utf-8"))
    assert "migration-dry-contract" not in deliver
    assert "dry-contract" not in deliver.lower(), \
        "deliver carries migration norms; it must stay install-only"