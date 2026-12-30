"""Spec tests for the UTR core bundle (utr-adoption ticket 01).

spec: docs/plans/utr-adoption.md#Г1 — вендоренная копия upstream, глоссарий
      метода и состав установки
spec: docs/plans/utr-adoption.md#Г2 — глобальное правило УТР и управляемый
      блок init
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BUNDLE = REPO / "skills" / "simplified-technical-russian"
UPSTREAM_COMMIT = "6994651c03178d02431fe7f692fdb3c94a5ba825"
UPSTREAM_FILES = {
    "AGENTS.md": "d7873e036dd5686d9a0e8c0fb037d5054ee13a5ca663e5433f169d4f8a8308f7",
    "CHANGELOG.md": "198b3db6b2c568e8eb99a4646572b3fa7838965893ca35e88e98de40be7d6409",
    "examples/before-after.md": "dff6b6ee3f58db4c7ab2c6a7f5be6afbc62b994f95e8bda3cdfcd29a6d5df7c3",
    ".gitignore": "e5dd7ed9479dc86a75edeee5f1a3679c4f1f9946668a0551d56002c1927291c4",
    "LICENSE": "83244415b1b912e9f128b203d48ec0719412e9b8d1123e663a26df74663ebe36",
    "README.md": "27a19337308fb8a6f2630be54517e2b1ccb9fbe3669a5e2a730722adeffd2be9",
    "references/checklist.md": "04d0fcc43f59ae0d34baf3906a8903400973d973ac552f337671e5f6437bd604",
    "references/code-comments.md": "2ec3dd832622c5d257e2a874a2f415261b576815dd3a68b26d630ce48773d49d",
    "references/glossary.example.json": "f5a2e4f3436882ab8fe07e4a58023f0e4b1ecbefad12181ce226373a51424622",
    "references/gost-58049-utr.md": "4a71689442d1df31a17c42bd03b7c0ef33641f5862e8e0698f066d7022ec6bae",
    "references/lexicon.md": "1e30f127261968691de83414f62796f1fe23dfbbb986882fb3b345eec291919a",
    "scripts/utr_lint.py": "a0dd7791c40fc4806a6e3777bbfb16bd96ef1215866dcf4cdc932e098a84d49d",
    "SKILL.md": "7fe75faefd5e77dce5c441d81f3bd9406e1a8d5d77c9bec0eca73be6342c35c5",
    "tests/test_utr_lint.py": "1024819ca9f722a936fe4f3bcb044d2f4eddd5a9d0c0655ff998f184fddf2a14",
}
UTR_HEADING = "## Упрощённый технический русский (УТР)"
UTR_ANCHORS = (
    "упрощённому техническому русскому",
    "ГОСТ Р 58049—2017",
    "Исключения",
    "не длиннее 20 слов",
    "Императив множественного числа",
    "повелительное наклонение множественного числа",
    "действительный залог",
    "прямой порядок слов",
    "один термин на одно понятие",
    "метафоры, сравнения, сленг и жаргон запрещены",
    "Точность и безопасность",
    "Предупреждение сохраняет полноту",
    "Приоритет УТР",
    "правила проекта, скиллов и канона уступают УТР",
    "Проектный `AGENTS.md` не отменяет УТР",
    "simplified-technical-russian",
    "glossary.json",
)
EVIDENCE = REPO / "tickets" / "utr-adoption" / "01-evidence"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _upstream_mismatches() -> list[str]:
    errors: list[str] = []
    for relative, expected in UPSTREAM_FILES.items():
        path = BUNDLE / relative
        if not path.is_file():
            errors.append(f"missing upstream file: {relative}")
        elif _sha256(path) != expected:
            errors.append(f"upstream file changed: {relative}")
    return errors


def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def _section(text: str, heading: str) -> str:
    match = re.search(
        rf"^{re.escape(heading)}\n(.*?)(?=^## |\Z)",
        text, re.MULTILINE | re.DOTALL)
    return match.group(1) if match else ""


def _init_template() -> str:
    text = (REPO / "skills" / "init" / "SKILL.md").read_text("utf-8")
    blocks = re.findall(r"^````markdown\n(.*?)^````$", text,
                        re.MULTILINE | re.DOTALL)
    managed = [block for block in blocks if "<!-- BEGIN ontoship -->" in block]
    assert len(managed) == 1, "init carries no single managed-block template"
    return managed[0]


def test_vendored_skill_and_install_composition(tmp_path: Path) -> None:
    """spec: docs/plans/utr-adoption.md#Г1 — вендоренная копия upstream на
    закреплённом коммите, LICENSE и примечание о ГОСТ, новый бандл в
    четырёх носителях состава и установка в temp-проект."""
    assert _upstream_mismatches() == []
    assert UPSTREAM_COMMIT in (BUNDLE / "VENDOR.md").read_text("utf-8")
    assert "MIT" in (BUNDLE / "LICENSE").read_text("utf-8")
    assert "ГОСТ Р 58049—2017" in (BUNDLE / "SKILL.md").read_text("utf-8")
    assert (BUNDLE / "references" / "gost-58049-utr.md").is_file()
    assert (BUNDLE / "glossary.json").is_file()
    assert (BUNDLE / "scripts" / "utr_lint.py").is_file()

    install = (REPO / "scripts" / "install.sh").read_text("utf-8")
    match = re.search(r"^readonly SKILLS=\(([^)]*)\)", install, re.MULTILINE)
    assert match, "install.sh carries no SKILLS array"
    assert "simplified-technical-russian" not in match.group(1).split()
    global_match = re.search(
        r"^readonly GLOBAL_SKILLS=\(([^)]*)\)", install, re.MULTILINE)
    assert global_match, "install.sh carries no GLOBAL_SKILLS array"
    assert "simplified-technical-russian" in global_match.group(1).split()
    assert not re.search(r"^- \[simplified-technical-russian/\]\(",
                         (REPO / "skills" / "README.md").read_text("utf-8"),
                         re.MULTILINE)
    assert "~/.agents/skills/simplified-technical-russian" in (
        REPO / "skills" / "README.md").read_text("utf-8")
    test_install = (REPO / "tests" / "test_install.py").read_text("utf-8")
    assert re.search(r"^SKILLS = \(.*\)",
                     test_install, re.MULTILINE)
    assert "simplified-technical-russian" not in test_install
    assert "simplified-technical-russian" not in (
        REPO / "tests" / "test_pack_channel.py").read_text("utf-8")

    project = tmp_path / "project"
    project.mkdir()
    result = subprocess.run(
        ["bash", str(REPO / "scripts" / "install.sh"), str(project)],
        capture_output=True, text=True, encoding="utf-8",
        cwd=REPO, check=False)
    assert result.returncode == 0, result.stderr
    target = project / ".agents" / "skills" / "simplified-technical-russian"
    assert not target.exists() and not target.is_symlink()
    check = subprocess.run(
        ["bash", str(REPO / "scripts" / "install.sh"), "--check",
         str(project)],
        capture_output=True, text=True, encoding="utf-8",
        cwd=REPO, check=False)
    assert check.returncode == 0, check.stderr
    assert "ok simplified-technical-russian (link)" not in check.stdout

    # A pre-existing project copy (the old delivery) is cleaned on install:
    # a symlink into the repository is unlinked, a real copy is archived.
    link_project = tmp_path / "link-project"
    link_project.mkdir()
    (link_project / ".agents" / "skills").mkdir(parents=True)
    old_link = link_project / ".agents" / "skills" / "simplified-technical-russian"
    old_link.symlink_to(REPO / "skills" / "simplified-technical-russian")
    home = tmp_path / "home-link"
    home.mkdir()
    result = subprocess.run(
        ["bash", str(REPO / "scripts" / "install.sh"), str(link_project)],
        capture_output=True, text=True, encoding="utf-8", cwd=REPO,
        env={**os.environ, "HOME": str(home)}, check=False)
    assert result.returncode == 0, result.stderr
    assert not old_link.exists() and not old_link.is_symlink()
    assert "removed project copy of global skill simplified-technical-russian" in result.stdout

    copy_project = tmp_path / "copy-project"
    copy_project.mkdir()
    old_copy = copy_project / ".agents" / "skills" / "simplified-technical-russian"
    old_copy.mkdir(parents=True)
    (old_copy / "SKILL.md").write_text("old project copy\n", "utf-8")
    home = tmp_path / "home-copy"
    home.mkdir()
    result = subprocess.run(
        ["bash", str(REPO / "scripts" / "install.sh"), str(copy_project)],
        capture_output=True, text=True, encoding="utf-8", cwd=REPO,
        env={**os.environ, "HOME": str(home)}, check=False)
    assert result.returncode == 0, result.stderr
    assert not old_copy.exists()
    archived = list(home.glob(".dsh/state/ontoship/legacy-archive/*/global-skills/simplified-technical-russian/SKILL.md"))
    assert archived, "old project copy was not archived"


def test_glossary_and_lint_in_bundle(tmp_path: Path) -> None:
    """spec: docs/plans/utr-adoption.md#Г1 — glossary.json и линтер в
    бандле, --lexicon читает глоссарий, текст upstream не изменён,
    глобальные ссылки записаны в evidence."""
    assert _upstream_mismatches() == []
    glossary = json.loads((BUNDLE / "glossary.json").read_text("utf-8"))
    for key in ("terms", "abbreviations", "banned", "allow", "identifiers"):
        assert key in glossary, key
    assert glossary["allow"]["words"] == [], \
        "allow глушит проверки правил в предложениях с этими словами"
    assert glossary["terms"]["выпуск"]
    assert "скилл" in glossary["terms"]
    lint = BUNDLE / "scripts" / "utr_lint.py"
    assert lint.is_file()

    sample = tmp_path / "sample.md"
    sample.write_text("Релиз прошёл. Проверьте сборку.\n", "utf-8")
    result = subprocess.run(
        [sys.executable, str(lint), "--lexicon",
         str(BUNDLE / "glossary.json"), "--format", "json",
         "--fail-on", "never", str(sample)],
        capture_output=True, text=True, encoding="utf-8", check=False)
    assert result.returncode == 0, result.stderr
    findings = json.loads(result.stdout)
    assert any(
        item.get("rule") == "STR060"
        and "канонический термин «выпуск»" in item.get("message", "")
        for item in findings), findings

    non_git = (EVIDENCE / "non-git.md").read_text("utf-8")
    assert "/.agents/skills/simplified-technical-russian" in non_git
    assert "/.agents/glossary.json" in non_git
    assert "skills/simplified-technical-russian/glossary.json" in non_git


def test_global_rule_and_init_core() -> None:
    """spec: docs/plans/utr-adoption.md#Г2 — управляемый блок init и блок
    корневого AGENTS.md несут одно ядро УТР; глобальный файл, его копия до
    правки и повторный прогон init записаны в evidence."""
    block = _init_template()
    agents = (REPO / "AGENTS.md").read_text("utf-8")
    match = re.search(
        r"<!-- BEGIN ontoship -->\n(.*?)\n<!-- END ontoship -->",
        agents, re.DOTALL)
    assert match, "в корневом AGENTS.md нет управляемого блока"
    root_block = match.group(1) + "\n"
    block_section = _section(block, UTR_HEADING)
    root_section = _section(root_block, UTR_HEADING)
    assert block_section.strip(), "в блоке init нет раздела УТР"
    assert root_section.strip(), "в блоке корневого AGENTS.md нет раздела УТР"
    assert _flat(root_section) == _flat(block_section), \
        "ядро УТР в корневом AGENTS.md и в шаблоне init разошлось"

    for carrier, text in (("корневой AGENTS.md", root_block),
                          ("блок init", block)):
        flat = _flat(text)
        for anchor in UTR_ANCHORS:
            assert anchor in flat, f"{carrier}: нет якоря {anchor!r}"
        assert "основной текстовый скилл" in flat, \
            f"{carrier}: нет правила приоритета текстовых скиллов"

    backup = EVIDENCE / "global-AGENTS.before.md"
    assert backup.is_file(), "копия глобального AGENTS.md до правки не снята"
    assert "материться" in backup.read_text("utf-8")
    global_log = (EVIDENCE / "global-rule.log").read_text("utf-8")
    assert "совпадений нет" in global_log
    assert "не отменяет УТР" in global_log
    for anchor in UTR_ANCHORS:
        assert anchor in global_log, f"в evidence нет якоря {anchor!r}"

    init_log = (EVIDENCE / "init.log").read_text("utf-8")
    assert "управляемый блок уже равен шаблону: файл не изменён" in init_log
    assert "различий нет" in init_log
    assert "simplified-technical-russian" in init_log
    assert "glossary.json" in init_log

    init_skill = (REPO / "skills" / "init" / "SKILL.md").read_text("utf-8")
    assert "ничего не меняйте; файл уже актуален" in init_skill
