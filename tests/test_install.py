"""Contract for the project-local install channel.

The installer is the only thing that puts the core into a project's universal skill
root, so these checks pin its observable effects: the `.agents/skills` layout, idempotence,
drift and legacy reporting, clearing of legacy entries (symlinks removed, real
copies archived and removed), and the refusal to touch anything else outside
its destination.

spec: docs/plans/workflow-skills.md#Г5 — skills in <project>/.agents/skills;
      link/copy; idempotent; --check names each missing or drifted skill
spec: docs/plans/onto-doc.md#Г3 — the install channel carries the
      onto-doc bundle: it joins the rest
spec: docs/plans/review-loose-ends.md#Г1 — the installer array is the
      machine source: the bundle index, the usage listing, this file's tuple
      and the AGENTS.md layout row agree with it, both ways; harnesses.md
      carries no count before «скилл»/«бандл»
spec: docs/plans/canon-section-in-bundles.md#Г2 — link и copy ставят
      method-phases.md, ссылки скиллов на секции резолвятся в дереве
      установки
spec: docs/plans/standards-autoship.md#Г7 — «Готово» 7, рамки: состав
      бандлов выводится из массива SKILLS; the parity guards the names
spec: docs/plans/core-team-boundaries.md#Г1 — «Готово» 1, триаж G17:
      число бандлов выводится из SKILLS, носители счётчика не хардкодят
      снятое число
spec: docs/plans/core-team-boundaries.md#Г3 — «Готово» 3, триаж G10/S3:
      chain выведен из ядра (SKILLS без chain, skills/chain снят); --check
      находит выведенный бандл по образцу legacy_warnings и не удаляет его
invariant: docs/plans/harness-agnostic.md#критерии-готовности — install writes <project>/.agents/skills and clears legacy entries (symlinks removed, real copies archived and removed); symlinked roots pointing elsewhere are never followed; --check is read-only and deletes nothing
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
INSTALL = REPO / "scripts" / "install.sh"
SKILLS = ("kb-search", "kb-curate", "init", "grilling", "to-tickets", "ship", "orchestrator", "testing", "critic", "onto-doc", "pack", "deliver", "simplified-technical-russian")
RETIRED = ("chain", "migrate")

# Method-section files shipped inside the bundles (bundle-references 01);
# listed from disk, so a new references/ file joins this check by itself.
REFERENCES = sorted(
    (path.parent.parent.name, f"references/{path.name}")
    for path in REPO.glob("skills/*/references/*.md")
)


def run(project: Path, *flags: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(INSTALL), *flags, str(project)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def output(result: subprocess.CompletedProcess[str]) -> str:
    return result.stdout + result.stderr


# A digit or a Russian numeral — nominative plus the oblique case forms that
# precede a counted noun — right before «скилл»/«бандл»: a stale count snapshot.
# The left lookbehind keeps a numeral hidden inside a word («смотри скиллы»)
# from firing. Declared blind spots: instrumental forms («девятью»), compound
# numerals («двадцать один»), a count after the noun and a count separated
# from the noun by another word.
COUNTED_NOUN = re.compile(
    r"(?<![а-яёa-z\d])"
    r"(?:\d+"
    r"|один|одна|одно|одни"
    r"|дв[ае]|двух|двумя"
    r"|три|тр[её]х|тремя"
    r"|четыре|четыр[её]х"
    r"|пять|пяти"
    r"|шесть|шести"
    r"|семь|семи"
    r"|восемь|восьми"
    r"|девять|девяти"
    r"|десять|десяти)"
    r"\s+(?:скилл|бандл)",
    re.IGNORECASE,
)


def _usage_listing(source: str) -> list[str]:
    """Bundle names as the usage heredoc lists them under the (default) row.

    The listing is the indented name rows after the "(default)" row; a row that
    starts an option description ends it. Name-shaped tokens only, so a
    reworded header row with the same listing stays green.
    """
    if "cat <<'EOF'" not in source:
        return []
    usage = source.split("cat <<'EOF'\n", 1)[1].split("\nEOF", 1)[0]
    names: list[str] = []
    in_listing = False
    for line in usage.splitlines():
        if not in_listing:
            if "(default)" in line:
                in_listing = True
            continue
        stripped = line.strip()
        if not stripped or stripped.startswith("--") or not line.startswith("  "):
            break
        names.extend(part for part in (piece.strip() for piece in stripped.split(","))
                     if re.fullmatch(r"[a-z0-9][a-z0-9-]*", part))
    return names


def _parity_errors(root: Path) -> list[str]:
    """Every violated bundle-parity rule; empty means the carriers agree.

    The installer array is the machine source; the parsed variable is not
    named SKILLS — that name is taken by this module's tuple, itself a carrier
    under check.
    """
    errors: list[str] = []
    install = root / "scripts" / "install.sh"
    if not install.is_file():
        return ["parity: scripts/install.sh is missing"]
    source = install.read_text("utf-8")
    match = re.search(r"^readonly SKILLS=\(([^)]*)\)", source, re.MULTILINE)
    if not match:
        return ["parity: install.sh carries no readonly SKILLS array"]
    bundles = match.group(1).split()

    index = root / "skills" / "README.md"
    listed: list[str] = []
    if not index.is_file():
        errors.append("parity: skills/README.md is missing")
    else:
        listed = re.findall(r"^- \[([a-z0-9-]+)/\]\(",
                            index.read_text("utf-8"), re.MULTILINE)
    for name in bundles:
        if name not in listed:
            errors.append(f"parity: skills/README.md misses the {name} bundle")
    for name in listed:
        if name not in bundles:
            errors.append(f"parity: skills/README.md lists a phantom {name} bundle")
    if sorted(listed) != sorted(bundles):
        errors.append("parity: skills/README.md is not a permutation of the "
                      "installer array (duplicate row?)")

    names = _usage_listing(source)
    if names != bundles:
        errors.append(f"parity: the usage listing {names} drifts from "
                      f"the installer array {bundles}")

    own_source = root / "tests" / "test_install.py"
    if not own_source.is_file():
        errors.append("parity: tests/test_install.py is missing")
    else:
        declared_match = re.search(r"^SKILLS = \(([^)]*)\)",
                                   own_source.read_text("utf-8"), re.MULTILINE)
        if not declared_match:
            errors.append("parity: tests/test_install.py carries no SKILLS tuple")
        else:
            declared = [part.strip().strip("\"'")
                        for part in declared_match.group(1).split(",")
                        if part.strip()]
            if declared != bundles:
                errors.append("parity: the test tuple drifts from the installer array")

    agents = root / "AGENTS.md"
    if not agents.is_file():
        errors.append("parity: AGENTS.md is missing")
    elif not re.search(r"^skills/\s+.*skills/README\.md",
                       agents.read_text("utf-8"), re.MULTILINE):
        errors.append("parity: the AGENTS.md layout row does not point at skills/README.md")
    return errors


def tree(root: Path) -> dict[str, tuple[str, int, int, str]]:
    """Every entry under root: kind, inode, mtime and content or link target.

    Inodes and mtimes make the comparison catch a rewritten-but-equal file or a
    replaced symlink, which a content-only diff would miss.
    """
    rows: dict[str, tuple[str, int, int, str]] = {}
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        base = Path(dirpath)
        for name in dirnames + filenames:
            path = base / name
            stat = path.lstat()
            if path.is_symlink():
                kind, extra = "link", os.readlink(path)
            elif path.is_dir():
                kind, extra = "dir", ""
            else:
                kind = "file"
                extra = hashlib.sha256(path.read_bytes()).hexdigest()
            rows[str(path.relative_to(root))] = (kind, stat.st_ino, stat.st_mtime_ns, extra)
    return rows


def assert_links(project: Path) -> None:
    dest = project / ".agents" / "skills"
    assert dest.is_dir() and not dest.is_symlink()
    for name in SKILLS:
        path = dest / name
        assert path.is_symlink(), f"{name} is not a symlink"
        assert path.resolve() == (REPO / "skills" / name).resolve()
        assert (path / "SKILL.md").is_file()


def assert_no_derived_files(directory: Path) -> None:
    assert not list(directory.rglob("__pycache__"))
    assert not list(directory.rglob("*.pyc"))


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = tmp_path / "project"
    root.mkdir()
    (root / "AGENTS.md").write_text("# project\n", encoding="utf-8")
    (root / ".gitignore").write_text(".scratch/\n", encoding="utf-8")
    (root / "docs").mkdir()
    (root / "docs" / "README.md").write_text("# docs\n", encoding="utf-8")
    return root


def test_installer_is_executable() -> None:
    """spec: docs/plans/harness-agnostic.md#Г1 — `scripts/install.sh <project>` is the install channel."""
    assert INSTALL.is_file()
    assert os.access(INSTALL, os.X_OK), "install.sh must be executable"


