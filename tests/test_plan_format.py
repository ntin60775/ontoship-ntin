"""Process contract of the planformat binary (plan-format ticket 02).

The suite builds ``tools/planformat`` and talks to the resulting binary; it
never evaluates the Go source. A missing Go toolchain is a loud failure, not a
skip: the validator is a required part of the contour.

spec: docs/plans/plan-format.md#Г2 — Go-валидатор формата: check, коды 0/1/2,
      счётчики проверенных и исключённых
spec: docs/plans/plan-format.md#Г3 — Go-мигратор: переименование раздела,
      перенос «Решений» в конец, пустой отсутствующий раздел, идемпотентность
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
MODULE = REPO / "tools" / "planformat"
EXPLICIT_EXCLUDED = {
    "entry-and-continuity",
    "core-team-boundaries",
    "review-slices",
}
REQUIRED_SECTIONS = [
    "Цель",
    "Критерии готовности",
    "Рамки",
    "Ограничения",
    "Контекст",
    "Решения",
]
BODY_DATE_RE = re.compile(r"\b[0-9]{4}-[0-9]{2}-[0-9]{2}\b")


def _go() -> str:
    go = shutil.which("go")
    if go is None:
        raise AssertionError(
            "Go не найден в PATH: обязателен Go 1.27.1 для сборки "
            "tools/planformat; без него контур не запускается")
    return go


@pytest.fixture(scope="session")
def planformat_binary(tmp_path_factory: pytest.TempPathFactory) -> Path:
    target = tmp_path_factory.mktemp("planformat-bin") / "planformat"
    proc = subprocess.run(
        [_go(), "build", "-o", str(target), "."],
        cwd=MODULE, capture_output=True, text=True)
    if proc.returncode != 0:
        raise AssertionError(
            f"сборка planformat: код {proc.returncode}\n"
            f"{proc.stdout}\n{proc.stderr}")
    assert target.is_file()
    return target


def _run(binary: Path, root: Path, *subcommands: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [str(binary), *subcommands, "."],
        cwd=root, capture_output=True, text=True)


def _body(text: str) -> str:
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            return text[end + 5:]
    return text


def _headings(text: str) -> list[str]:
    return [line[3:].strip() for line in text.splitlines()
            if line.startswith("## ")]


def _spec(*, status: str = "active", goal: bool = True,
          criteria: str = "Критерии готовности", decisions: bool = True,
          decisions_at: str = "end") -> str:
    parts = [
        "---",
        "node_type: plan",
        "title: probe",
        f"status: {status}",
        "unit: done",
        "updated: 2026-12-15",
        "---",
        "",
        "# probe",
        "",
    ]
    if goal:
        parts += ["## Цель", "", "Цель пробы.", ""]
    if decisions and decisions_at == "start":
        parts += ["## Решения", "", "| # | решение |", "|---|---|",
                  "| 1 | проба |", ""]
    parts += [f"## {criteria}", "", "- **Г1 — готово.** Доказательство.", "",
              "## Рамки", "", "- Рамка.", "",
              "## Ограничения", "", "- Ограничение.", "",
              "## Контекст", "", "- Контекст.", ""]
    if decisions and decisions_at == "end":
        parts += ["## Решения", "", "| # | решение |", "|---|---|",
                  "| 1 | проба |", ""]
    return "\n".join(parts)


def _write_project(root: Path, files: dict[str, str]) -> None:
    plans = root / "docs" / "plans"
    plans.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (plans / name).write_text(text, encoding="utf-8")


def _status(text: str) -> str:
    if not text.startswith("---\n"):
        return ""
    end = text.find("\n---\n", 4)
    meta = text[4:end] if end != -1 else ""
    for line in meta.splitlines():
        if line.startswith("status:"):
            return line.split(":", 1)[1].strip().strip("\"'")
    return ""


def _checked_specs(root: Path) -> tuple[list[Path], list[Path]]:
    plans = root / "docs" / "plans"
    checked, excluded = [], []
    for path in sorted(plans.glob("*.md")):
        if path.name == "README.md":
            continue
        text = path.read_text("utf-8")
        if path.stem in EXPLICIT_EXCLUDED or _status(text) in (
                "archived", "deprecated"):
            excluded.append(path)
        else:
            checked.append(path)
    return checked, excluded


def test_current_corpus_is_clean(planformat_binary: Path):
    """spec: docs/plans/plan-format.md#Г2 — корпус после миграции: все
    проверяемые спеки несут шесть разделов в канонном порядке, ISO-дат в
    теле нет, валидатор печатает «проверено N, исключено M» и код 0;
    число взято из вывода валидатора, а не из хардкода."""
    proc = _run(planformat_binary, REPO, "check")
    assert proc.returncode == 0, proc.stdout + proc.stderr
    match = re.search(r"проверено (\d+), исключено (\d+)", proc.stdout)
    assert match, proc.stdout
    assert "нарушение" not in proc.stdout

    checked, excluded = _checked_specs(REPO)
    assert int(match.group(1)) == len(checked)
    assert int(match.group(2)) == len(excluded)
    assert checked, "проверяемый корпус пуст"
    for path in checked:
        text = path.read_text("utf-8")
        headings = [name for name in _headings(text)
                    if name in REQUIRED_SECTIONS]
        assert headings == REQUIRED_SECTIONS, path
        assert "Готово" not in _headings(text), path
        assert not BODY_DATE_RE.search(_body(text)), path


def test_mutations_redden(planformat_binary: Path, tmp_path: Path):
    """spec: docs/plans/plan-format.md#Г2 — мутации раздела, порядка, имени,
    ISO-даты краснят по одной; исключённая спека не краснеет, дата во
    frontmatter телом не считается."""
    base = tmp_path / "base"
    _write_project(base, {"probe.md": _spec(), "README.md": "# Plans\n"})
    clean = _run(planformat_binary, base, "check")
    assert clean.returncode == 0, clean.stdout + clean.stderr
    assert "проверено 1, исключено 0" in clean.stdout

    cases = [
        ("missing-section",
         lambda text: re.sub(r"\n## Рамки\n.*?(?=\n## )", "", text,
                             count=1, flags=re.S),
         "нет обязательного раздела «Рамки»"),
        ("order",
         lambda text: text.replace(
             "## Рамки\n\n- Рамка.\n\n## Ограничения\n\n- Ограничение.",
             "## Ограничения\n\n- Ограничение.\n\n## Рамки\n\n- Рамка."),
         "нарушен порядок разделов"),
        ("old-name",
         lambda text: text.replace("## Критерии готовности", "## Готово", 1),
         "неканоническое имя раздела «Готово»"),
        ("foreign-name",
         lambda text: text.replace("## Рамки", "## Область", 1),
         "нет обязательного раздела «Рамки»"),
        ("iso-date",
         lambda text: text.replace("Цель пробы.", "Цель пробы 2026-12-15.", 1),
         "ISO-дата в теле"),
        ("iso-datetime",
         lambda text: text.replace("Цель пробы.",
                                   "Цель пробы 2026-12-15T10:00.", 1),
         "ISO-дата в теле"),
    ]
    for name, mutate, expected in cases:
        root = tmp_path / name
        changed = mutate(_spec())
        assert changed != _spec(), name
        _write_project(root, {"probe.md": changed})
        proc = _run(planformat_binary, root, "check")
        assert proc.returncode == 1, (name, proc.stdout, proc.stderr)
        assert expected in proc.stdout, (name, proc.stdout)
        assert "docs/plans/probe.md:" in proc.stdout, (name, proc.stdout)

    excluded_root = tmp_path / "excluded"
    _write_project(excluded_root, {
        "probe.md": _spec(),
        "entry-and-continuity.md": _spec(goal=False, criteria="Готово",
                                         decisions=False) + "\nДата 2026-11-02.\n",
        "core-team-boundaries.md": _spec(goal=False, criteria="Готово",
                                         decisions=False),
        "review-slices.md": _spec(status="archived", goal=False,
                                  criteria="Готово", decisions=False),
        "old-deprecated.md": _spec(status="deprecated", goal=False,
                                   criteria="Готово", decisions=False),
    })
    proc = _run(planformat_binary, excluded_root, "check")
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "проверено 1, исключено 4" in proc.stdout, proc.stdout
    assert "docs/plans/" not in proc.stdout, proc.stdout


def test_missing_go_fails_loudly(tmp_path: Path):
    """spec: docs/plans/plan-format.md#Г2 — отсутствие Go в PATH — громкий
    отказ пробы с названной причиной, а не пропуск."""
    empty = tmp_path / "empty-path"
    empty.mkdir()
    env = os.environ.copy()
    env["PATH"] = str(empty)
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
         "tests/test_plan_format.py::test_current_corpus_is_clean"],
        cwd=REPO, env=env, capture_output=True, text=True)
    combined = proc.stdout + proc.stderr
    assert proc.returncode != 0, combined
    assert "Go не найден в PATH" in combined, combined
    assert "skipped" not in combined, combined


def test_zero_corpus_refuses(planformat_binary: Path, tmp_path: Path):
    """spec: docs/plans/plan-format.md#Г2 — нулевая выборка проверяемых
    спек — код 2 и названный отказ, а не «чисто»."""
    root = tmp_path / "zero"
    _write_project(root, {
        "README.md": "# Plans\n",
        "entry-and-continuity.md": _spec(goal=False, criteria="Готово",
                                         decisions=False),
    })
    proc = _run(planformat_binary, root, "check")
    assert proc.returncode == 2, proc.stdout + proc.stderr
    assert "нет проверяемых спек" in proc.stderr, proc.stderr
    assert not re.search(r"проверено \d+", proc.stdout), proc.stdout
    assert "чисто" not in proc.stdout


def test_empty_corpus_is_clean_noop(planformat_binary: Path, tmp_path: Path):
    """spec: docs/plans/plan-format.md#Г2 — существующий docs/plans без
    спек (только README) — успешный пустой check и migrate."""
    root = tmp_path / "empty"
    _write_project(root, {"README.md": "# Plans\n"})
    proc = _run(planformat_binary, root, "check")
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "проверено 0, исключено 0" in proc.stdout
    proc = _run(planformat_binary, root, "migrate")
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "изменено 0, оставлено ручных 0" in proc.stdout


def test_read_refusal_returns_code_2(planformat_binary: Path, tmp_path: Path):
    """spec: docs/plans/plan-format.md#Г2 — отказ входа/чтения: нет
    `docs/plans` или это не каталог — код 2 и названный отказ."""
    missing = tmp_path / "missing"
    missing.mkdir()
    proc = _run(planformat_binary, missing, "check")
    assert proc.returncode == 2, proc.stdout + proc.stderr
    assert "отказ" in proc.stderr
    assert "нет каталога docs/plans" in proc.stderr

    not_dir = tmp_path / "not-dir"
    (not_dir / "docs").mkdir(parents=True)
    (not_dir / "docs" / "plans").write_text("not a directory\n", "utf-8")
    proc = _run(planformat_binary, not_dir, "check")
    assert proc.returncode == 2, proc.stdout + proc.stderr
    assert "отказ" in proc.stderr
    assert "не каталог" in proc.stderr


def test_migrate_renames_and_is_idempotent(planformat_binary: Path,
                                           tmp_path: Path):
    """spec: docs/plans/plan-format.md#Г3 — migrate переименовывает «Готово»,
    переносит «Решения» в конец, добавляет пустой отсутствующий раздел,
    печатает изменённые и оставленные ручные, повторный запуск — no-op,
    исключённые спеки и фикстуры не меняются."""
    root = tmp_path / "project"
    _write_project(root, {
        "alpha.md": _spec(criteria="Готово", decisions_at="start"),
        "beta.md": _spec(criteria="Готово", decisions=False),
        "gamma.md": _spec(),
        "delta.md": _spec(goal=False, criteria="Готово",
                          decisions_at="start"),
        "entry-and-continuity.md": _spec(goal=False, criteria="Готово",
                                         decisions=False) + "\nДата 2026-11-02.\n",
        "review-slices.md": _spec(status="archived", goal=False,
                                  criteria="Готово", decisions=False),
    })
    fixture = root / "fixtures" / "spec.md"
    fixture.parent.mkdir(parents=True)
    old_fixture = _spec(goal=False, criteria="Готово", decisions=False)
    fixture.write_text(old_fixture, encoding="utf-8")

    before = {path: path.read_bytes()
              for path in root.rglob("*") if path.is_file()}
    proc = _run(planformat_binary, root, "migrate")
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "изменено 3, оставлено ручных 1" in proc.stdout, proc.stdout
    assert "docs/plans/delta.md:1: нет обязательного раздела «Цель»" in proc.stdout

    plans = root / "docs" / "plans"
    alpha = (plans / "alpha.md").read_text("utf-8")
    assert "## Готово" not in alpha
    assert _headings(alpha) == REQUIRED_SECTIONS
    beta = (plans / "beta.md").read_text("utf-8")
    assert _headings(beta) == REQUIRED_SECTIONS
    assert beta.endswith("\n## Решения\n")
    gamma = (plans / "gamma.md").read_text("utf-8")
    assert gamma == before[plans / "gamma.md"].decode("utf-8")
    delta = (plans / "delta.md").read_text("utf-8")
    assert "## Готово" not in delta
    assert _headings(delta) == [name for name in REQUIRED_SECTIONS
                                if name != "Цель"]

    for name in ("entry-and-continuity.md", "review-slices.md"):
        path = plans / name
        assert path.read_bytes() == before[path], name
    assert fixture.read_text("utf-8") == old_fixture

    snapshot = {path: path.read_bytes()
                for path in root.rglob("*") if path.is_file()}
    again = _run(planformat_binary, root, "migrate")
    assert again.returncode == 0, again.stdout + again.stderr
    assert "изменено 0, оставлено ручных 1" in again.stdout, again.stdout
    assert {path: path.read_bytes()
            for path in root.rglob("*") if path.is_file()} == snapshot


def test_binary_exposes_check_and_migrate(planformat_binary: Path):
    """spec: docs/plans/plan-format.md#Г2 — собранный бинарь знает подкоманды
    check и migrate; вызов без аргументов отказывает кодом 2."""
    proc = subprocess.run([str(planformat_binary)], capture_output=True,
                          text=True)
    assert proc.returncode == 2
    assert "check" in proc.stderr and "migrate" in proc.stderr
