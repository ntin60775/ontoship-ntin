"""The roles-layout package on the probe snapshot (upgrade-engine ticket 07).

The suite builds the engine binary and runs the real transition package
against the repository fixture ``upgrade/probe``: the live layout of the host
is the old-shape snapshot, the project still carries the role registry. The
run brings the layout to the matrix of the target version, keeps the operator
data the matrix does not carry and removes the registry; a consumer without
the registry and with an equal layout gets a skip. Named copies of the files
outside git are recorded in the run journal.

spec: docs/plans/upgrade-engine.md#Г7 — пакет roles-layout: реестр ролей →
      раскладка, сверка с матрицей, crisis-dry, peak_windows, именованные
      копии, skip. Решения 11 и 18 разносят то же поведение: копии файлов вне
      git — предел отката, а всё, что матрица несёт к выпуску, входит в пакет.
      Роли паков и active/purpose живого файла — одобренное отличие оператора
      («Разбор расхождений» тикета 07).
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
ENGINE = REPO / "upgrade" / "engine"
PROBE = REPO / "upgrade" / "probe" / "build.sh"
OLD_LAYOUT = REPO / "upgrade" / "probe" / "layouts.old.yaml"
MATRIX = REPO / "plugins" / "dsh-ontoship" / "layouts.example.yaml"

LEDGER = """\
schema: ontoship-ledger/1
base: v1.0.0
versions:
  - version: v1.0.0
    tag: v1.0.0
    packages: [roles-layout]
"""

INSTALL = """\
#!/usr/bin/env bash
set -euo pipefail
mkdir -p "$UPGRADE_CONSUMER/.agents/skills"
cp -R "$UPGRADE_PRODUCER/skills/." "$UPGRADE_CONSUMER/.agents/skills/"
"""

REGISTRY = REPO / "skills" / "init" / "roles.py"


def _core_roles() -> tuple[str, ...]:
    """The core roles from the machine source, not a copied list."""
    text = REGISTRY.read_text("utf-8")
    block = text[text.index("CORE_ROLES = ("):]
    block = block[:block.index(")")]
    return tuple(re.findall(r'"([a-z0-9-]+)"', block))


def _report_roles(stdout: str) -> dict[str, str]:
    """The role rows of the package's roles_check block."""
    rows: dict[str, str] = {}
    inside = False
    for line in stdout.splitlines():
        if line == "roles:":
            inside = True
            continue
        if inside:
            if not line.startswith("  ") or line.startswith("gaps:"):
                break
            role, _, route = line.strip().partition(" -> ")
            rows[role] = route
    return rows


def _git(directory: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(directory), *args], check=True,
                   capture_output=True)


