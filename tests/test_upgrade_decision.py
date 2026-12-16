"""Решение юнита для обновления: поле ``upgrade`` у открытой спеки.

spec: docs/plans/upgrade-package-kinds.md#Г2 — спека с ``unit: open`` несёт
      ``upgrade: none | record | package``; отсутствие поля и значение вне
      набора красят тест; закрытая спека без поля остаётся зелёной.
"""
from __future__ import annotations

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


def _open_specs() -> list[Path]:
    specs = []
    for path in sorted(PLANS.glob("*.md")):
        if path.name == "README.md":
            continue
        if _frontmatter(path.read_text("utf-8")).get("unit") == "open":
            specs.append(path)
    return specs


def test_current_open_specs_name_upgrade_decision() -> None:
    """spec: docs/plans/upgrade-package-kinds.md#Г2 — текущие открытые спеки
    проходят; пустой список открытых спек не даёт зелёного вакуума."""
    specs = _open_specs()
    assert specs, "в корпусе нет открытых спек"
    for path in specs:
        errors = decision_errors(path.read_text("utf-8"))
        assert errors == [], (path.relative_to(REPO), errors)


def test_missing_upgrade_reddens_open_spec() -> None:
    """spec: docs/plans/upgrade-package-kinds.md#Г2 — открытая спека без поля
    upgrade — красный тест."""
    errors = decision_errors(_plan("open", None))
    assert errors == ["план с unit: open без поля upgrade"]


def test_value_outside_set_reddens_open_spec() -> None:
    """spec: docs/plans/upgrade-package-kinds.md#Г2 — значение вне
    none|record|package — красный тест."""
    for value in ("hybrid", "Record", "none,record"):
        errors = decision_errors(_plan("open", value))
        assert errors, value
        assert "вне none|record|package" in errors[0], value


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


def test_mutation_of_current_open_spec_reddens() -> None:
    """spec: docs/plans/upgrade-package-kinds.md#Г2 — мутационная проба:
    удаление поля или подмена значения в текущей открытой спеке красит
    правило."""
    specs = _open_specs()
    assert specs
    text = specs[0].read_text("utf-8")
    without_field = "\n".join(
        line for line in text.splitlines() if not line.startswith("upgrade:"))
    assert decision_errors(without_field)
    with_bad_value = text.replace(
        next(line for line in text.splitlines() if line.startswith("upgrade:")),
        "upgrade: hybrid")
    assert decision_errors(with_bad_value)
