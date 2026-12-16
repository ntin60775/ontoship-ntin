"""Traceability guard for the project test suite.

Every test carries one of the canon's three legal goals. A ``spec:`` marker
must point at a durable spec, not at an ephemeral ticket. An ``invariant:`` in
a contract test must name a durable invariant: an ontology code from
``docs/ontology.md`` or a ``docs/<path>#<section>`` reference. Engine-level
invariants stay descriptive until their durable reference exists.

The criterion after ``#`` is a human locator, not an HTML anchor: numbered plan
items have no heading anchor, so the guard checks that the file exists and the
criterion is non-empty. The marker carries the statement; ``path#section`` names
the durable artifact or rule it guards, not necessarily the verbatim wording.

Markers are read at line start, optionally after a docstring opening quote. An
inline mention inside prose or a code literal is not a marker: the guard cannot
tell a claim from an example there, so those mentions stay out of scope.

spec: docs/decisions/ontoship-core.md#одно правило качества — durable traceability
spec: docs/plans/dry-contract.md#Г6 — Г6: одна якорная формулировка
      правила на спеку, полной записи гейта в спеке нет
invariant: docs/decisions/ontoship-core.md#одно правило качества — the contract check can fail
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TESTS = REPO / "tests"
ONTOLOGY = REPO / "docs" / "ontology.md"
SPEC = REPO / "docs" / "plans" / "dry-contract.md"

MARKER_RE = re.compile(
    r'^\s*(?:"""|\'\'\')?(spec|invariant|target):\s*(.+?)\s*(?:"""|\'\'\')?\s*$',
    re.MULTILINE,
)
PATH_RE = re.compile(r"(docs/[^\s#`]+)#([^\s`]+)")
TICKET_PATH_RE = re.compile(r"(?:^|\s)(tickets/[^\s#`]+)")
I_CODE_RE = re.compile(r"\bI(\d+)\b")
ENGINE_TESTS = {"test_engine.py", "test_lint_paths.py", "test_redact.py",
                "test_scope.py", "test_cli_utf8.py"}


def _markers(text: str):
    """Yield ``(kind, value)`` for every line-start marker in a module."""
    for match in MARKER_RE.finditer(text):
        yield match.group(1), match.group(2).strip()


# «Одно правило — один полный текст» (Г6): the anchor lives in the spec once,
# the full gate record stays in tickets/<slug>/00-*.
SINGLE_SOURCE_ANCHOR = "одно правило — один полный текст"
FULL_GATE_RE = re.compile(r"^#{2,3}\s+Прогон\b", re.MULTILINE)


def _single_source_errors(text: str) -> list[str]:
    """Anchor count and an embedded full gate record in one spec."""
    errors: list[str] = []
    pattern = r"\s+".join(
        re.escape(word) for word in SINGLE_SOURCE_ANCHOR.split())
    count = len(re.findall(pattern, text, re.IGNORECASE))
    if count != 1:
        errors.append(f"anchor occurs {count} times, expected 1")
    if FULL_GATE_RE.search(text):
        errors.append("full gate record found (## Прогон)")
    return errors


def _ontology_codes() -> set[str]:
    return set(re.findall(r"^\|\s*(I\d+)\s*\|", ONTOLOGY.read_text("utf-8"),
                          re.MULTILINE))


def _marker_errors(text: str, filename: str,
                   codes: set[str] | None = None) -> list[str]:
    """Return every traceability violation in one test module; empty is sound."""
    codes = codes if codes is not None else _ontology_codes()
    errors: list[str] = []
    for kind, value in _markers(text):
        ticket = TICKET_PATH_RE.search(value)
        if ticket:
            errors.append(f"{kind}: points at the ephemeral tracker "
                          f"{ticket.group(1)!r}")
            continue
        if kind == "spec":
            match = PATH_RE.search(value)
            if not match:
                errors.append(f"spec: no docs/<path>#<criterion> in {value!r}")
                continue
            path, criterion = match.groups()
            if not criterion.strip():
                errors.append(f"spec: empty criterion in {value!r}")
            elif not (REPO / path).is_file():
                errors.append(f"spec: missing file {path!r}")
        elif kind == "invariant" and filename not in ENGINE_TESTS:
            found = I_CODE_RE.findall(value)
            if found:
                for code in found:
                    if f"I{code}" not in codes:
                        errors.append(f"invariant: unknown ontology code I{code}")
            else:
                match = PATH_RE.search(value)
                if not match:
                    errors.append(f"invariant: no I<n> or docs/<path>#<section> "
                                  f"in {value!r}")
                    continue
                path, section = match.groups()
                if not section.strip():
                    errors.append(f"invariant: empty section in {value!r}")
                elif not (REPO / path).is_file():
                    errors.append(f"invariant: missing file {path!r}")
        elif kind == "target" and not value:
            errors.append("target: empty reference")
    return errors


