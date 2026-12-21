"""Contract for the kb-curate skill and the shipped ontology model.

invariant: I2 — skills/kb-curate/SKILL.md and ontology.md;
      CREATE/UPDATE/DEPRECATE/LINK/REINDEX (переклассифицировано решением
      оператора 2026-12-08: пункта «Готово» у юнита нет, spec: снят)
spec: docs/plans/dry-contract.md#Г1 — Г1: тип `plan` — контрактная зона
      и зона записей «Решения»; обе копии онтологии несут одну формулировку
invariant: I2 — docs/ontology.md is the single type vocabulary
invariant: I8 — project and shipped ontology bodies agree from the first `## `
invariant: I1/I4 — a curated doc passes; removing its type or breaking its link fails
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from conftest import ENGINE, REPO

SKILL = REPO / "skills" / "kb-curate" / "SKILL.md"
SHIPPED = REPO / "skills" / "kb-curate" / "ontology.md"
PROJECT = REPO / "docs" / "ontology.md"
OPERATIONS = ("CREATE", "UPDATE", "DEPRECATE", "LINK", "REINDEX")
TYPE_ROW = re.compile(r"^\|\s*`([a-z][a-z_0-9]*)`\s*\|")
INVARIANT_ROW = re.compile(r"^\| (I\d+) \|", re.MULTILINE)
CORE_INVARIANTS = {f"I{i}" for i in (1, 2, 3, 4, 5, 6, 8, 9, 10)}


def _parse_skill(text: str) -> tuple[dict[str, str], str]:
    """Parse the single-line YAML frontmatter the skill uses."""
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        raise ValueError("SKILL.md must start with YAML frontmatter")
    try:
        close = lines.index("---", 1)
    except ValueError:
        raise ValueError("unterminated YAML frontmatter") from None
    fields: dict[str, str] = {}
    for line in lines[1:close]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, sep, value = line.partition(":")
        if not sep:
            raise ValueError(f"frontmatter line is not a key: {line!r}")
        fields[key.strip()] = value.strip()
    return fields, "\n".join(lines[close + 1:])


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _contract_errors(text: str) -> list[str]:
    """Every violated kb-curate contract; empty means the skill is sound."""
    try:
        fields, body = _parse_skill(text)
    except ValueError as exc:
        return [str(exc)]

    errors: list[str] = []
    if fields.get("name") != "kb-curate":
        errors.append("frontmatter: name must be kb-curate")
    raw_description = fields.get("description", "")
    description = _unquote(raw_description)
    if not description:
        errors.append("frontmatter: missing description")
    elif len(description) > 500:
        errors.append(f"frontmatter: description is {len(description)} chars "
                      "(catalog cap 500)")
    if ": " in description and not (raw_description.startswith('"')
                                    and raw_description.endswith('"')):
        errors.append("frontmatter: description contains ': ' and must be quoted")
    for operation in OPERATIONS:
        if not re.search(rf"^## {operation}\b", body, re.MULTILINE):
            errors.append(f"body: missing operation {operation}")
    for needle in ("docs/ontology.md", "node_type", "README.md",
                   "gitmark.py index", "gitmark.py lint --strict", ".agents/skills"):
        if needle not in body:
            errors.append(f"body: missing {needle!r}")
    flat = re.sub(r"\s+", " ", body)
    if "I7" not in flat or "вне ядра" not in flat:
        errors.append("body: does not state that I7 stays out of the core")
    if "покрывает частично" not in flat:
        errors.append("body: missing the partial-coverage case")
    lowered = text.lower()
    for term in ("provenance", "reel", "acceptance chord"):
        if re.search(rf"\b{re.escape(term)}\b", lowered):
            errors.append(f"forbidden entity {term!r}")
    # .zcode is back on the ban list with the marketplace-plugin channel:
    # the skill names one installer root and no legacy harness roots.
    for root in (".dsh", ".zcode", ".qoder"):
        if root in text:
            errors.append(f"forbidden harness root {root!r}")
    return errors


def test_skill_is_a_discoverable_directory_bundle():
    """spec: docs/plans/core-kb.md#Г5 — skills/kb-curate/SKILL.md."""
    assert SKILL.is_file(), "the kb-curate skill is missing"
    fields, _ = _parse_skill(SKILL.read_text("utf-8"))
    assert fields["name"] == "kb-curate"
    assert SKILL.parent.name == fields["name"], "bundle directory must match the skill name"
    assert 3 <= len(_unquote(fields["description"])) <= 500
    assert _contract_errors(SKILL.read_text("utf-8")) == []