@pytest.fixture(scope="session")
def binary(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Build the engine once; no Go toolchain is a named skip."""
    if shutil.which("go") is None:
        pytest.skip("go-toolchain: go отсутствует в PATH, бинарь не собран")
    target = tmp_path_factory.mktemp("upgrade-bin") / "upgrade"
    subprocess.run(["go", "build", "-o", str(target), "."], cwd=ENGINE,
                   check=True, capture_output=True)
    return target


@pytest.fixture()
def producer(tmp_path: Path) -> Path:
    """A producer checkout whose ledger names the real roles-layout package."""
    root = tmp_path / "producer"
    (root / "upgrade" / "packages").mkdir(parents=True)
    (root / "upgrade" / "ledger.yaml").write_text(LEDGER, "utf-8")
    (root / "skills" / "init").mkdir(parents=True)
    shutil.copy(REPO / "skills" / "init" / "roles.py",
                root / "skills" / "init" / "roles.py")
    (root / "skills" / "demo").mkdir()
    (root / "skills" / "demo" / "SKILL.md").write_text("# demo\n", "utf-8")
    (root / "scripts").mkdir()
    (root / "scripts" / "install.sh").write_text(INSTALL, "utf-8")
    (root / "scripts" / "install.sh").chmod(0o755)
    (root / "plugins" / "dsh-ontoship").mkdir(parents=True)
    shutil.copy(MATRIX, root / "plugins" / "dsh-ontoship" / "layouts.example.yaml")
    (root / "upgrade" / "packages" / "roles-layout").symlink_to(
        REPO / "upgrade" / "packages" / "roles-layout")
    _git(root, "init", "-q")
    return root


def _probe(tmp_path: Path, name: str = "probe-consumer") -> Path:
    """Materialize the repository snapshot into a fresh consumer repository."""
    consumer = tmp_path / name
    subprocess.run(["bash", str(PROBE), str(consumer)], check=True,
                   capture_output=True)
    return consumer


def _home(tmp_path: Path) -> Path:
    """An isolated host home whose live layout is the old-shape snapshot."""
    home = tmp_path / "dsh-home"
    (home / "ontoship").mkdir(parents=True)
    shutil.copy(OLD_LAYOUT, home / "ontoship" / "layouts.yaml")
    return home


def _run(binary: Path, producer: Path, env: dict[str, str],
         *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([str(binary), *args], cwd=producer, env=env,
                          capture_output=True, text=True, encoding="utf-8")


def _finish(binary: Path, producer: Path, env: dict[str, str],
            consumer: Path) -> subprocess.CompletedProcess:
    """Run apply the way the calling session does: every brief is resumed."""
    result = _run(binary, producer, env, "apply", "--consumer", str(consumer))
    for _ in range(9):
        if result.returncode != 4:
            return result
        result = _run(binary, producer, env, "apply", "--consumer",
                      str(consumer), "--resume")
    raise AssertionError(f"briefs do not end: {result.stdout}")


def _role_map(layout: dict) -> dict[str, str]:
    """The role table of one layout from the produced YAML text."""
    roles: dict[str, str] = {}
    inside = False
    for line in layout.splitlines():
        if line.strip() == "roles:":
            inside = True
            continue
        if inside:
            if line.startswith("    ") and not line.startswith("      "):
                break
            if ":" in line:
                role, route = line.split(":", 1)
                roles[role.strip()] = route.strip()
    return roles


def _layouts(document: str) -> dict[str, dict]:
    """Split the ``layouts:`` section into its ``- name:`` blocks."""
    blocks: dict[str, dict] = {}
    current: list[str] = []
    name = None
    inside = False
    for line in document.splitlines():
        if line == "layouts:":
            inside = True
            continue
        if not inside:
            continue
        if line.startswith("  - name: "):
            if name is not None:
                blocks[name] = {"text": "\n".join(current), "roles": _role_map("\n".join(current))}
            name = line.split(":", 1)[1].strip()
            current = [line]
            continue
        if name is not None:
            current.append(line)
    if name is not None:
        blocks[name] = {"text": "\n".join(current), "roles": _role_map("\n".join(current))}
    return blocks


def test_roles_layout_brings_the_host_layout_to_the_matrix(
        binary: Path, producer: Path, tmp_path: Path) -> None:
    """spec: docs/plans/upgrade-engine.md#Г7 — раскладка равна матрице, роли
    ядра покрыты, crisis-dry снята, реестр ролей снят, повтор — skip."""
    consumer = _probe(tmp_path)
    home = _home(tmp_path)
    env = dict(os.environ, DSH_HOME=str(home))

    done = _finish(binary, producer, env, consumer)
    assert done.returncode == 0, (done.stdout, done.stderr)
    assert "roles_check" in done.stdout and "gaps: none" in done.stdout
    reported = _report_roles(done.stdout)
    assert set(reported) == set(_core_roles()) | {"reviewer-kontur-audit"}, reported

    layout_path = home / "ontoship" / "layouts.yaml"
    document = layout_path.read_text("utf-8")
    assert "crisis-dry" not in document
    assert "peak_windows:" in document
    blocks = _layouts(document)
    assert list(blocks) == ["fresh", "crisis"], list(blocks)
    fresh = blocks["fresh"]["roles"]
    crisis = blocks["crisis"]["roles"]
    core = _core_roles()
    assert len(core) == 10, core
    for role in core:
        assert fresh.get(role), f"роль ядра {role} не покрыта в fresh"
        assert crisis.get(role), f"роль ядра {role} не покрыта в crisis"
    # Маршруты ролей — из матрицы целевой версии, а не из литерала теста:
    # живой файл спорить с ней не вправе.
    matrix = _layouts(MATRIX.read_text("utf-8"))
    for name, roles in (("fresh", fresh), ("crisis", crisis)):
        for role, route in matrix[name]["roles"].items():
            assert roles.get(role) == route, (name, role, roles.get(role), route)
    # Роль пака и данные оператора: маршрут по раскладкам, active не переключён,
    # purpose сохранён.
    assert fresh["reviewer-kontur-audit"] == "q38"
    assert crisis["reviewer-kontur-audit"] == "cash-pro"
    # Данные оператора: активной остаётся crisis (как в снимке, а не fresh из
    # матрицы), purpose со двоеточием не ломает YAML.
    assert "active: false" in blocks["fresh"]["text"]
    assert "active: true" in blocks["crisis"]["text"]
    assert ('purpose: "подписка заканчивается: прямой DeepSeek уже off-peak"'
            in blocks["crisis"]["text"])

    assert not (consumer / ".agents" / "config.toml").exists()

    # Именованные копии до правки лежат в журнале прогона и равны снимку.
    journal = json.loads((consumer / ".agents" / "upgrade" / "journal.json").read_text("utf-8"))
    verdicts = {entry["id"]: entry["verdict"] for entry in journal["packages"]}
    assert verdicts["roles-layout"] == "applicable"
    artifacts = [path for step in journal["steps"] for path in step.get("artifacts", [])]
    assert len(artifacts) == 2, artifacts
    copies = {Path(path) for path in artifacts}
    assert all(copy.is_file() for copy in copies), copies
    assert all(str(copy).startswith(str(home / "state" / "ontoship")) for copy in copies)
    layout_copy = next(copy for copy in copies if copy.name.startswith("layouts."))
    assert layout_copy.read_bytes() == OLD_LAYOUT.read_bytes()
    registry_copy = next(copy for copy in copies if ".config.toml." in copy.name)
    assert registry_copy.read_bytes() == (
        REPO / "upgrade" / "probe" / "tree" / ".agents" / "config.toml").read_bytes()

    # Повтор: цель достигнута — no-op, пакет в плане виден как skip.
    repeat = _run(binary, producer, env, "apply", "--consumer", str(consumer))
    assert repeat.returncode == 0, repeat.stderr
    assert "no-op" in repeat.stdout
    plan = _run(binary, producer, env, "plan", "--consumer", str(consumer))
    assert plan.returncode == 0, plan.stderr
    assert "skip: roles-layout" in plan.stdout


def test_roles_layout_skips_without_registry_and_equal_matrix(
        binary: Path, producer: Path, tmp_path: Path) -> None:
    """spec: docs/plans/upgrade-engine.md#Г7 — нет реестра и раскладка равна
    матрице: skip виден в плане и журнале."""
    home = _home(tmp_path)
    env = dict(os.environ, DSH_HOME=str(home))
    first = _probe(tmp_path, "first")
    assert _finish(binary, producer, env, first).returncode == 0
    seeded = (home / "ontoship" / "layouts.yaml").read_bytes()

    second = _probe(tmp_path, "second")
    (second / ".agents" / "config.toml").unlink()
    _git(second, "add", "-A")
    _git(second, "commit", "-m", "без реестра ролей")

    plan = _run(binary, producer, env, "plan", "--consumer", str(second))
    assert plan.returncode == 0, plan.stderr
    assert "skip: roles-layout" in plan.stdout

    done = _finish(binary, producer, env, second)
    assert done.returncode == 0, (done.stdout, done.stderr)
    journal = json.loads((second / ".agents" / "upgrade" / "journal.json").read_text("utf-8"))
    verdicts = {entry["id"]: entry["verdict"] for entry in journal["packages"]}
    assert verdicts["roles-layout"] == "skip"
    assert (home / "ontoship" / "layouts.yaml").read_bytes() == seeded


def test_roles_layout_refuses_a_role_outside_the_matrix(
        binary: Path, producer: Path, tmp_path: Path) -> None:
    """spec: docs/plans/upgrade-engine.md#Г7 — маршрут роли вне матрицы не
    угадывается: стоп с названной причиной, реестр не снят."""
    consumer = _probe(tmp_path)
    home = _home(tmp_path)
    env = dict(os.environ, DSH_HOME=str(home))
    live = home / "ontoship" / "layouts.yaml"
    live.write_text(live.read_text("utf-8").replace(
        "reviewer-kontur-audit: q38", "reviewer-kontur-audit: cash-enterprise"), "utf-8")

    result = _finish(binary, producer, env, consumer)
    assert result.returncode == 2, (result.stdout, result.stderr)
    assert "вне матрицы" in result.stderr
    assert (consumer / ".agents" / "config.toml").exists()


def test_roles_layout_package_verifies(binary: Path) -> None:
    """spec: docs/plans/upgrade-engine.md#Г7 — verify --package зелёный:
    применимость, skip и шаги с ожиданиями и evidence."""
    result = _run(binary, REPO, dict(os.environ), "verify", "--package",
                  "roles-layout")
    assert result.returncode == 0, result.stderr
    assert "verify: ok" in result.stdout