def test_every_test_marker_resolves_to_a_durable_source():
    """spec: docs/decisions/ontoship-core.md#одно правило качества — durable markers."""
    codes = _ontology_codes()
    failures: list[str] = []
    for path in sorted(TESTS.glob("test_*.py")):
        errors = _marker_errors(path.read_text("utf-8"), path.name, codes)
        failures.extend(f"{path.name}: {error}" for error in errors)
    assert not failures, "\n".join(failures)


def test_traceability_guard_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества — the
    guard rejects an ephemeral target, a missing path, an unknown invariant
    code and an unnamed contract invariant."""
    codes = _ontology_codes()
    assert _marker_errors(
        "spec: docs/decisions/ontoship-core.md#три фазы — x",
        "test_skill_x.py", codes) == []
    assert _marker_errors("invariant: I2 — x", "test_skill_x.py", codes) == []
    assert _marker_errors(
        "invariant: docs/decisions/ontoship-core.md#три фазы — x",
        "test_skill_x.py", codes) == []
    assert _marker_errors("invariant: descriptive only", "test_engine.py",
                          codes) == []

    bad = (
        ("spec: tickets/core-kb/03.md — x", "test_skill_x.py", "ephemeral"),
        ("spec: docs/decisions/ontoship-core.md — x", "test_skill_x.py",
         "no docs/<path>#<criterion>"),
        ("spec: docs/decisions/nope.md#три фазы — x", "test_skill_x.py",
         "missing file"),
        ("invariant: descriptive only", "test_skill_x.py",
         "no I<n> or docs/<path>#<section>"),
        ("invariant: I99 — x", "test_skill_x.py", "unknown ontology code I99"),
    )
    for text, filename, needle in bad:
        errors = _marker_errors(text, filename, codes)
        assert any(needle in error for error in errors), (text, errors)


def test_single_source_rule_and_gate_link():
    """spec: docs/plans/dry-contract.md#Г6 — Г6: якорная формулировка
    правила встречается в спеке ровно один раз; полной записи гейта в
    спеке нет — гейт живёт строкой-ссылкой в tickets/<slug>/00-*. Мутации:
    дубль якоря и встроенная запись гейта краснят."""
    text = SPEC.read_text("utf-8")
    assert _single_source_errors(text) == []

    duplicate = text + "\n- Одно правило — один полный текст.\n"
    assert any("occurs 2" in error
               for error in _single_source_errors(duplicate))

    gate = text + ("\n## Прогон гейта проекций\n\n- Дата: 2026-12-08.\n"
                   "- Вердикт: инварианты сохранены.\n")
    assert any("full gate record" in error
               for error in _single_source_errors(gate))


# --- единый адрес spec: на планы (dry-contract Г3) -------------------------

PLANS = REPO / "docs" / "plans"
GOTOVO_HEADINGS = ("## Критерии готовности", "## Готово")
LIST_ITEM_RE = re.compile(r"^(?:\d+\.|[-*])\s+(\*{0,2})(Г\d+)?", re.MULTILINE)
G_ADDRESS_RE = re.compile(r"^Г(\d+)$")
# 29 секционных адресов на канон/reference: носитель и первое слово секции.
CANON_CARRIERS = frozenset({
    ("docs/decisions/ontoship-core.md", "три"),
    ("docs/decisions/ontoship-core.md", "вне"),
    ("docs/decisions/ontoship-core.md", "одно"),
    ("docs/reference/review-roles.md", "матрица-поставки"),
    ("docs/reference/harnesses.md", "корни-скиллов"),
    ("docs/reference/harnesses.md", "ревью-панель-в-dsh"),
    ("docs/reference/harnesses.md", "прогон-онто-дока-в-dsh"),
    ("docs/reference/harnesses.md", "что-это-значит-для-проекта"),
    ("docs/reference/harnesses.md", "запасные-варианты-и-границы"),
})
CANON_SPEC_COUNT = 29
# Счёт на момент конверсии: потеря маркера краснит, новый поднимает счёт.
# 223 — замер базы; +2 — переклассификация решением оператора 2026-12-08;
# −3 — снятие team-тестов вместе с их предметом (делегирование пресетов,
# тикет 00: Team нет, method-contract.json удалён).
INVARIANT_FLOOR = 217
TARGET_FLOOR = 26


def _gotovo_section(text: str) -> str | None:
    """Тело раздела «Критерии готовности» или старого «Готово» до
    следующего `## `; None — раздела нет."""
    for heading in GOTOVO_HEADINGS:
        if heading in text:
            return text.split(heading, 1)[1].split("\n## ", 1)[0]
    return None


def _plan_id_errors(text: str, name: str) -> list[str]:
    """Пункты «Критерии готовности» несут уникальные Г-ID; пустой список —
    форма цела."""
    section = _gotovo_section(text)
    if section is None:
        return [f"{name}: no «Критерии готовности» section"]
    errors: list[str] = []
    ids: list[str] = []
    for match in LIST_ITEM_RE.finditer(section):
        if match.group(2) is None:
            errors.append(f"{name}: «Критерии готовности» item without Г-ID: "
                          f"{match.string[match.start():match.start() + 40]!r}")
        else:
            ids.append(match.group(2))
    if not ids:
        errors.append(f"{name}: «Критерии готовности» carries no Г-ID")
    duplicates = sorted({gid for gid in ids if ids.count(gid) > 1})
    if duplicates:
        errors.append(f"{name}: duplicate Г-ID {duplicates}")
    return errors


def _plan_anchor_errors(markers, plan_ids: dict[str, set[str]]) -> list[str]:
    """Маркер адресует существующий пункт плана вида `#Г<n>`."""
    errors: list[str] = []
    for kind, value in markers:
        if kind != "spec":
            continue
        for match in PATH_RE.finditer(value):
            path, criterion = match.groups()
            if not path.startswith("docs/plans/"):
                continue
            if not G_ADDRESS_RE.match(criterion):
                errors.append(f"{path} uses section address {criterion!r}, "
                              f"expected #Г<n>")
                continue
            name = path.split("/")[-1]
            if name not in plan_ids:
                errors.append(f"{path} is not a plan in docs/plans/")
            elif criterion not in plan_ids[name]:
                errors.append(f"{path}#{criterion} does not resolve")
    return errors


def _frozen_marker_errors(markers) -> list[str]:
    """Формы invariant:/target: и 29 канон-адресов целы после конверсии."""
    errors: list[str] = []
    carriers = set()
    counts = {"invariant": 0, "target": 0, "canon": 0}
    for kind, value in markers:
        if kind in ("invariant", "target"):
            counts[kind] += 1
            if re.search(r"#Г\d+\b", value):
                errors.append(f"{kind}: re-addressed to a plan item: {value!r}")
            continue
        match = PATH_RE.search(value)
        if not match:
            continue
        path, criterion = match.groups()
        if path.startswith("docs/plans/"):
            continue
        counts["canon"] += 1
        if G_ADDRESS_RE.match(criterion):
            errors.append(f"{path} uses plan address #{criterion}: "
                          f"canon/reference stays sectional")
        carriers.add((path, criterion))
    if counts["invariant"] < INVARIANT_FLOOR:
        errors.append(f"invariant: markers {counts['invariant']} < "
                      f"floor {INVARIANT_FLOOR}")
    if counts["target"] < TARGET_FLOOR:
        errors.append(f"target: markers {counts['target']} < floor {TARGET_FLOOR}")
    if counts["canon"] != CANON_SPEC_COUNT:
        errors.append(f"canon/reference spec: {counts['canon']} markers, "
                      f"expected {CANON_SPEC_COUNT}")
    if not carriers <= CANON_CARRIERS:
        errors.append(f"canon/reference spec: unknown carriers "
                      f"{sorted(carriers - CANON_CARRIERS)}")
    return errors


def _plans_and_markers():
    """Планы папки (кроме индекса) и все маркеры tests/."""
    plan_ids = {}
    for path in sorted(PLANS.glob("*.md")):
        if path.name == "README.md":
            continue
        section = _gotovo_section(path.read_text("utf-8")) or ""
        plan_ids[path.name] = {match.group(2)
                               for match in LIST_ITEM_RE.finditer(section)
                               if match.group(2)}
    markers = []
    for path in sorted(TESTS.glob("test_*.py")):
        markers.extend(_markers(path.read_text("utf-8")))
    return plan_ids, markers


def test_spec_markers_use_gotovo_id():
    """spec: docs/plans/dry-contract.md#Г3 — ноль не-Г spec:-якорей на
    docs/plans/: у каждого плана пункты «Готово» несут уникальные Г-ID, и
    каждый маркер на план адресует существующий `#Г<n>`. Мутации: секционный
    адрес `#готово`, несуществующий `#Г99` и пункт без ID краснят.
    spec: docs/plans/plan-format.md#Г1 — Г1: Г-ID извлекаются под обоими
    заголовками — «Критерии готовности» и «Готово»; старые фикстуры
    сохраняют «Готово»."""
    plan_ids, markers = _plans_and_markers()
    assert _plan_anchor_errors(markers, plan_ids) == []
    for name in plan_ids:
        text = (PLANS / name).read_text("utf-8")
        assert _plan_id_errors(text, name) == [], name

    assert any("section address" in error for error in _plan_anchor_errors(
        [("spec", "docs/plans/deliver.md#готово — x")], plan_ids))
    assert any("does not resolve" in error for error in _plan_anchor_errors(
        [("spec", "docs/plans/deliver.md#Г99 — x")], plan_ids))
    assert any("not a plan" in error for error in _plan_anchor_errors(
        [("spec", "docs/plans/nope.md#Г1 — x")], plan_ids))
    assert any("expected #Г<n>" in error for error in _plan_anchor_errors(
        [("spec", "docs/plans/deliver.md#Г1 "
                  "docs/plans/standards-autoship.md#готово — x")], plan_ids))
    for heading in ("## Готово", "## Критерии готовности"):
        assert _plan_id_errors(
            f"{heading}\n\n- **Г1.** a\n", "fixture.md") == []
        assert any("without Г-ID" in error for error in _plan_id_errors(
            f"{heading}\n\n1. пункт без номера\n", "fixture.md"))
        assert any("duplicate" in error for error in _plan_id_errors(
            f"{heading}\n\n- **Г1.** a\n- **Г1.** b\n", "fixture.md"))


def test_invariant_target_canon_markers_unchanged():
    """spec: docs/plans/dry-contract.md#Г3 — формы invariant:/target: целы
    (217 и 26 на срезе: 222 после конверсии минус шесть маркеров матричных
    парити-тестов, снятых delegation-presets 04 вместе с реестром; счёт не
    убыл) и не переадресованы на пункты; 29 маркеров на канон/reference
    остаются секционными. Мутации: пунктовый адрес у
    формы invariant:, `#Г<n>` у канон-маркера, пропавший канон-адрес
    краснят."""
    _, markers = _plans_and_markers()
    assert _frozen_marker_errors(markers) == []

    assert any("re-addressed" in error for error in _frozen_marker_errors(
        [("invariant", "docs/plans/x.md#Г1 — y")]))
    assert any("stays sectional" in error for error in _frozen_marker_errors(
        [("spec", "docs/decisions/ontoship-core.md#Г1 — y")]))
    assert any("floor 26" in error for error in _frozen_marker_errors(
        [("invariant", "I2 — x")] * INVARIANT_FLOOR))
    canon = [("spec", f"{path}#{word} — x")
             for path, word in sorted(CANON_CARRIERS)]
    assert any("expected 29" in error for error in _frozen_marker_errors(canon))
    assert any("unknown carriers" in error for error in _frozen_marker_errors(
        canon * 4 + [("spec", "docs/reference/other.md#x — y")]))
