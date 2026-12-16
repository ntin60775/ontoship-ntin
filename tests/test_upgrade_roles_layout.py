"""The roles-layout package on the probe snapshot.

spec: docs/plans/roles-layout-live-source.md#Г1 — живой файл хоста —
      единственный источник; существующий файл не переписывается.
spec: docs/plans/roles-layout-live-source.md#Г2 — реестр ролей проекта
      снимается; матрица засевает только отсутствующий файл.
spec: docs/plans/roles-layout-live-source.md#Г3 — раскладка и маршрут вне
      матрицы — не ошибка.
spec: docs/plans/roles-layout-live-source.md#Г4 — манифест с тремя шагами.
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
LIVE_LAYOUT = REPO / "upgrade" / "probe" / "layouts.live.yaml"
MATRIX = REPO / "plugins" / "dsh-ontoship" / "layouts.example.yaml"
APPLY = REPO / "upgrade" / "packages" / "roles-layout" / "apply.sh"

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


def _home(tmp_path: Path, fixture: Path = LIVE_LAYOUT) -> Path:
    """An isolated host home whose live layout is the given snapshot."""
    home = tmp_path / "dsh-home"
    (home / "ontoship").mkdir(parents=True, exist_ok=True)
    shutil.copy(fixture, home / "ontoship" / "layouts.yaml")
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


def _journal(consumer: Path) -> dict:
    return json.loads((consumer / ".agents" / "upgrade" / "journal.json").read_text("utf-8"))


def test_roles_layout_keeps_live_file_and_removes_registry(
        binary: Path, producer: Path, tmp_path: Path) -> None:
    """spec: docs/plans/roles-layout-live-source.md#Г1 — живой файл
    байтово тот же; spec: docs/plans/roles-layout-live-source.md#Г2 —
    реестр снят."""
    consumer = _probe(tmp_path)
    home = _home(tmp_path)
    env = dict(os.environ, DSH_HOME=str(home))
    layout_path = home / "ontoship" / "layouts.yaml"
    before = layout_path.read_bytes()

    done = _finish(binary, producer, env, consumer)
    assert done.returncode == 0, (done.stdout, done.stderr)
    assert "roles_check" in done.stdout and "gaps: none" in done.stdout
    assert set(_report_roles(done.stdout)) == set(_core_roles())
    assert layout_path.read_bytes() == before
    assert b"fresh-night" in layout_path.read_bytes()
    assert not (consumer / ".agents" / "config.toml").exists()

    journal = _journal(consumer)
    verdicts = {entry["id"]: entry["verdict"] for entry in journal["packages"]}
    assert verdicts["roles-layout"] == "applicable"
    artifacts = [path for step in journal["steps"] for path in step.get("artifacts", [])]
    assert len(artifacts) == 2, artifacts
    copies = {Path(path) for path in artifacts}
    assert all(copy.is_file() for copy in copies), copies
    assert all(str(copy).startswith(str(home / "state" / "ontoship")) for copy in copies)
    layout_copy = next(copy for copy in copies if copy.name.startswith("layouts."))
    assert layout_copy.read_bytes() == before
    registry_copy = next(copy for copy in copies if ".config.toml." in copy.name)
    assert registry_copy.read_bytes() == (
        REPO / "upgrade" / "probe" / "tree" / ".agents" / "config.toml").read_bytes()

    repeat = _run(binary, producer, env, "apply", "--consumer", str(consumer))
    assert repeat.returncode == 0, repeat.stderr
    assert "no-op" in repeat.stdout
    plan = _run(binary, producer, env, "plan", "--consumer", str(consumer))
    assert plan.returncode == 0, plan.stderr
    assert "skip: roles-layout" in plan.stdout


def test_roles_layout_skips_without_registry(
        binary: Path, producer: Path, tmp_path: Path) -> None:
    """spec: docs/plans/roles-layout-live-source.md#Г2 — без реестра ролей
    пакет skip и живой файл не меняется."""
    consumer = _probe(tmp_path)
    home = _home(tmp_path)
    env = dict(os.environ, DSH_HOME=str(home))
    (consumer / ".agents" / "config.toml").unlink()
    _git(consumer, "add", "-A")
    _git(consumer, "commit", "-m", "без реестра ролей")
    before = (home / "ontoship" / "layouts.yaml").read_bytes()

    plan = _run(binary, producer, env, "plan", "--consumer", str(consumer))
    assert plan.returncode == 0, plan.stderr
    assert "skip: roles-layout" in plan.stdout
    done = _finish(binary, producer, env, consumer)
    assert done.returncode == 0, (done.stdout, done.stderr)
    assert (home / "ontoship" / "layouts.yaml").read_bytes() == before


def test_roles_layout_refuses_zero_active_layouts(
        binary: Path, producer: Path, tmp_path: Path) -> None:
    """spec: docs/plans/roles-layout-live-source.md#Г3 — ноль активных
    раскладок — стоп, реестр не снят."""
    consumer = _probe(tmp_path)
    home = _home(tmp_path)
    env = dict(os.environ, DSH_HOME=str(home))
    live = home / "ontoship" / "layouts.yaml"
    marker = "  - name: fresh\n    active: true\n"
    text = live.read_text("utf-8")
    assert marker in text
    live.write_text(text.replace(marker, "  - name: fresh\n    active: false\n", 1), "utf-8")

    result = _finish(binary, producer, env, consumer)
    assert result.returncode == 2, (result.stdout, result.stderr)
    assert "активных раскладок 0" in result.stderr
    assert (consumer / ".agents" / "config.toml").exists()


def test_roles_layout_refuses_two_active_layouts(
        binary: Path, producer: Path, tmp_path: Path) -> None:
    """spec: docs/plans/roles-layout-live-source.md#Г3 — две активные
    раскладки — стоп, реестр не снят."""
    consumer = _probe(tmp_path)
    home = _home(tmp_path)
    env = dict(os.environ, DSH_HOME=str(home))
    live = home / "ontoship" / "layouts.yaml"
    marker = "  - name: fresh-night\n    active: false\n"
    text = live.read_text("utf-8")
    assert marker in text
    live.write_text(text.replace(marker, "  - name: fresh-night\n    active: true\n", 1), "utf-8")

    result = _finish(binary, producer, env, consumer)
    assert result.returncode == 2, (result.stdout, result.stderr)
    assert "активных раскладок 2" in result.stderr
    assert (consumer / ".agents" / "config.toml").exists()


def test_roles_layout_refuses_mixed_role_set(
        binary: Path, producer: Path, tmp_path: Path) -> None:
    """spec: docs/plans/roles-layout-live-source.md#Г3 — разный набор ролей
    в раскладках — стоп, реестр не снят."""
    consumer = _probe(tmp_path)
    home = _home(tmp_path)
    env = dict(os.environ, DSH_HOME=str(home))
    live = home / "ontoship" / "layouts.yaml"
    marker = "      scout: cash-off\n"
    text = live.read_text("utf-8")
    assert marker in text
    live.write_text(text.replace(marker, marker + "      reviewer-extra: cash-off\n", 1), "utf-8")

    result = _finish(binary, producer, env, consumer)
    assert result.returncode == 2, (result.stdout, result.stderr)
    assert "набор ролей раскладок разный" in result.stderr
    assert (consumer / ".agents" / "config.toml").exists()


def test_roles_layout_refuses_undeclared_route(
        binary: Path, producer: Path, tmp_path: Path) -> None:
    """spec: docs/plans/roles-layout-live-source.md#Г3 — роль на необъявленном
    маршруте — стоп, реестр не снят."""
    consumer = _probe(tmp_path)
    home = _home(tmp_path)
    env = dict(os.environ, DSH_HOME=str(home))
    live = home / "ontoship" / "layouts.yaml"
    text = live.read_text("utf-8")
    marker = "      reviewer-spec: cash-latest-high\n"
    assert marker in text
    live.write_text(text.replace(marker,
                                 "      reviewer-spec: cash-enterprise\n", 1), "utf-8")

    result = _finish(binary, producer, env, consumer)
    assert result.returncode == 2, (result.stdout, result.stderr)
    assert "незаявленный маршрут" in result.stderr
    assert (consumer / ".agents" / "config.toml").exists()


def test_roles_layout_refuses_old_snapshot_without_core_roles(
        binary: Path, producer: Path, tmp_path: Path) -> None:
    """spec: docs/plans/roles-layout-live-source.md#Г3 — старый снимок без
    трёх ролей ядра — стоп, реестр не снят."""
    consumer = _probe(tmp_path)
    home = _home(tmp_path, OLD_LAYOUT)
    env = dict(os.environ, DSH_HOME=str(home))

    result = _finish(binary, producer, env, consumer)
    assert result.returncode == 2, (result.stdout, result.stderr)
    assert "роль ядра" in result.stderr
    assert (consumer / ".agents" / "config.toml").exists()


def test_roles_layout_seeds_template_when_live_file_is_missing(
        binary: Path, producer: Path, tmp_path: Path) -> None:
    """spec: docs/plans/roles-layout-live-source.md#Г2 — файла хоста нет:
    проверенный шаблон засевает файл, реестр снят."""
    consumer = _probe(tmp_path)
    home = tmp_path / "dsh-home"
    env = dict(os.environ, DSH_HOME=str(home))

    done = _finish(binary, producer, env, consumer)
    assert done.returncode == 0, (done.stdout, done.stderr)
    assert (home / "ontoship" / "layouts.yaml").read_bytes() == MATRIX.read_bytes()
    assert not (consumer / ".agents" / "config.toml").exists()


def test_roles_layout_does_not_read_matrix_when_live_exists(tmp_path: Path) -> None:
    """spec: docs/plans/roles-layout-live-source.md#Г1 — при живом файле
    матрица не читается: её нечитаемость не мешает check и seed."""
    consumer = _probe(tmp_path)
    home = _home(tmp_path)
    producer = tmp_path / "producer"
    (producer / "skills" / "init").mkdir(parents=True)
    shutil.copy(REPO / "skills" / "init" / "roles.py",
                producer / "skills" / "init" / "roles.py")
    # Не файл, а каталог на месте шаблона: если пакет попробует его прочесть,
    # проверка упадёт.
    (producer / "plugins" / "dsh-ontoship" / "layouts.example.yaml").mkdir(parents=True)
    env = dict(os.environ, DSH_HOME=str(home), UPGRADE_PRODUCER=str(producer))
    before = (home / "ontoship" / "layouts.yaml").read_bytes()
    check = subprocess.run(
        ["bash", str(APPLY), "check", str(consumer)],
        env=env, capture_output=True, text=True, encoding="utf-8")
    assert check.returncode == 0, (check.stdout, check.stderr)
    assert "roles_check" in check.stdout
    seed = subprocess.run(
        ["bash", str(APPLY), "seed", str(consumer)],
        env=env, capture_output=True, text=True, encoding="utf-8")
    assert seed.returncode == 0, (seed.stdout, seed.stderr)
    assert (home / "ontoship" / "layouts.yaml").read_bytes() == before
    assert not (consumer / ".agents" / "config.toml").exists()


def _direct_producer(tmp_path: Path, matrix: str | None) -> Path:
    producer = tmp_path / "producer"
    (producer / "skills" / "init").mkdir(parents=True)
    shutil.copy(REPO / "skills" / "init" / "roles.py",
                producer / "skills" / "init" / "roles.py")
    if matrix is not None:
        (producer / "plugins" / "dsh-ontoship").mkdir(parents=True)
        (producer / "plugins" / "dsh-ontoship" / "layouts.example.yaml").write_text(
            matrix, "utf-8")
    return producer


def test_roles_layout_refuses_invalid_template_before_seeding(tmp_path: Path) -> None:
    """spec: docs/plans/roles-layout-live-source.md#Г2 — негодный шаблон
    проверяется до записи: файла нет, реестр на месте."""
    consumer = _probe(tmp_path)
    home = tmp_path / "dsh-home"
    home.mkdir()
    matrix = MATRIX.read_text("utf-8")
    matrix = re.sub(r"^      worker: .*\n", "", matrix, flags=re.M)
    producer = _direct_producer(tmp_path, matrix)
    env = dict(os.environ, DSH_HOME=str(home), UPGRADE_PRODUCER=str(producer))

    result = subprocess.run(
        ["bash", str(APPLY), "seed", str(consumer)],
        env=env, capture_output=True, text=True, encoding="utf-8")
    assert result.returncode != 0, (result.stdout, result.stderr)
    assert "роль ядра" in result.stderr
    assert not (home / "ontoship" / "layouts.yaml").exists()
    assert (consumer / ".agents" / "config.toml").exists()


def test_roles_layout_refuses_to_write_live_at_a_file_path(tmp_path: Path) -> None:
    """spec: docs/plans/roles-layout-live-source.md#Г2 — отказ записи
    засева: файла нет, реестр на месте."""
    consumer = _probe(tmp_path)
    home = tmp_path / "dsh-home"
    home.mkdir()
    (home / "ontoship").write_text("not a directory\n", "utf-8")
    producer = _direct_producer(tmp_path, MATRIX.read_text("utf-8"))
    env = dict(os.environ, DSH_HOME=str(home), UPGRADE_PRODUCER=str(producer))

    result = subprocess.run(
        ["bash", str(APPLY), "seed", str(consumer)],
        env=env, capture_output=True, text=True, encoding="utf-8")
    assert result.returncode != 0, (result.stdout, result.stderr)
    assert "каталог раскладки не создан" in result.stderr
    assert (home / "ontoship").is_file()
    assert (consumer / ".agents" / "config.toml").exists()


def test_roles_layout_skips_without_registry_and_live_file(
        binary: Path, producer: Path, tmp_path: Path) -> None:
    """spec: docs/plans/roles-layout-live-source.md#Г2 — нет ни реестра,
    ни живого файла: пакет skip, файл не создаётся."""
    consumer = _probe(tmp_path)
    home = tmp_path / "dsh-home"
    env = dict(os.environ, DSH_HOME=str(home))
    (consumer / ".agents" / "config.toml").unlink()
    _git(consumer, "add", "-A")
    _git(consumer, "commit", "-m", "без реестра и без раскладки")
    plan = _run(binary, producer, env, "plan", "--consumer", str(consumer))
    assert plan.returncode == 0, plan.stderr
    assert "skip: roles-layout" in plan.stdout
    done = _finish(binary, producer, env, consumer)
    assert done.returncode == 0, (done.stdout, done.stderr)
    assert not (home / "ontoship" / "layouts.yaml").exists()


def test_roles_layout_package_verifies(binary: Path) -> None:
    """spec: docs/plans/roles-layout-live-source.md#Г4 — verify --package
    зелёный: применимость, skip и три шага с ожиданиями и evidence."""
    result = _run(binary, REPO, dict(os.environ), "verify", "--package",
                  "roles-layout")
    assert result.returncode == 0, result.stderr
    assert "verify: ok" in result.stdout