def test_skill_contract_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества — the
    contract check rejects a missing operation, model or name."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    missing_operation = text.replace("## LINK", "## CONNECT", 1)
    assert missing_operation != text
    assert any("LINK" in error for error in _contract_errors(missing_operation))

    missing_model = text.replace("docs/ontology.md", "docs/nowhere.md")
    assert missing_model != text
    assert any("docs/ontology.md" in error for error in _contract_errors(missing_model))

    leaked_entity = text + "\nUse a provenance line.\n"
    assert any("provenance" in error for error in _contract_errors(leaked_entity))

    leaked_root = text + "\nInstall into .dsh/skills instead.\n"
    assert any(".dsh" in error for error in _contract_errors(leaked_root))

    missing_name = "\n".join(line for line in text.splitlines()
                             if not line.startswith("name:"))
    assert any("name" in error for error in _contract_errors(missing_name))

    no_partial = re.sub(r"покрывает\s+частично", "покрывает", text, count=1)
    assert no_partial != text
    assert any("partial-coverage" in error
               for error in _contract_errors(no_partial))

    unquoted_description = "\n".join(
        "description: " + _unquote(line[len('description: "'):-1])
        if line.startswith('description: "') else line
        for line in text.splitlines())
    assert unquoted_description != text
    assert any("must be quoted" in error
               for error in _contract_errors(unquoted_description))


SCOPE_SECTION = "KB-корпус и `gitmark.scope.json`"


def _scope_link_errors(text: str, carrier: str) -> list[str]:
    """kb-curate points at the kb-search carrier and never retells the rule.

    spec source: docs/plans/kb-scope.md «Готово» 8, decision 13 — one full
    text, the format key lives in the carrier only.
    """
    errors: list[str] = []
    flat = re.sub(r"\s+", " ", text)
    if "gitmark.scope.json" not in flat:
        errors.append("scope: kb-curate does not name gitmark.scope.json")
    if "skills/kb-search/SKILL.md" not in flat:
        errors.append("scope: kb-curate does not point at the carrier file")
    if f"раздел «{SCOPE_SECTION}»" not in flat:
        errors.append("scope: kb-curate does not name the carrier section")
    if f"## {SCOPE_SECTION}" not in carrier:
        errors.append("scope: the named section is missing from the carrier")
    if "exclude_prefixes" in flat:
        errors.append("scope: kb-curate retells the format rule (carrier only)")
    return errors


def test_kb_curate_links_the_scope_rule_without_retelling_it():
    """spec: docs/plans/kb-scope.md#Г8 — kb-curate refers to the kb-search
    carrier and does not duplicate the rule (decision 13)."""
    carrier = (REPO / "skills" / "kb-search" / "SKILL.md").read_text("utf-8")
    assert _scope_link_errors(SKILL.read_text("utf-8"), carrier) == []