def test_bundle_carriers_stay_in_parity_with_the_installer() -> None:
    """spec: docs/plans/review-loose-ends.md#Г1 — the installer array is the
    machine source; the index, the usage listing, this file's tuple and the
    AGENTS.md layout row agree with it, both ways: no missing, no phantom."""
    assert _parity_errors(REPO) == []


def test_parity_can_fail(tmp_path: Path) -> None:
    """invariant: docs/plans/review-loose-ends.md#критерии-готовности — the parity check
    catches a dropped index row, a phantom bundle, a cut layout link and a
    deleted index (mutation probes)."""
    assert _parity_errors(REPO) == []

    install_source = INSTALL.read_text("utf-8")
    index_source = (REPO / "skills" / "README.md").read_text("utf-8")
    agents_source = (REPO / "AGENTS.md").read_text("utf-8")
    own_source = Path(__file__).read_text("utf-8")

    def carriers(readme: str | None, agents: str = agents_source) -> Path:
        root = tmp_path / "carriers"
        shutil.rmtree(root, ignore_errors=True)
        (root / "scripts").mkdir(parents=True)
        (root / "skills").mkdir()
        (root / "tests").mkdir(parents=True)
        (root / "scripts" / "install.sh").write_text(install_source, "utf-8")
        if readme is not None:
            (root / "skills" / "README.md").write_text(readme, "utf-8")
        (root / "AGENTS.md").write_text(agents, "utf-8")
        (root / "tests" / "test_install.py").write_text(own_source, "utf-8")
        return root

    # A dropped index row: the kb-curate entry with its wrapped second line.
    kept: list[str] = []
    skipping = False
    for line in index_source.splitlines(keepends=True):
        if line.startswith("- ["):
            skipping = line.startswith("- [kb-curate/")
        if not skipping:
            kept.append(line)
    dropped_row = "".join(kept)
    assert dropped_row != index_source
    errors = _parity_errors(carriers(dropped_row))
    assert any("misses the kb-curate bundle" in error for error in errors), errors

    # A phantom bundle joins the index.
    phantom = index_source + "- [extra-skill/](extra-skill/SKILL.md) — фантом.\n"
    errors = _parity_errors(carriers(phantom))
    assert any("lists a phantom extra-skill bundle" in error for error in errors), errors

    # A duplicated index row keeps both names present yet is not equality
    # (panel probe: the old two-way membership check stayed green on it).
    ship_row = next(line for line in index_source.splitlines()
                    if line.startswith("- [ship/]"))
    duplicated = index_source.replace(ship_row, ship_row + "\n" + ship_row, 1)
    errors = _parity_errors(carriers(duplicated))
    assert any("not a permutation" in error for error in errors), errors

    # The AGENTS.md layout row loses the pointer to the index.
    cut_link = agents_source.replace("индекс — skills/README.md", "индекс")
    assert cut_link != agents_source
    errors = _parity_errors(carriers(index_source, cut_link))
    assert any("does not point at skills/README.md" in error for error in errors), errors

    # The index is gone.
    errors = _parity_errors(carriers(None))
    assert any("skills/README.md is missing" in error for error in errors), errors

def test_harnesses_carries_no_bundle_count() -> None:
    """spec: docs/plans/review-loose-ends.md#Г3 — harnesses.md and
    skills/README.md name no count before «скилл»/«бандл» (the second file
    added with the marketplace-plugin channel, panel mp-01)."""
    for rel in ("docs/reference/harnesses.md", "skills/README.md"):
        text = (REPO / rel).read_text("utf-8")
        match = COUNTED_NOUN.search(text)
        assert match is None, \
            f"{rel}: a count snapshot before a counted noun: {match.group(0)!r}"
    text = (REPO / "docs" / "reference" / "harnesses.md").read_text("utf-8")
    # «Готово» 3: the enumeration is replaced by a pointer, so the pointer must be there.
    assert "skills/README.md" in text, "harnesses.md must point at the skills index"
    # The guard catches oblique-case counts too (panel probe: «восьми бандлов»).
    probe = text.replace("состав называет индекс", "состав из девяти скиллов называет")
    assert COUNTED_NOUN.search(probe) is not None, "oblique-case counts must redden"
    # A numeral hidden inside a word must not fire (probe of the left lookbehind).
    assert COUNTED_NOUN.search("смотри скиллы и внутри бандла") is None


# core-team-boundaries 01 («Готово» 1, триаж G17): the named carriers of the
# retired bundle count. The criterion's artifact is the literal grep of the
# retired word, and the check scans exactly that lexeme. A digit snapshot
# («11 бандлов») is outside the artifact's scope — a named gap in the unit
# leads: a numeral scan over the chronicle would redden legitimate historical
# counts (the consumer-registry fact «9 бандлах v0.6.0»).
COUNT_CARRIERS = (
    "docs/plans/standards-autoship.md",
    "docs/reference/harnesses.md",
    "tests/test_pack_channel.py",
    "tests/test_install.py",
)
# Split literal: this file is itself a scanned carrier, the contiguous word
# would self-match.
RETIRED_COUNT = "один" "надцать"


def _hardcoded_count_errors(root: Path) -> list[str]:
    """Every named carrier still hardcoding the retired count; empty is sound."""
    errors: list[str] = []
    for rel in COUNT_CARRIERS:
        path = root / rel
        if not path.is_file():
            errors.append(f"count carrier missing: {rel}")
            continue
        if RETIRED_COUNT in path.read_text("utf-8").lower():
            errors.append(f"hardcoded bundle count in {rel}")
    return errors


def test_bundle_count_is_derived_from_skills() -> None:
    """spec: docs/plans/core-team-boundaries.md#Г1 — «Готово» 1, критерий 4:
    число бандлов выводится из массива SKILLS — паритет имён носителей с
    массивем (а значит, и равенство чисел) сторожит _parity_errors, повторного
    разбора массива здесь нет; уникальная часть — скан носителей счётчика."""
    assert _parity_errors(REPO) == []
    assert _hardcoded_count_errors(REPO) == []


