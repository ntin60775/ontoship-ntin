"""Target-тест набора pytest: корневой прогон не собирает чужой worktree.

Дефект ишью 15: явный `norecursedirs` в `pytest.ini` заменяет умолчания
pytest целиком, поэтому `.agents` попадает в обход и корневой прогон
собирает `tests/` живого worktree; дубли имён модулей дают `import file
mismatch` и краснят контур. Тест строит дерево с приманками — дубль в
`.agents/worktrees`, `node_modules`, `build`, `dist`, `venv`, `vendor` и
непустой каталог вне `tests/` — и требует двух вещей: прогон без
аргументов собирает ровно `tests/`, прогон с явным `.` добавляет к нему
только непустой каталог вне `tests/`.

target: pytest-corpus — pytest собирал tests/ из .agents/worktrees
spec: docs/plans/pytest-corpus.md#Г2 — Г2: target-тест набора
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CONFIG = REPO / "pytest.ini"

# Приманки: каждая — каталог, который умолчания pytest исключают, кроме
# `decoy/` — он не исключается и доказывает, что `testpaths` сужает набор.
FILES = {
    "tests/test_same.py": "def test_same():\n    assert True\n",
    ".agents/worktrees/w/tests/test_same.py": "def test_same():\n    assert True\n",
    "node_modules/test_nm.py": "def test_nm():\n    assert True\n",
    "vendor/test_vendor.py": "def test_vendor():\n    assert True\n",
    "build/test_b.py": "def test_b():\n    assert True\n",
    "dist/test_d.py": "def test_d():\n    assert True\n",
    "venv/test_v.py": "def test_v():\n    assert True\n",
    "decoy/test_decoy.py": "def test_decoy():\n    assert True\n",
}

BARE = {"tests/test_same.py::test_same"}
EXPLICIT = BARE | {"decoy/test_decoy.py::test_decoy"}


def _tree(root: Path) -> Path:
    """Дерево с приманками и настоящим `pytest.ini` проекта."""
    for rel, body in FILES.items():
        dest = root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(body, encoding="utf-8")
    (root / "pytest.ini").write_text(
        CONFIG.read_text("utf-8"), encoding="utf-8")
    return root


def _collect(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q",
         "-p", "no:cacheprovider", *args],
        cwd=root, capture_output=True, text=True, encoding="utf-8")


def _collected(proc: subprocess.CompletedProcess) -> set[str]:
    return {line.strip() for line in proc.stdout.splitlines() if "::" in line}


def test_collection_scope_holds_for_both_forms(tmp_path: Path):
    root = _tree(tmp_path)

    bare = _collect(root)
    assert bare.returncode == 0, bare.stdout + bare.stderr
    assert _collected(bare) == BARE, _collected(bare)

    explicit = _collect(root, ".")
    assert explicit.returncode == 0, explicit.stdout + explicit.stderr
    assert _collected(explicit) == EXPLICIT, _collected(explicit)