def test_scope_link_check_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества — a
    retelling, a lost pointer or a renamed carrier section reddens."""
    text = SKILL.read_text("utf-8")
    carrier = (REPO / "skills" / "kb-search" / "SKILL.md").read_text("utf-8")
    assert _scope_link_errors(text, carrier) == []

    retold = text + "\nФормат — ключ `exclude_prefixes`.\n"
    assert any("retells" in e for e in _scope_link_errors(retold, carrier))

    lost = text.replace("skills/kb-search/SKILL.md", "skills/nowhere/SKILL.md")
    assert lost != text
    assert any("carrier file" in e for e in _scope_link_errors(lost, carrier))

    renamed = carrier.replace(f"## {SCOPE_SECTION}", "## Корпус", 1)
    assert renamed != carrier
    assert any("missing from the carrier" in e
               for e in _scope_link_errors(text, renamed))


def _table_types(text: str) -> list[str]:
    """The types in the `| node_type ...` table, in file order."""
    found: list[str] = []
    in_table = False
    for line in text.splitlines():
        if line.startswith("| node_type "):
            in_table = True
            continue
        if in_table:
            if not line.startswith("|"):
                break
            match = TYPE_ROW.match(line)
            if match:
                found.append(match.group(1))
    return found


def _body_from_text(text: str) -> str:
    """The model body the spec names: everything from the first `## ` heading."""
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if line.startswith("## "):
            return "\n".join(x.rstrip() for x in lines[index:]).strip()
    return ""


def _body_from_first_h2(path: Path) -> str:
    """The model body of one ontology file from its first `## ` heading."""
    return _body_from_text(path.read_text("utf-8"))


# The spec genre (dry-contract ticket 01, «Готово» 1): the plan row states the
# contract zone plus the records zone «Решения», and the chronicle ban with
# decision dates in git. Both ontology copies carry one wording (I8).
GENRE_NEEDLES = (
    "контрактная зона",
    "зона записей «решения»",
    "номер, решение, кто",
    "хроника не пишется",
    "даты решений — git",
)


def _type_row(text: str, node_type: str) -> str:
    """The normalized `node_type` row of one ontology text; empty when absent."""
    for line in text.splitlines():
        match = TYPE_ROW.match(line)
        if match and match.group(1) == node_type:
            return re.sub(r"\s+", " ", line).lower()
    return ""


def _plan_genre_errors(project_text: str, shipped_text: str) -> list[str]:
    """I8 body parity plus the plan-genre wording in both copies."""
    errors: list[str] = []
    if _body_from_text(project_text) != _body_from_text(shipped_text):
        errors.append("I8: project and shipped ontology bodies differ")
    for label, text in (("project", project_text), ("shipped", shipped_text)):
        row = _type_row(text, "plan")
        if not row:
            errors.append(f"{label}: no plan row")
            continue
        for needle in GENRE_NEEDLES:
            if needle not in row:
                errors.append(f"{label}: plan row misses {needle!r}")
    return errors


def _drop_phrase(text: str, phrase: str) -> str:
    """Remove every occurrence of a phrase regardless of line wrapping."""
    pattern = re.escape(phrase).replace("\\ ", r"\s+")
    return re.sub(pattern, "", text, flags=re.IGNORECASE)


# The model clarifications the logic review pinned (logika K2, K5, K6, K8;
# invariant: a type table is a dictionary, so differentia lives in the «что
# это» column and one priority rule follows it).
MODEL_NEEDLES = (
    ("kb-corpus boundary", "kb-корпус поиска"),
    ("link paths document-relative", "пути относительно документа (не url)"),
    ("service vocabulary source", "`_platform` и имена подкаталогов `docs/`"),
    ("type priority rule", "при совпадении выбирайте тип по основной функции"),
    ("guide differentia", "how-to под задачу"),
    ("runbook differentia", "операционная процедура непрерывности"),
    ("report differentia", "артефакт прогона"),
    ("reference differentia", "durable-знание"),
)
CORPUS_INVARIANTS = ("I3", "I10")


def _model_errors(text: str) -> list[str]:
    """Every violated model clarification; empty means the body is complete."""
    flat = re.sub(r"\s+", " ", text.lower())
    return [f"model: missing {label} ({needle!r})"
            for label, needle in MODEL_NEEDLES if needle not in flat]


def _corpus_invariant_errors(body: str) -> list[str]:
    """I3 and I10 are qualified by the corpus, not stated unconditionally (K7)."""
    rows: dict[str, str] = {}
    for line in body.splitlines():
        match = INVARIANT_ROW.match(line)
        if match:
            rows[match.group(1)] = line
    errors: list[str] = []
    for invariant in CORPUS_INVARIANTS:
        if invariant not in rows:
            errors.append(f"invariant {invariant}: row is missing")
        elif "в корпус" not in rows[invariant]:
            errors.append(f"invariant {invariant}: carries no corpus qualifier")
    return errors


def test_docs_ontology_is_the_single_i2_vocabulary(gm):
    """invariant: I2 — docs/ontology.md is the only type vocabulary lint reads."""
    types = _table_types(PROJECT.read_text("utf-8"))
    assert types, "docs/ontology.md has no `| node_type` table"
    assert len(types) == len(set(types)), "duplicate node_type rows"
    assert gm.node_types(REPO) == set(types)

    for path in sorted((REPO / "docs").rglob("*.md")):
        fm = gm.parse_frontmatter(path.read_text("utf-8"))
        node_type = (fm or {}).get("node_type")
        if node_type:
            assert node_type in types, f"{path.relative_to(REPO)}: {node_type} outside the table"


def test_project_and_shipped_ontology_bodies_agree(gm):
    """invariant: I8 — the two copies are one model from the first `## ` heading."""
    project = _body_from_first_h2(PROJECT)
    shipped = _body_from_first_h2(SHIPPED)
    assert project, "docs/ontology.md has no `## ` body"
    assert project == shipped
    assert gm.ontology_twin_issues(REPO) == []


def test_plan_genre_ontology_parity():
    """spec: docs/plans/dry-contract.md#Г1 — Г1: тип `plan` — контрактная
    зона и зона записей «Решения» (номер/решение/кто); хроника не пишется,
    даты решений — git. Обе копии онтологии (I8-паритет) несут одну
    формулировку; мутация одной копии краснит и паритет, и жанр."""
    project = PROJECT.read_text("utf-8")
    shipped = SHIPPED.read_text("utf-8")
    assert _plan_genre_errors(project, shipped) == []

    mutated = _drop_phrase(project, "зона записей «Решения» — номер, решение, кто.")
    assert mutated != project, "the genre needle matched nothing"
    errors = _plan_genre_errors(mutated, shipped)
    assert any("bodies differ" in error for error in errors), errors
    assert any("misses" in error for error in errors), errors


def test_invariant_table_is_exactly_the_core_set(gm):
    """spec: docs/plans/core-kb.md#Г4 — I1–I6 and I8–I10; I7 stays out of the core."""
    body = _body_from_first_h2(PROJECT)
    ids = INVARIANT_ROW.findall(body)
    assert set(ids) == CORE_INVARIANTS
    assert len(ids) == len(set(ids)), "duplicate invariant row"
    assert "I7" not in ids
    flat = re.sub(r"\s+", " ", body)
    assert "I7" in flat and "вне ядра" in flat