def test_derived_count_check_can_fail(tmp_path: Path) -> None:
    """invariant: docs/plans/core-team-boundaries.md#готово — «Готово» 1,
    критерий 4: the count check reddens on a hardcoded counter in a seeded
    carrier and on a lost carrier; the probe starts from the sound repo and
    mutates seeded files, so a real carrier reddens the test above."""
    assert _hardcoded_count_errors(REPO) == []
    rel = COUNT_CARRIERS[0]
    seeded = tmp_path / rel
    seeded.parent.mkdir(parents=True)
    seeded.write_text(f"Состав бандлов — {RETIRED_COUNT}.\n", "utf-8")
    errors = _hardcoded_count_errors(tmp_path)
    assert f"hardcoded bundle count in {rel}" in errors, errors
    seeded.write_text("Состав бандлов выводится из массива SKILLS.\n", "utf-8")
    errors = _hardcoded_count_errors(tmp_path)
    assert f"hardcoded bundle count in {rel}" not in errors, errors
    assert any("count carrier missing" in error for error in errors), errors
    empty = tmp_path / "empty"
    empty.mkdir()
    assert len(_hardcoded_count_errors(empty)) == len(COUNT_CARRIERS)


def test_onto_doc_joins_the_install_channel(project: Path) -> None:
    """spec: docs/plans/onto-doc.md#Г3 — onto-doc joins the install
    channel; all three carriers name it: the installer list, the usage line
    and the link/check output."""
    source = INSTALL.read_text("utf-8")
    assert re.search(r"readonly SKILLS=.*\bonto-doc\b", source), \
        "install.sh must list the onto-doc bundle"
    usage = run(project, "--help")
    assert usage.returncode == 0, output(usage)
    assert "onto-doc" in usage.stdout, "the usage line must name onto-doc"

    install = run(project)
    assert install.returncode == 0, output(install)
    assert any(f"onto-doc -> " in line or f"unchanged onto-doc" in line
               for line in install.stdout.splitlines())
    check = run(project, "--check")
    assert check.returncode == 0, output(check)
    assert "ok onto-doc (link)" in check.stdout


