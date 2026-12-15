"""The continue-state package on the probe snapshot (upgrade-engine ticket 06).

The suite builds the engine binary and runs the real transition package
against the repository fixture ``upgrade/probe``: the state file is archived
under an isolated ``DSH_HOME`` and removed, the dead links are stripped, a
consumer without the file gets a skip. The Go tests are the primary contour;
this file proves the same contract through the process boundary, where the
repository's CI runs.

spec: docs/plans/upgrade-engine.md#Г7 — пакет continue-state: файл состояния
      и мёртвые ссылки; снимок upgrade/probe; DSH_HOME изолирован
"""
from __future__ import annotations

import datetime
import os
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
ENGINE = REPO / "upgrade" / "engine"
PROBE = REPO / "upgrade" / "probe" / "build.sh"

LEDGER = """\
schema: ontoship-ledger/1
base: v1.0.0
versions:
  - version: v1.0.0
    tag: v1.0.0
    packages: [continue-state]
"""

INSTALL = """\
#!/usr/bin/env bash
set -euo pipefail
mkdir -p "$UPGRADE_CONSUMER/.agents/skills"
cp -R "$UPGRADE_PRODUCER/skills/." "$UPGRADE_CONSUMER/.agents/skills/"
"""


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
    """A producer checkout whose ledger names the real continue-state package."""
    root = tmp_path / "producer"
    (root / "upgrade" / "packages").mkdir(parents=True)
    (root / "upgrade" / "ledger.yaml").write_text(LEDGER, "utf-8")
    (root / "skills" / "demo").mkdir(parents=True)
    (root / "skills" / "demo" / "SKILL.md").write_text("# demo\n", "utf-8")
    (root / "scripts").mkdir()
    (root / "scripts" / "install.sh").write_text(INSTALL, "utf-8")
    (root / "scripts" / "install.sh").chmod(0o755)
    (root / "plugins" / "dsh-ontoship").mkdir(parents=True)
    shutil.copy(REPO / "plugins" / "dsh-ontoship" / "layouts.example.yaml",
                root / "plugins" / "dsh-ontoship" / "layouts.example.yaml")
    (root / "upgrade" / "packages" / "continue-state").symlink_to(
        REPO / "upgrade" / "packages" / "continue-state")
    _git(root, "init", "-q")
    return root


def _probe(tmp_path: Path) -> Path:
    """Materialize the repository snapshot into a fresh consumer repository."""
    consumer = tmp_path / "probe-consumer"
    subprocess.run(["bash", str(PROBE), str(consumer)], check=True,
                   capture_output=True)
    return consumer


def _run(binary: Path, producer: Path, env: dict[str, str],
         *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([str(binary), *args], cwd=producer, env=env,
                          capture_output=True, text=True, encoding="utf-8")


def _finish(binary: Path, producer: Path, env: dict[str, str],
            consumer: Path,
            first: subprocess.CompletedProcess | None = None) -> subprocess.CompletedProcess:
    """Run apply the way the calling session does: every brief is resumed."""
    result = first or _run(binary, producer, env, "apply",
                           "--consumer", str(consumer))
    for _ in range(9):
        if result.returncode != 4:
            return result
        result = _run(binary, producer, env, "apply", "--consumer",
                      str(consumer), "--resume")
    raise AssertionError(f"briefs do not end: {result.stdout}")


def test_continue_state_strips_the_state_file_on_the_probe(
        binary: Path, producer: Path, tmp_path: Path) -> None:
    """spec: docs/plans/upgrade-engine.md#Г7 — архив под DSH_HOME, файл снят, ссылки сняты, бриф поставки
    отдан кодом 4, а прогон закрывается --resume."""
    consumer = _probe(tmp_path)
    home = tmp_path / "dsh-home"
    env = dict(os.environ, DSH_HOME=str(home))

    fresh = _run(binary, producer, env, "apply", "--consumer", str(consumer))
    assert fresh.returncode == 4, (fresh.stdout, fresh.stderr)
    done = _finish(binary, producer, env, consumer, first=fresh)
    assert done.returncode == 0, (done.stdout, done.stderr)

    assert not (consumer / "docs" / "ops" / "continue.md").exists()
    stamp = datetime.date.today().isoformat()
    archive = (home / "state" / "ontoship" / "legacy-archive" / "continue"
               / f"probe-consumer-{stamp}" / "docs" / "ops" / "continue.md")
    assert archive.is_file(), archive
    assert archive.read_bytes() == (
        REPO / "upgrade" / "probe" / "tree" / "docs" / "ops" / "continue.md"
    ).read_bytes()

    legacy = (consumer / "docs" / "plans" / "legacy-unit.md").read_text("utf-8")
    assert "../ops/continue.md" not in legacy
    assert "`docs/ops/continue.md`" in legacy
    open_unit = (consumer / "docs" / "plans" / "open-unit.md").read_text("utf-8")
    assert "continue.md" not in open_unit


def test_continue_state_skips_without_the_state_file(
        binary: Path, producer: Path, tmp_path: Path) -> None:
    """spec: docs/plans/upgrade-engine.md#Г7 — на снимке без файла пакет виден как skip, архив не пишется."""
    consumer = _probe(tmp_path)
    (consumer / "docs" / "ops" / "continue.md").unlink()
    _git(consumer, "add", "-A")
    _git(consumer, "commit", "-m", "без файла состояния")
    home = tmp_path / "dsh-home"
    env = dict(os.environ, DSH_HOME=str(home))

    plan = _run(binary, producer, env, "plan", "--consumer", str(consumer))
    assert plan.returncode == 0, plan.stderr
    assert "skip: continue-state" in plan.stdout

    done = _finish(binary, producer, env, consumer)
    assert done.returncode == 0, (done.stdout, done.stderr)
    assert not (home / "state").exists()


def test_continue_state_package_verifies(binary: Path) -> None:
    """spec: docs/plans/upgrade-engine.md#Г7 — verify --package зелёный: манифест с ожиданиями и evidence."""
    result = _run(binary, REPO, dict(os.environ), "verify", "--package",
                  "continue-state")
    assert result.returncode == 0, result.stderr
    assert "verify: ok" in result.stdout