def test_ontology_resolves_overlapping_types_and_named_sources():
    """invariant: I2 — the model stays a dictionary: the type rows carry
    their differentia, one priority rule follows the table, link paths are
    document-relative and the service vocabulary is named (logika K2, K5,
    K6, K8). Переклассифицировано решением оператора 2026-12-08: пункта
    «Готово» под это утверждение нет."""
    for path in (PROJECT, SHIPPED):
        assert _model_errors(path.read_text("utf-8")) == [], path
    project_body = _body_from_text(PROJECT.read_text("utf-8"))
    shipped_body = _body_from_text(SHIPPED.read_text("utf-8"))
    assert _corpus_invariant_errors(project_body) == []
    assert _corpus_invariant_errors(shipped_body) == []


def test_ontology_model_checks_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества — a
    lost differentia, the old link rule back, an unnamed vocabulary source or
    an unqualified I3/I10 reddens."""
    project = PROJECT.read_text("utf-8")
    for label, needle in MODEL_NEEDLES:
        mutated = _drop_phrase(project, needle)
        assert mutated != project, f"the mutation must remove {needle!r}"
        assert any(label in error for error in _model_errors(mutated)), label

    absolute_paths = project.replace("пути относительно документа (не URL)",
                                     "пути репозитория, а не URL", 1)
    assert absolute_paths != project
    assert any("link paths document-relative" in error
               for error in _model_errors(absolute_paths))

    for invariant, old, new in (
        ("I3", "ссылка в корпусе (frontmatter", "ссылка (frontmatter"),
        ("I10", "`docs/`, входящий в корпус, достижим", "`docs/` достижим"),
    ):
        unqualified = project.replace(old, new, 1)
        assert unqualified != project
        assert any(invariant in error
                   for error in _corpus_invariant_errors(
                       _body_from_text(unqualified)))


def test_repository_kb_passes_lint_without_errors(gm):
    """spec: docs/plans/core-kb.md#Г6 — the curated KB passes lint --strict."""
    result = gm.cmd_lint(REPO)
    assert result["errors"] == [], result["errors"]


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _demo_repo(tmp_path: Path) -> Path:
    _write(tmp_path / "docs" / "ontology.md", SHIPPED.read_text("utf-8"))
    _write(tmp_path / "docs" / "README.md",
           "---\nnode_type: index\ntitle: KB\n---\n\n# KB\n\n"
           "[reference](reference/README.md)\n")
    _write(tmp_path / "docs" / "reference" / "README.md",
           "---\nnode_type: index\ntitle: Reference\n---\n\n# Reference\n\n"
           "[demo](demo.md) — a demo document.\n")
    _write(tmp_path / "docs" / "reference" / "demo.md",
           "---\nnode_type: reference\ntitle: Demo\nservice: _platform\nstatus: active\n"
           "updated: 2026-10-20\nlinks:\n  part_of: [README.md]\n---\n\n"
           "# Demo\n\nSee the [folder index](README.md).\n")
    return tmp_path


def _cli(root: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ENGINE), "--root", str(root),
                           "lint", "--strict"], capture_output=True, text=True, encoding="utf-8")


def test_demo_doc_passes_then_i1_and_i4_fail_strict(gm, tmp_path: Path):
    """spec: docs/plans/core-kb.md#Г3 — a doc with a type, body link and README link passes; mutations fail."""
    root = _demo_repo(tmp_path)
    assert gm.cmd_lint(root)["errors"] == []
    assert _cli(root).returncode == 0

    doc = root / "docs" / "reference" / "demo.md"
    valid = doc.read_text("utf-8")

    doc.write_text(valid.replace("node_type: reference\n", "", 1), encoding="utf-8")
    missing_type = gm.cmd_lint(root)["issues"]
    assert any(issue[0] == "ERR" and issue[1] == "I1"
               and issue[2] == "docs/reference/demo.md" for issue in missing_type)
    cli = _cli(root)
    assert cli.returncode == 1
    assert "I1" in cli.stdout

    doc.write_text(valid.replace("(README.md)", "(missing.md)", 1), encoding="utf-8")
    broken_link = gm.cmd_lint(root)["issues"]
    assert any(issue[0] == "ERR" and issue[1] == "I4"
               and issue[2] == "docs/reference/demo.md" for issue in broken_link)
    cli = _cli(root)
    assert cli.returncode == 1
    assert "I4" in cli.stdout