def test_fresh_install_links_every_bundle_and_writes_nothing_else(
    project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """spec: docs/plans/onto-doc.md#Г3 — every bundle linked under .agents/skills."""
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    before = tree(project)
    result = run(project)
    assert result.returncode == 0, output(result)
    assert_links(project)

    after = tree(project)
    added = set(after) - set(before)
    assert added, "the install created nothing"
    assert all(path == ".agents" or path.startswith(".agents/") for path in added), added
    for path, state in before.items():
        assert after[path] == state, f"install touched pre-existing {path}"

    for legacy in (".dsh",):
        assert not (project / legacy).exists(), f"install wrote into {legacy}"
    assert not list(home.iterdir()), "install wrote into $HOME (no global install)"
    for name in SKILLS:
        assert name in result.stdout


def test_second_install_is_idempotent(project: Path) -> None:
    """spec: docs/plans/workflow-skills.md#Г5 — a second run makes no change."""
    first = run(project)
    assert first.returncode == 0, output(first)
    before = tree(project)

    second = run(project)
    assert second.returncode == 0, output(second)
    assert tree(project) == before
    assert all(f"unchanged {name}" in second.stdout for name in SKILLS)


def test_check_is_clean_and_read_only(project: Path) -> None:
    """spec: docs/plans/workflow-skills.md#Г5 — `--check` exits 0 when every link points at this repo."""
    install = run(project)
    assert install.returncode == 0, output(install)
    before = tree(project)

    result = run(project, "--check")
    assert result.returncode == 0, output(result)
    assert "check: ok" in result.stdout
    for name in SKILLS:
        assert f"ok {name}" in result.stdout
    assert tree(project) == before, "--check must not write"


def test_check_on_a_fresh_project_names_every_missing_skill_without_writing(tmp_path: Path) -> None:
    """spec: docs/plans/workflow-skills.md#Г5 — every missing skill is named; the check still writes nothing."""
    fresh = tmp_path / "fresh"
    fresh.mkdir()
    result = run(fresh, "--check")
    assert result.returncode == 1
    for name in SKILLS:
        assert f"drift: {name}:" in output(result)
    assert not (fresh / ".agents").exists()


def test_check_names_each_missing_or_wrong_link(project: Path) -> None:
    """spec: docs/plans/workflow-skills.md#Г5 — a missing or wrong link is named with exit 1 (mutation probe)."""
    install = run(project)
    assert install.returncode == 0, output(install)
    dest = project / ".agents" / "skills"

    (dest / "kb-curate").unlink()
    missing = run(project, "--check")
    assert missing.returncode == 1
    assert any(line.startswith("drift: kb-curate:") for line in output(missing).splitlines())
    assert any(line.startswith("ok kb-search") for line in output(missing).splitlines())

    relink = run(project)
    assert relink.returncode == 0, output(relink)
    (dest / "ship").unlink()
    missing_workflow = run(project, "--check")
    assert missing_workflow.returncode == 1
    assert any(line.startswith("drift: ship:")
               for line in output(missing_workflow).splitlines())
    assert any(line.startswith("ok testing")
               for line in output(missing_workflow).splitlines())

    relink = run(project)
    assert relink.returncode == 0, output(relink)
    (dest / "init").unlink()
    os.symlink(REPO / "skills" / "kb-search", dest / "init")
    wrong = run(project, "--check")
    assert wrong.returncode == 1
    drift = [line for line in output(wrong).splitlines() if line.startswith("drift: init:")]
    assert drift, "a wrong symlink must be named"
    assert "wrong symlink" in drift[0]


def test_check_warns_about_legacy_entries_without_deleting_them(project: Path) -> None:
    """spec: docs/reference/harnesses.md#корни-скиллов — legacy .dsh links warn, never fail."""
    install = run(project)
    assert install.returncode == 0, output(install)

    dsh = project / ".dsh" / "skills"
    dsh.mkdir(parents=True)
    os.symlink(REPO / "skills" / "kb-search", dsh / "kb-search")

    before = tree(project)
    result = run(project, "--check")
    assert result.returncode == 0, output(result)
    assert "check: ok" in result.stdout
    text = output(result)
    assert "warning: legacy .dsh/skills/kb-search" in text
    assert "(100)" in text and "(200)" in text and "shadows" in text
    assert tree(project) == before, "--check must not touch a legacy entry"


def test_check_warns_about_broken_consumer_pytest_config(project: Path) -> None:
    """Issue 18: explicit norecursedirs without .* or .agents enters .agents/worktrees."""
    install = run(project)
    assert install.returncode == 0, output(install)
    config = project / "pytest.ini"
    config.write_text("[pytest]\nnorecursedirs = vendor .scratch\n", encoding="utf-8")
    before = tree(project)
    result = run(project, "--check")
    assert result.returncode == 0, output(result)
    assert "check: ok" in result.stdout
    text = output(result)
    assert "warning: pytest.ini:2: norecursedirs = vendor .scratch" in text
    assert ".agents/worktrees" in text
    assert tree(project) == before, "--check must not touch the consumer pytest config"


def test_pytest_config_warning_accepts_dot_exclusions_and_testpaths(project: Path) -> None:
    """Issue 18: .*, .agents or testpaths — silence; dropping .* brings the warning back."""
    install = run(project)
    assert install.returncode == 0, output(install)
    config = project / "pytest.ini"
    config.write_text("[pytest]\nnorecursedirs = vendor .*\n", encoding="utf-8")
    quiet = run(project, "--check")
    assert quiet.returncode == 0, output(quiet)
    assert "warning: pytest.ini" not in output(quiet)

    config.write_text("[pytest]\nnorecursedirs = vendor .agents\n", encoding="utf-8")
    quiet = run(project, "--check")
    assert quiet.returncode == 0, output(quiet)
    assert "warning: pytest.ini" not in output(quiet)

    config.write_text(
        "[pytest]\nnorecursedirs = vendor\ntestpaths = tests\n", encoding="utf-8")
    quiet = run(project, "--check")
    assert quiet.returncode == 0, output(quiet)
    assert "warning: pytest.ini" not in output(quiet)

    # Mutation: drop `.*` — the warning must come back.
    config.write_text("[pytest]\nnorecursedirs = vendor\n", encoding="utf-8")
    mutated = run(project, "--check")
    assert mutated.returncode == 0, output(mutated)
    assert "warning: pytest.ini:2: norecursedirs = vendor" in output(mutated)


def test_check_warns_about_broken_pyproject_pytest_config(project: Path) -> None:
    """Issue 18: pyproject is the fallback only when pytest.ini is absent."""
    install = run(project)
    assert install.returncode == 0, output(install)
    pyproject = project / "pyproject.toml"
    pyproject.write_text(
        '[tool.pytest.ini_options]\nnorecursedirs = ["vendor", ".scratch"]\n',
        encoding="utf-8")
    result = run(project, "--check")
    assert result.returncode == 0, output(result)
    text = output(result)
    assert "warning: pyproject.toml:2: norecursedirs" in text
    assert ".agents/worktrees" in text

    # pytest.ini exists and is safe: pytest ignores the pyproject options.
    (project / "pytest.ini").write_text(
        "[pytest]\nnorecursedirs = vendor .*\n", encoding="utf-8")
    quiet = run(project, "--check")
    assert quiet.returncode == 0, output(quiet)
    assert "warning: pyproject.toml" not in output(quiet)


def test_dry_run_warns_about_broken_pytest_config_without_writing(project: Path) -> None:
    """Issue 18: the --dry-run preflight reports the broken config and writes nothing."""
    (project / "pytest.ini").write_text(
        "[pytest]\nnorecursedirs = vendor .scratch\n", encoding="utf-8")
    before = tree(project)
    result = run(project, "--dry-run")
    assert result.returncode == 0, output(result)
    assert "warning: pytest.ini:2: norecursedirs = vendor .scratch" in output(result)
    assert "would link kb-search" in result.stdout
    assert tree(project) == before


def test_install_removes_legacy_symlinks_to_the_producer(
    project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """invariant: docs/reference/harnesses.md#корни-скиллов — install removes legacy .dsh
    symlinks pointing into the producer; real directories not named after
    bundles, foreign targets and the producer itself are never touched."""
    monkeypatch.setenv("HOME", str(tmp_path))
    producer_before = {k: v for k, v in tree(REPO / "skills").items()
                       if "__pycache__" not in k}
    legacy = project / ".dsh" / "skills"
    legacy.mkdir(parents=True)
    # Per-bundle legacy symlinks in a real directory (form 1).
    os.symlink(REPO / "skills" / "kb-search", legacy / "kb-search")
    os.symlink(REPO / "skills" / "init", legacy / "init")
    # A real directory NOT named after a shipped bundle survives.
    real = legacy / "local-knowledge"
    real.mkdir()
    (real / "note.md").write_text("локальное знание\n", encoding="utf-8")
    # Negative boundaries: only symlinks into THIS repository are removed.
    foreign = project / "foreign-target"
    foreign.mkdir()
    os.symlink(foreign, legacy / "kb-curate")
    os.symlink(REPO / "skills" / "kb-search", legacy / "testing")
    os.symlink(REPO, legacy / "onto-doc")

    result = run(project)
    assert result.returncode == 0, output(result)
    assert_links(project)
    text = output(result)
    assert "removed legacy .dsh/skills/kb-search" in text
    assert "removed legacy .dsh/skills/init" in text
    assert not (legacy / "kb-search").exists()
    assert not (legacy / "init").exists()
    assert (real / "note.md").read_text(encoding="utf-8") == "локальное знание\n"
    assert (legacy / "kb-curate").is_symlink(), "a foreign-target symlink must survive"
    assert (legacy / "testing").is_symlink(), "a name-target mismatch must survive"
    assert (legacy / "onto-doc").is_symlink(), "a producer-root target must survive"
    assert {k: v for k, v in tree(REPO / "skills").items()
            if "__pycache__" not in k} == producer_before


def test_copy_install_removes_legacy_symlinks(project: Path) -> None:
    """spec: docs/reference/harnesses.md#что-это-значит-для-проекта — install-режимы (link/copy) сносят
    legacy-симлинк `.dsh/skills`, указывающий в `skills/` продюсера."""
    (project / ".dsh").mkdir()
    os.symlink(REPO / "skills", project / ".dsh" / "skills")

    result = run(project, "--copy")
    assert result.returncode == 0, output(result)
    text = output(result)
    assert "removed legacy .dsh/skills ->" in text
    assert not (project / ".dsh" / "skills").exists()
    assert (project / ".agents" / "skills" / "kb-search" / "SKILL.md").exists()


def test_pack_install_does_not_touch_legacy_roots(project: Path) -> None:
    """invariant: docs/plans/harness-agnostic.md#критерии-готовности — --pack-установка
    legacy-корни не трогает."""
    dsh = project / ".dsh" / "skills"
    dsh.mkdir(parents=True)
    os.symlink(REPO / "skills" / "kb-search", dsh / "kb-search")
    before = tree(project / ".dsh")

    result = run(project, "--pack", str(REPO / "skills" / "pack" / "reference-pack"))
    assert result.returncode == 0, output(result)
    assert tree(project / ".dsh") == before
    assert (dsh / "kb-search").is_symlink()


def test_install_archives_and_removes_real_legacy_copies(
    project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """spec: docs/plans/harness-agnostic.md#Г1 — реальные legacy-копии
    бандлов сносятся install-режимами с архивом; знание форка переживает
    снос."""
    monkeypatch.setenv("HOME", str(tmp_path))
    legacy = project / ".dsh" / "skills" / "kb-search"
    legacy.mkdir(parents=True)
    (legacy / "local-knowledge.md").write_text("локальное знание форка\n", encoding="utf-8")

    result = run(project)
    assert result.returncode == 0, output(result)
    assert "removed legacy copy .dsh/skills/kb-search (archived:" in output(result)
    assert not legacy.exists()
    archived = list((tmp_path / ".dsh" / "state" / "ontoship" / "legacy-archive")
                    .glob("*/.dsh/kb-search/local-knowledge.md"))
    assert len(archived) == 1
    assert archived[0].read_text(encoding="utf-8") == "локальное знание форка\n"

    project2 = tmp_path / "project2"
    legacy2 = project2 / ".dsh" / "skills" / "kb-search"
    legacy2.mkdir(parents=True)
    (legacy2 / "k.md").write_text("y\n", encoding="utf-8")
    result2 = run(project2, "--copy")
    assert result2.returncode == 0, output(result2)
    assert "removed legacy copy .dsh/skills/kb-search (archived:" in output(result2)
    assert not legacy2.exists()
    archived2 = list((tmp_path / ".dsh" / "state" / "ontoship" / "legacy-archive")
                     .glob("*/.dsh/kb-search/k.md"))
    assert len(archived2) == 1
    assert archived2[0].read_text(encoding="utf-8") == "y\n"


def test_install_refuses_when_archive_cannot_be_written(
    project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """spec: docs/plans/harness-agnostic.md#Г1 — отказ архивации —
    именованный отказ, каталог не тронут."""
    home = tmp_path / "home"
    home.mkdir()
    (home / ".dsh").mkdir()
    (home / ".dsh" / "state").write_text("not a directory\n", encoding="utf-8")
    monkeypatch.setenv("HOME", str(home))
    legacy = project / ".dsh" / "skills" / "kb-search"
    legacy.mkdir(parents=True)
    (legacy / "f.md").write_text("знание\n", encoding="utf-8")
    before = tree(project)

    result = run(project)
    assert result.returncode != 0
    assert "legacy archive" in output(result)
    assert tree(project) == before
    assert (legacy / "f.md").read_text(encoding="utf-8") == "знание\n"


def test_install_names_missing_home(
    project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """target: ревью nf10 (reviewer-code/tests, P3) — голый bash-выход
    «HOME: unbound variable» вместо именованного отказа; фикс называет отказ."""
    monkeypatch.delenv("HOME", raising=False)
    legacy = project / ".dsh" / "skills" / "kb-search"
    legacy.mkdir(parents=True)
    (legacy / "f.md").write_text("x\n", encoding="utf-8")

    result = run(project)
    assert result.returncode != 0
    assert "install: HOME is not set" in output(result)
    assert legacy.exists()


def test_check_names_real_legacy_copies_without_touching_them(
    project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """spec: docs/reference/harnesses.md#запасные-варианты-и-границы — --check называет реальную
    legacy-копию `.dsh`, read-only."""
    monkeypatch.setenv("HOME", str(tmp_path))
    install = run(project)
    assert install.returncode == 0, output(install)
    legacy = project / ".dsh" / "skills" / "kb-search"
    legacy.mkdir(parents=True)
    (legacy / "f.md").write_text("x\n", encoding="utf-8")
    before = tree(project)

    result = run(project, "--check")
    assert result.returncode == 0, output(result)
    text = output(result)
    assert "legacy .dsh/skills/kb-search is a real copy" in text
    assert "the next install removes it (archived)" in text
    assert tree(project) == before
    assert not (tmp_path / ".dsh" / "state" / "ontoship" / "legacy-archive").exists()


def test_dry_run_plans_real_legacy_copy_removal_without_writing(
    project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """invariant: docs/plans/install-dry-run.md#критерии-готовности — dry-run не пишет;
    план сноса реальной legacy-копии печатается без записи."""
    monkeypatch.setenv("HOME", str(tmp_path))
    legacy = project / ".dsh" / "skills" / "kb-search"
    legacy.mkdir(parents=True)
    (legacy / "f.md").write_text("x\n", encoding="utf-8")
    before = tree(project)

    result = run(project, "--dry-run")
    assert result.returncode == 0, output(result)
    text = output(result)
    assert "would remove legacy copy .dsh/skills/kb-search (archive:" in text
    assert "legacy-archive" in text
    assert tree(project) == before
    assert not (tmp_path / ".dsh" / "state" / "ontoship" / "legacy-archive").exists()


def test_dry_run_plans_legacy_removal_without_writing(project: Path) -> None:
    """invariant: docs/plans/install-dry-run.md#критерии-готовности — dry-run не пишет;
    план сноса legacy-симлинков печатается без записи."""
    dsh = project / ".dsh" / "skills"
    dsh.mkdir(parents=True)
    os.symlink(REPO / "skills" / "kb-search", dsh / "kb-search")
    before = tree(project)

    result = run(project, "--dry-run")
    assert result.returncode == 0, output(result)
    assert "would remove legacy .dsh/skills/kb-search" in output(result)
    assert tree(project) == before
    assert (dsh / "kb-search").is_symlink()


def test_install_never_follows_legacy_symlinks_outside_the_project(
    project: Path, tmp_path: Path
) -> None:
    """target: ревью nf08 (reviewer-code, P2) — install сносил записи во внешнем
    каталоге, достижимом через legacy-симлинк; фикс пропускает симлинк-корни и
    симлинк-base, не следуя по ним."""
    foreign = tmp_path / "foreign"
    foreign.mkdir()
    os.symlink(REPO / "skills" / "kb-search", foreign / "kb-search")
    dsh = project / ".dsh"
    dsh.mkdir()
    os.symlink(foreign, dsh / "skills")

    external = tmp_path / "external"
    (external / "skills").mkdir(parents=True)
    os.symlink(REPO / "skills" / "kb-search", external / "skills" / "kb-search")
    project2 = tmp_path / "project2"
    project2.mkdir()
    os.symlink(external, project2 / ".dsh")

    result = run(project)
    assert result.returncode == 0, output(result)
    assert (foreign / "kb-search").is_symlink(), \
        "install followed a legacy base symlink outside the project"
    result2 = run(project2)
    assert result2.returncode == 0, output(result2)
    assert (external / "skills" / "kb-search").is_symlink(), \
        "install followed a legacy root symlink outside the project"
    check = run(project, "--check")
    text = output(check)
    assert "remove it manually" in text, \
        "check must not promise removal where install does not follow symlinks"
    assert "the next install removes it" not in text


def test_chain_is_retired_from_the_core() -> None:
    """spec: docs/plans/core-team-boundaries.md#Г3 — «Готово» 3, критерий 1:
    ядро не поставляет chain: каталога skills/chain нет, массив установщика и
    кортеж этого файла его не несут; паритет носителей сторожит _parity_errors,
    уникальная часть — отсутствие каталога и имя в машинном источнике.
    spec: docs/plans/upgrade-engine.md#Г7 — migrate выведен тем же
    механизмом: имя в RETIRED_SKILLS, строки носителей сняты."""
    assert not (REPO / "skills" / "chain").exists(), \
        "skills/chain must be removed from the core"
    source = INSTALL.read_text("utf-8")
    match = re.search(r"^readonly SKILLS=\(([^)]*)\)", source, re.MULTILINE)
    assert match, "install.sh carries no readonly SKILLS array"
    for name in RETIRED:
        assert name not in match.group(1).split(), \
            f"the installer array still ships {name}"
        assert name not in SKILLS, f"the test tuple still ships {name}"
        assert name not in _usage_listing(source), \
            f"the usage listing still ships {name}"
    assert _parity_errors(REPO) == []


def test_check_names_a_retired_bundle_without_deleting_it(project: Path) -> None:
    """spec: docs/plans/core-team-boundaries.md#Г3 — «Готово» 3, критерий 3,
    триаж G10/S3: --check находит выведенный бандл по образцу legacy_warnings —
    находка «chain выведен — удали вручную», exit 0, запись не тронута; обе
    формы старой установки: висящий после снятия link и detached-копия.
    На базе падает именно отсутствием находки: базовый install ставит chain
    сам, запись нормализуется к засеянной форме до проверки (панель 03:
    падение от предусловия не доказывает критерий)."""
    install = run(project)
    assert install.returncode == 0, output(install)
    dest = project / ".agents" / "skills"
    chain = dest / "chain"
    # The base generation ships chain itself; drop its entry so the probe
    # seeds the old-install form instead of colliding with the precondition.
    if chain.is_symlink() or chain.exists():
        chain.unlink()
    clean = run(project, "--check")
    assert "выведен — удали вручную" not in output(clean), \
        "a clean install must not warn about a retired bundle"

    # A link install of the old generation: the source is gone, the link dangles.
    os.symlink(REPO / "skills" / "chain", chain)
    before = tree(project)
    result = run(project, "--check")
    assert "warning: chain выведен — удали вручную" in result.stderr, \
        "the retired-bundle finding is missing"
    assert result.returncode == 0, output(result)
    assert "check: ok" in result.stdout
    assert tree(project) == before, "--check must not touch a retired entry"
    chain.unlink()

    # A detached copy of the old generation: a real directory with content.
    chain.mkdir()
    (chain / "SKILL.md").write_text("# old chain\n", encoding="utf-8")
    before = tree(project)
    result = run(project, "--check")
    assert "warning: chain выведен — удали вручную" in result.stderr, \
        "the retired-bundle finding is missing"
    assert result.returncode == 0, output(result)
    assert tree(project) == before, "--check must not delete a retired copy"


def test_check_names_a_retired_bundle_in_legacy_roots(project: Path) -> None:
    """spec: docs/plans/core-team-boundaries.md#Г3 — «Готово» 3, критерий 3
    (панель 03, регрессия): база называла chain в legacy-корнях перебором
    SKILLS; после снятия находка обязана звучать и там — теперь только
    legacy-корень DSH `.dsh`, exit 0, запись не тронута."""
    install = run(project)
    assert install.returncode == 0, output(install)
    dest = project / ".agents" / "skills"
    if (dest / "chain").is_symlink() or (dest / "chain").exists():
        (dest / "chain").unlink()
    legacy = project / ".dsh" / "skills"
    legacy.mkdir(parents=True)
    os.symlink(REPO / "skills" / "chain", legacy / "chain")
    before = tree(project)
    result = run(project, "--check")
    text = result.stderr
    assert f"warning: chain выведен — удали вручную: {legacy / 'chain'}" in text
    assert result.returncode == 0, output(result)
    assert tree(project) == before, "--check must not touch a legacy retired entry"


def test_install_does_not_touch_a_retired_entry(project: Path, tmp_path: Path) -> None:
    """invariant: docs/plans/core-team-boundaries.md#готово — «Готово» 3,
    триаж G10: delete-пути нет — установка не трогает выведенный бандл.
    Link-часть краснеет на базе по существу: база считает chain живым и
    перепривязывает чужой симлинк к своему источнику. Copy-часть — инвариант
    выживания записи при любом исходе прогона (база отказывает целиком,
    финал ставит 10 бандлов мимо chain)."""
    dest = project / ".agents" / "skills"
    dest.mkdir(parents=True)
    # A foreign link: the retired entry points at its own target, not the repo.
    foreign = tmp_path / "foreign-chain"
    foreign.mkdir()
    (foreign / "SKILL.md").write_text("# local edits\n", encoding="utf-8")
    os.symlink(foreign, dest / "chain")
    before = tree(project)

    result = run(project)
    assert result.returncode == 0, output(result)
    after = tree(project)
    retired_before = {p: s for p, s in before.items()
                      if p.startswith(".agents/skills/chain")}
    retired_after = {p: s for p, s in after.items()
                     if p.startswith(".agents/skills/chain")}
    assert retired_after == retired_before, \
        "the install rewired or removed the retired entry"
    assert (dest / "chain" / "SKILL.md").read_text("utf-8") == "# local edits\n"

    copied = tmp_path / "copied"
    copied.mkdir()
    copy_dest = copied / ".agents" / "skills"
    copy_dest.mkdir(parents=True)
    (copy_dest / "chain").mkdir()
    (copy_dest / "chain" / "SKILL.md").write_text("# local edits\n", encoding="utf-8")
    before = tree(copied)
    result = run(copied, "--copy")
    after = tree(copied)
    retired_before = {p: s for p, s in before.items()
                      if p.startswith(".agents/skills/chain")}
    retired_after = {p: s for p, s in after.items()
                     if p.startswith(".agents/skills/chain")}
    assert retired_after == retired_before, \
        "the copy install touched the retired entry"
    if result.returncode == 0:
        added = set(after) - set(before)
        assert all(path == ".agents" or path.startswith(".agents/")
                   for path in added), added
        for path, state in before.items():
            # The skills root gains entries and the stamp lands in .agents, so
            # these two directories' mtime legitimately moves.
            if path in (".agents", ".agents/skills"):
                continue
            assert after[path] == state, f"copy install touched pre-existing {path}"


def test_copy_install_is_detached(tmp_path: Path) -> None:
    """spec: docs/plans/workflow-skills.md#Г5 — `--copy` produces real directories, not links."""
    project = tmp_path / "copied"
    project.mkdir()
    result = run(project, "--copy")
    assert result.returncode == 0, output(result)

    dest = project / ".agents" / "skills"
    for name in SKILLS:
        path = dest / name
        assert path.is_dir() and not path.is_symlink(), f"{name} is not a real directory"
        assert (path / "SKILL.md").is_file()
    assert (dest / "kb-search" / "gitmark.py").is_file()
    assert_no_derived_files(dest)

    check = run(project, "--check")
    assert check.returncode == 0, output(check)
    for name in SKILLS:
        assert f"ok {name} (copy)" in check.stdout


def test_second_copy_run_is_idempotent_and_detects_drift(tmp_path: Path) -> None:
    """spec: docs/plans/workflow-skills.md#Г5 — copies are checked by content; a changed or missing copy drifts."""
    project = tmp_path / "copied"
    project.mkdir()
    first = run(project, "--copy")
    assert first.returncode == 0, output(first)
    before = tree(project)

    second = run(project, "--copy")
    assert second.returncode == 0, output(second)
    assert tree(project) == before
    assert all(f"unchanged {name}" in second.stdout for name in SKILLS)

    # Mutation probe: a byte of drift inside a copy must be reported, with its name.
    (project / ".agents" / "skills" / "kb-curate" / "SKILL.md").write_text(
        "edited\n", encoding="utf-8")
    drifted = run(project, "--check")
    assert drifted.returncode == 1
    assert any(line.startswith("drift: kb-curate:")
               for line in output(drifted).splitlines())

    shutil.rmtree(project / ".agents" / "skills" / "init")
    missing = run(project, "--check")
    assert missing.returncode == 1
    assert any(line.startswith("drift: init:") for line in output(missing).splitlines())


def test_copy_install_refuses_to_overwrite_a_drifted_copy(tmp_path: Path) -> None:
    """invariant: docs/plans/harness-agnostic.md#критерии-готовности — a drifted copy is never overwritten and no half install happens."""
    project = tmp_path / "copied"
    project.mkdir()
    first = run(project, "--copy")
    assert first.returncode == 0, output(first)

    drifted = project / ".agents" / "skills" / "ship" / "SKILL.md"
    drifted.write_text("edited\n", encoding="utf-8")
    before = tree(project)

    second = run(project, "--copy")
    assert second.returncode != 0
    assert "copy differs" in output(second)
    assert drifted.read_text("utf-8") == "edited\n"
    assert tree(project) == before, "--copy must not overwrite or half-install"


def test_install_refuses_to_clobber_a_real_directory(project: Path) -> None:
    """invariant: docs/plans/harness-agnostic.md#критерии-готовности — a detached copy is never replaced by a link, and no half install happens."""
    occupied = project / ".agents" / "skills" / "kb-search"
    occupied.mkdir(parents=True)
    sentinel = occupied / "SKILL.md"
    sentinel.write_text("detached\n", encoding="utf-8")

    result = run(project)
    assert result.returncode != 0
    assert "refusing to replace" in output(result)
    assert sentinel.read_text("utf-8") == "detached\n"
    assert not (project / ".agents" / "skills" / "kb-curate").exists()
    assert not (project / ".agents" / "skills" / "init").exists()


def test_dry_run_plans_a_link_install_without_writing(tmp_path: Path) -> None:
    """spec: docs/plans/install-dry-run.md#Г1 — --dry-run prints the link plan and writes nothing."""
    project = tmp_path / "fresh"
    project.mkdir()
    before = tree(project)

    result = run(project, "--dry-run")
    assert result.returncode == 0, output(result)

    dest = project / ".agents" / "skills"
    assert f"would create {dest}" in result.stdout
    for name in SKILLS:
        assert f"would link {name} -> {REPO / 'skills' / name}" in result.stdout
    plan = [line for line in result.stdout.splitlines() if line.startswith("would link ")]
    assert len(plan) == len(SKILLS), plan
    assert not (project / ".agents").exists(), "--dry-run must not create the install root"
    assert tree(project) == before


def test_dry_run_reports_a_complete_link_install_as_unchanged(project: Path) -> None:
    """spec: docs/plans/install-dry-run.md#Г1 — an existing install is planned as unchanged, tree untouched."""
    install = run(project)
    assert install.returncode == 0, output(install)
    before = tree(project)

    result = run(project, "--dry-run")
    assert result.returncode == 0, output(result)
    for name in SKILLS:
        assert f"would leave {name} unchanged" in result.stdout
    plan = [line for line in result.stdout.splitlines() if line.startswith("would leave ")]
    assert len(plan) == len(SKILLS), plan
    assert "would create" not in result.stdout
    assert "would link" not in result.stdout
    assert tree(project) == before


def test_dry_run_runs_preflight_and_refuses_like_a_real_install(project: Path) -> None:
    """spec: docs/plans/install-dry-run.md#Г2 — the plan refuses a path a real install would refuse."""
    occupied = project / ".agents" / "skills" / "kb-search"
    occupied.mkdir(parents=True)
    sentinel = occupied / "SKILL.md"
    sentinel.write_text("detached\n", encoding="utf-8")
    before = tree(project)

    result = run(project, "--dry-run")
    assert result.returncode == 1
    assert "refusing to replace" in output(result)
    assert sentinel.read_text("utf-8") == "detached\n"
    assert not (project / ".agents" / "skills" / "kb-curate").exists()
    assert tree(project) == before


def test_dry_run_refuses_a_blocked_install_root(tmp_path: Path) -> None:
    """spec: docs/plans/install-dry-run.md#Г2 — a blocked root is refused, never planned as writable."""
    project = tmp_path / "blocked-root"
    project.mkdir()
    (project / ".agents").mkdir()
    (project / ".agents" / "skills").write_text("not a directory\n", encoding="utf-8")
    before = tree(project)

    result = run(project, "--dry-run")
    assert result.returncode == 1
    assert "refusing to replace a non-directory" in output(result)
    assert "would link" not in result.stdout, "a refused install must not print a plan"
    assert tree(project) == before

    parent_blocked = tmp_path / "blocked-parent"
    parent_blocked.mkdir()
    (parent_blocked / ".agents").write_text("not a directory\n", encoding="utf-8")
    parent_before = tree(parent_blocked)

    result = run(parent_blocked, "--dry-run")
    assert result.returncode == 1
    assert "refusing to replace a non-directory" in output(result)
    assert tree(parent_blocked) == parent_before


def test_dry_run_rejects_check(tmp_path: Path) -> None:
    """spec: docs/plans/install-dry-run.md#Г2 — --check conflicts with --dry-run."""
    project = tmp_path / "fresh"
    project.mkdir()
    before = tree(project)

    with_check = run(project, "--dry-run", "--check")
    assert with_check.returncode == 2
    assert "mutually exclusive" in output(with_check)

    assert tree(project) == before


def test_dry_run_plans_a_copy_install_without_writing(tmp_path: Path) -> None:
    """spec: docs/plans/install-dry-run.md#Г3 — --dry-run --copy prints the copy plan and writes nothing."""
    project = tmp_path / "fresh"
    project.mkdir()
    before = tree(project)

    result = run(project, "--dry-run", "--copy")
    assert result.returncode == 0, output(result)

    dest = project / ".agents" / "skills"
    assert f"would create {dest}" in result.stdout
    for name in SKILLS:
        assert f"would copy {name} -> {dest / name}" in result.stdout
    plan = [line for line in result.stdout.splitlines() if line.startswith("would copy ")]
    assert len(plan) == len(SKILLS), plan
    assert not (project / ".agents").exists(), "--dry-run must not create the install root"
    assert tree(project) == before


def test_dry_run_reports_a_complete_copy_install_as_unchanged(tmp_path: Path) -> None:
    """spec: docs/plans/install-dry-run.md#Г3 — an existing detached copy is planned as unchanged, tree untouched."""
    project = tmp_path / "copied"
    project.mkdir()
    install = run(project, "--copy")
    assert install.returncode == 0, output(install)
    before = tree(project)

    result = run(project, "--dry-run", "--copy")
    assert result.returncode == 0, output(result)
    for name in SKILLS:
        assert f"would leave {name} unchanged" in result.stdout
    plan = [line for line in result.stdout.splitlines() if line.startswith("would leave ")]
    assert len(plan) == len(SKILLS), plan
    assert "would create" not in result.stdout
    assert "would copy" not in result.stdout
    assert tree(project) == before


def test_dry_run_copy_refuses_a_drifted_copy_like_a_real_install(tmp_path: Path) -> None:
    """spec: docs/plans/install-dry-run.md#Г3 — a drifted copy gets copy differs, exit 1, no write."""
    project = tmp_path / "copied"
    project.mkdir()
    install = run(project, "--copy")
    assert install.returncode == 0, output(install)
    drifted = project / ".agents" / "skills" / "ship" / "SKILL.md"
    drifted.write_text("edited\n", encoding="utf-8")
    before = tree(project)

    result = run(project, "--dry-run", "--copy")
    assert result.returncode == 1
    assert "copy differs" in output(result)
    assert drifted.read_text("utf-8") == "edited\n"
    assert tree(project) == before


def test_usage_names_dry_run(tmp_path: Path) -> None:
    """spec: docs/plans/install-dry-run.md#Г4 — usage and the script header name the mode."""
    result = run(tmp_path, "--help")
    assert result.returncode == 0, output(result)
    assert "--dry-run" in result.stdout

    header = INSTALL.read_text(encoding="utf-8").splitlines()[:12]
    assert any("--dry-run" in line for line in header), "the script header must document --dry-run"


def test_install_carries_bundle_references(tmp_path: Path) -> None:
    """spec: docs/plans/bundle-references.md#Г4 — both install forms
    deliver the bundles' references/: links resolve into the repo bundles,
    a detached copy carries the files, and --check names a copy that lost
    one (spec «Готово» 4; the runner channel is proved by ticket 03)."""
    linked = tmp_path / "linked"
    linked.mkdir()
    install = run(linked)
    assert install.returncode == 0, output(install)
    for name, ref in REFERENCES:
        assert (linked / ".agents" / "skills" / name / ref).is_file(), \
            f"{name}/{ref} missing after link install"

    copied = tmp_path / "copied"
    copied.mkdir()
    copy = run(copied, "--copy")
    assert copy.returncode == 0, output(copy)
    for name, ref in REFERENCES:
        assert (copied / ".agents" / "skills" / name / ref).is_file(), \
            f"{name}/{ref} missing after copy install"

    # Mutation probe: references/ lost from a copy drifts --check by name.
    # The green --check before the mutation pins the drift on this file.
    before = run(copied, "--check")
    assert before.returncode == 0, output(before)
    (copied / ".agents" / "skills" / "ship" / "references"
     / "review-panel.md").unlink()
    drifted = run(copied, "--check")
    assert drifted.returncode == 1
    assert any(line.startswith("drift: ship:")
               for line in output(drifted).splitlines())


# Method-section references inside shipped skill bodies: a bundle-relative
# path to method-phases.md or quality-rule.md must resolve inside the
# installed tree (canon-section-in-bundles 01).
SECTION_REF = re.compile(
    r"((?:\.\./[a-z0-9-]+/)?references/(?:method-phases|quality-rule)\.md)")


def _section_refs_resolve(project: Path) -> list[str]:
    errors: list[str] = []
    dest = project / ".agents" / "skills"
    for name in SKILLS:
        text = (dest / name / "SKILL.md").read_text("utf-8")
        for ref in SECTION_REF.findall(text):
            if not (dest / name / ref).is_file():
                errors.append(f"{name}: {ref} does not resolve after install")
    return errors


def test_method_section_references_resolve_after_install(tmp_path: Path) -> None:
    """spec: docs/plans/canon-section-in-bundles.md#Г2 — link и copy
    ставят method-phases.md; каждая ссылка скилла на секцию (и на
    quality-rule.md) резолвится в дереве установки."""
    linked = tmp_path / "linked"
    linked.mkdir()
    install = run(linked)
    assert install.returncode == 0, output(install)
    assert (linked / ".agents" / "skills" / "ship" / "references"
            / "method-phases.md").is_file()
    assert _section_refs_resolve(linked) == []

    copied = tmp_path / "copied"
    copied.mkdir()
    copy = run(copied, "--copy")
    assert copy.returncode == 0, output(copy)
    assert (copied / ".agents" / "skills" / "ship" / "references"
            / "method-phases.md").is_file()
    assert _section_refs_resolve(copied) == []

    # Mutation probe: a dangling section reference in a copy reddens with
    # the skill's name. The wrong target still matches the section-reference
    # shape, so the failure is the missing file, not the regex.
    critic_body = (copied / ".agents" / "skills" / "critic" / "SKILL.md")
    critic_body.write_text(
        critic_body.read_text("utf-8")
        .replace("../ship/references/method-phases.md",
                 "../grilling/references/method-phases.md"), "utf-8")
    errors = _section_refs_resolve(copied)
    assert any(error.startswith("critic:") for error in errors), errors


def test_copy_install_carries_the_role_registry(tmp_path: Path) -> None:
    """spec: docs/plans/role-registry.md#Г4 — the bundle is installed
    whole, so roles.py rides along into a detached copy install."""
    project = tmp_path / "copied"
    project.mkdir()
    result = run(project, "--copy")
    assert result.returncode == 0, output(result)

    registry = project / ".agents" / "skills" / "init" / "roles.py"
    assert registry.is_file(), "the init bundle must carry roles.py"

SCHEMA = REPO / "upgrade" / "stamp.schema.json"


def test_install_writes_stamp_once(project: Path) -> None:
    """spec: docs/plans/upgrade-engine.md#Г5 — install.sh пишет печать
    `.agents/ontoship.json` схемы `ontoship-stamp/1`; повтор не плодит
    дубль, поле раскладки — `unknown`; --check и --dry-run печать не пишут.
    Ожидание формы — `upgrade/stamp.schema.json`, не код установщика."""
    stamp = project / ".agents" / "ontoship.json"
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    result = run(project)
    assert result.returncode == 0, output(result)
    assert stamp.is_file(), "install.sh did not write the version stamp"
    written = json.loads(stamp.read_text(encoding="utf-8"))
    assert sorted(written) == sorted(schema["required"])
    assert written["schema"] == schema["properties"]["schema"]["const"]
    assert written["channel"] == "link"
    assert written["layout"] == "unknown"
    assert written["packages"] == []
    assert re.fullmatch(schema["properties"]["version"]["pattern"],
                        written["version"]), written["version"]
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", written["date"]), written["date"]

    first = stamp.read_bytes()
    again = run(project)
    assert again.returncode == 0, output(again)
    assert stamp.read_bytes() == first, "a second install rewrote the stamp"

    stamp.unlink()
    check = run(project, "--check")
    assert check.returncode == 0, output(check)
    assert not stamp.exists(), "--check wrote the stamp"

    dry = run(project, "--dry-run")
    assert dry.returncode == 0, output(dry)
    assert not stamp.exists(), "--dry-run wrote the stamp"
    assert "would write" in dry.stdout


def test_install_removes_legacy_project_layout(
    project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """spec: docs/plans/roles-layout-live-source.md#Г2 — локальный реестр
    ролей удаляется установкой ядра с именованной копией."""
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("DSH_HOME", raising=False)
    config = project / ".agents" / "config.toml"
    config.parent.mkdir(parents=True)
    config.write_text("[agents.reviewer-code]\nmodel = \"probe\"\n", "utf-8")

    result = run(project)
    assert result.returncode == 0, output(result)
    assert "removed legacy .agents/config.toml" in output(result)
    assert not config.exists()
    copies = list((home / ".dsh" / "state" / "ontoship").glob("*.config.toml.*.toml"))
    assert len(copies) == 1, copies
    assert copies[0].read_text("utf-8") == "[agents.reviewer-code]\nmodel = \"probe\"\n"


def test_check_reports_legacy_project_layout_without_removing_it(
    project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """spec: docs/plans/roles-layout-live-source.md#Г2 — --check только
    называет локальный файл раскладки."""
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("DSH_HOME", raising=False)
    assert run(project).returncode == 0
    config = project / ".agents" / "config.toml"
    config.write_text("[agents.critic]\nmodel = \"probe\"\n", "utf-8")

    result = run(project, "--check")
    assert result.returncode == 0, output(result)
    assert "legacy project layout .agents/config.toml" in output(result)
    assert config.exists()
    assert not (home / ".dsh" / "state" / "ontoship").exists()


def test_dry_run_plans_legacy_project_layout_removal_without_writing(
    project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """spec: docs/plans/roles-layout-live-source.md#Г2 — --dry-run печатает
    план и не удаляет реестр."""
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("DSH_HOME", raising=False)
    config = project / ".agents" / "config.toml"
    config.parent.mkdir(parents=True)
    config.write_text("[agents.critic]\nmodel = \"probe\"\n", "utf-8")

    result = run(project, "--dry-run")
    assert result.returncode == 0, output(result)
    assert "would remove legacy .agents/config.toml" in output(result)
    assert config.exists()
    assert not (home / ".dsh" / "state" / "ontoship").exists()


def test_pack_install_does_not_touch_legacy_project_layout(
    project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """spec: docs/plans/roles-layout-live-source.md#Г2 — pack-only
    установка локальный файл раскладки не трогает."""
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("DSH_HOME", raising=False)
    config = project / ".agents" / "config.toml"
    config.parent.mkdir(parents=True)
    config.write_text("[agents.critic]\nmodel = \"probe\"\n", "utf-8")

    result = run(project, "--pack", str(REPO / "skills" / "pack" / "reference-pack"))
    assert result.returncode == 0, output(result)
    assert config.exists()
    assert config.read_text("utf-8") == "[agents.critic]\nmodel = \"probe\"\n"
