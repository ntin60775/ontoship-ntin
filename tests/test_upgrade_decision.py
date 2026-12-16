"""Решение юнита для обновления: поле ``upgrade`` у открытой спеки.

spec: docs/plans/upgrade-package-kinds.md#Г2 — спека с ``unit: open`` несёт
      ``upgrade: none | record | package``; отсутствие поля и значение вне
      набора красят тест; закрытая спека без поля остаётся зелёной.
"""
from __future__ import annotations

import shutil
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
PLANS = REPO / "docs" / "plans"
ALLOWED = {"none", "record", "package"}


def _frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}
    fields: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip().strip("\"'")
    return fields


def decision_errors(text: str) -> list[str]:
    """The decision of a plan: open plans must name a valid upgrade field."""
    fields = _frontmatter(text)
    if fields.get("unit") != "open":
        return []
    value = fields.get("upgrade")
    if value is None or value == "":
        return ["план с unit: open без поля upgrade"]
    if value not in ALLOWED:
        return [f"значение upgrade {value!r} вне none|record|package"]
    return []


def corpus_errors(plans: Path) -> list[str]:
    """Check every plan file in the directory; an empty list means clean."""
    errors = []
    for path in sorted(plans.glob("*.md")):
        if path.name == "README.md":
            continue
        for error in decision_errors(path.read_text("utf-8")):
            errors.append(f"{path.name}: {error}")
    return errors


def _plan(unit: str = "open", upgrade: str | None = None) -> str:
    lines = [
        "---",
        "node_type: plan",
        "title: probe",
        "status: active",
        f"unit: {unit}",
        "updated: 2026-12-16",
    ]
    if upgrade is not None:
        lines.append(f"upgrade: {upgrade}")
    lines += ["---", "", "# probe", ""]
    return "\n".join(lines)


def _open_specs(plans: Path = PLANS) -> list[Path]:
    specs = []
    for path in sorted(plans.glob("*.md")):
        if path.name == "README.md":
            continue
        if _frontmatter(path.read_text("utf-8")).get("unit") == "open":
            specs.append(path)
    return specs


def test_current_open_specs_name_upgrade_decision() -> None:
    """spec: docs/plans/upgrade-package-kinds.md#Г2 — текущие открытые спеки
    проходят; пустой список открытых спек не даёт зелёного вакуума."""
    assert _open_specs(), "в корпусе нет открытых спек"
    assert corpus_errors(PLANS) == [], corpus_errors(PLANS)


def test_missing_upgrade_reddens_open_spec() -> None:
    """spec: docs/plans/upgrade-package-kinds.md#Г2 — открытая спека без поля
    upgrade — красный тест."""
    assert decision_errors(_plan("open", None))


def test_value_outside_set_reddens_open_spec() -> None:
    """spec: docs/plans/upgrade-package-kinds.md#Г2 — значение вне
    none|record|package — красный тест."""
    for value in ("hybrid", "Record", "none,record"):
        assert decision_errors(_plan("open", value)), value


@pytest.mark.parametrize("value", ["none", "record", "package"])
def test_allowed_values_pass(value: str) -> None:
    """spec: docs/plans/upgrade-package-kinds.md#Г2 — все три значения
    набора проходят."""
    assert decision_errors(_plan("open", value)) == []


def test_closed_spec_without_field_is_green() -> None:
    """spec: docs/plans/upgrade-package-kinds.md#Г2 — закрытая спека без поля
    остаётся зелёной."""
    assert decision_errors(_plan("done", None)) == []
    assert decision_errors(_plan("cancelled", None)) == []


def test_mutation_of_corpus_on_disk_reddens(tmp_path: Path) -> None:
    """spec: docs/plans/upgrade-package-kinds.md#Г2 — мутационная проба на
    копии корпуса: удаление поля или подмена значения в файле открытой спеки
    красит проверку корпуса; закрытая спека без поля остаётся зелёной."""
    plans = tmp_path / "plans"
    shutil.copytree(PLANS, plans)
    assert corpus_errors(plans) == []

    targets = [path for path in _open_specs(plans)
               if any(line.startswith("upgrade:")
                      for line in path.read_text("utf-8").splitlines())]
    assert targets, "нет открытой спеки с полем upgrade"
    target = targets[0]
    original = target.read_text("utf-8")

    without = "\n".join(line for line in original.splitlines()
                        if not line.startswith("upgrade:"))
    target.write_text(without, "utf-8")
    assert corpus_errors(plans), "удаление поля не красит проверку"

    field = [line for line in original.splitlines()
             if line.startswith("upgrade:")]
    assert field
    target.write_text(original.replace(field[0], "upgrade: hybrid", 1), "utf-8")
    assert corpus_errors(plans), "подмена значения не красит проверку"

    closed = tmp_path / "closed-plans"
    closed.mkdir()
    (closed / "closed.md").write_text(_plan("done", None), "utf-8")
    assert corpus_errors(closed) == []
