"""Spec tests for the UTR core bundle (utr-adoption ticket 01).

spec: docs/plans/utr-adoption.md#Г1 — вендоренная копия upstream, глоссарий
      метода и состав установки
spec: docs/plans/utr-adoption.md#Г2 — глобальное правило УТР и управляемый
      блок init
"""
from __future__ import annotations

import hashlib
import json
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
    "повелительное наклонение",
    "Действительный залог",
    "Прямой порядок слов",
    "один термин на одно понятие",
    "Синонимы, метафоры",
    "Точность и безопасность",
    "Приоритет УТР",
    "правила проекта, скиллов и канона уступают УТР",
    "Проектный `AGENTS.md` не отменяет УТР",
    "simplified-technical-russian",
    "glossary.json",
)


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


def _apply_managed_block(agents: Path, block: str) -> None:
    """Apply the init block rule: insert once, replace a drifted block."""
    current = agents.read_text("utf-8")
    match = re.search(
        r"<!-- BEGIN ontoship -->.*?<!-- END ontoship -->\n?",
        current, re.DOTALL)
    if match:
        if match.group(0) == block:
            return
        current = current[:match.start()] + block + current[match.end():]
    else:
        if current and not current.endswith("\n"):
            current += "\n"
        current += "\n" + block
    agents.write_text(current, "utf-8")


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
    assert "simplified-technical-russian" in match.group(1).split()
    assert "simplified-technical-russian" in install
    assert re.search(r"^- \[simplified-technical-russian/\]\(",
                     (REPO / "skills" / "README.md").read_text("utf-8"),
                     re.MULTILINE)
    test_install = (REPO / "tests" / "test_install.py").read_text("utf-8")
    assert re.search(r"^SKILLS = \(.*simplified-technical-russian.*\)",
                     test_install, re.MULTILINE)
    assert "simplified-technical-russian" in (
        REPO / "tests" / "test_pack_channel.py").read_text("utf-8")

    project = tmp_path / "project"
    project.mkdir()
    result = subprocess.run(
        ["bash", str(REPO / "scripts" / "install.sh"), str(project)],
        capture_output=True, text=True, encoding="utf-8",
        cwd=REPO, check=False)
    assert result.returncode == 0, result.stderr
    target = project / ".agents" / "skills" / "simplified-technical-russian"
    assert target.is_symlink()
    assert (target / "SKILL.md").is_file()
    assert (target / "glossary.json").is_file()
    check = subprocess.run(
        ["bash", str(REPO / "scripts" / "install.sh"), "--check",
         str(project)],
        capture_output=True, text=True, encoding="utf-8",
        cwd=REPO, check=False)
    assert check.returncode == 0, check.stderr
    assert "ok simplified-technical-russian (link)" in check.stdout


def test_glossary_and_lint_in_bundle(tmp_path: Path) -> None:
    """spec: docs/plans/utr-adoption.md#Г1 — glossary.json и линтер в
    бандле, --lexicon читает глоссарий, текст upstream не изменён,
    глобальный glossary.json ведёт на глоссарий бандла."""
    assert _upstream_mismatches() == []
    glossary = json.loads((BUNDLE / "glossary.json").read_text("utf-8"))
    for key in ("terms", "abbreviations", "banned", "allow", "identifiers"):
        assert key in glossary, key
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

    global_glossary = Path.home() / ".agents" / "glossary.json"
    assert global_glossary.is_symlink(), "глобальный glossary.json не ссылка"
    assert global_glossary.resolve() == (BUNDLE / "glossary.json").resolve()


def test_global_rule_and_init_core(tmp_path: Path) -> None:
    """spec: docs/plans/utr-adoption.md#Г2 — глобальный AGENTS.md и
    управляемый блок init несут одно ядро УТР, старые противоречия убраны,
    копия глобального файла снята, повторное применение блока идемпотентно."""
    global_agents = Path.home() / ".agents" / "AGENTS.md"
    global_text = global_agents.read_text("utf-8")
    block = _init_template()

    global_section = _section(global_text, UTR_HEADING)
    block_section = _section(block, UTR_HEADING)
    assert global_section.strip(), "в глобальном AGENTS.md нет раздела УТР"
    assert block_section.strip(), "в блоке init нет раздела УТР"
    assert _flat(global_section) == _flat(block_section), \
        "ядро УТР в глобальном файле и в шаблоне init разошлось"

    for carrier, text in (("глобальный AGENTS.md", global_text),
                          ("блок init", block)):
        flat = _flat(text)
        for anchor in UTR_ANCHORS:
            assert anchor in flat, f"{carrier}: нет якоря {anchor!r}"

    assert "материться" not in global_text
    assert "не отменяет УТР" in global_text

    backup = (REPO / "tickets" / "utr-adoption" / "01-evidence" /
              "global-AGENTS.before.md")
    assert backup.is_file(), "копия глобального AGENTS.md до правки не снята"
    backup_text = backup.read_text("utf-8")
    assert "материться" in backup_text
    assert backup_text != global_text

    project = tmp_path / "init-project"
    project.mkdir()
    agents = project / "AGENTS.md"
    agents.write_text("# Проект\n", "utf-8")
    _apply_managed_block(agents, block)
    first = agents.read_bytes()
    _apply_managed_block(agents, block)
    assert agents.read_bytes() == first, "повторное применение блока меняет файл"
    assert UTR_HEADING in agents.read_text("utf-8")
    assert "simplified-technical-russian" in agents.read_text("utf-8")
