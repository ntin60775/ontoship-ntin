"""The engine CLI contract over a built binary (upgrade-engine ticket 03).

The suite builds ``upgrade/engine`` and talks to the real binary, not to the
Go functions: ``status --json``, ``plan --json`` and ``apply --json`` must
return one parseable document with the fields the calling session reads.
The expected values come from the plan's «Готово» Г4 and the ticket, not
from the engine's own code.

A missing Go toolchain is a named skip, not a quiet pass: the Go tests stay
the primary contour (``.github/workflows/go.yml``), and this file proves the
same contract through the process boundary.

The delivery steps of ticket 05 are part of the process contract too: a fresh
apply stops at the init brief with code 4, and ``--resume`` finishes the run.

spec: docs/plans/upgrade-engine.md#Г4 — CLI: status/plan/apply/verify,
      --json, коды выхода 0/2/3/4; #Г6 — шаги поставки и бриф init
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
ENGINE = REPO / "upgrade" / "engine"

LEDGER = """\
schema: ontoship-ledger/1
base: v1.0.0
versions:
  - version: v1.0.0
    tag: v1.0.0
    packages: [alpha]
"""

# The delivery step runs the producer's install script; the stub stands in for
# the real one (its own contract is tests/test_install.py) and puts the
# producer's skills into the consumer.
INSTALL = """\
#!/usr/bin/env bash
set -euo pipefail
printf '%s\\n' "$*" >> install-args.log
mkdir -p "$UPGRADE_CONSUMER/.agents/skills"
cp -R "$UPGRADE_PRODUCER/skills/." "$UPGRADE_CONSUMER/.agents/skills/"
"""

MANIFEST = """\
id: alpha
applies_when: []
on_inapplicable: stop
steps:
  - type: run
    run: printf 'alpha\\n' >> order.txt
    expect: шаг выполнен
    evidence: upgrade/evidence.txt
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
def workspace(tmp_path: Path) -> tuple[Path, Path]:
    """A producer checkout with one package and a clean consumer repo."""
    producer = tmp_path / "producer"
    (producer / "upgrade" / "packages" / "alpha").mkdir(parents=True)
    (producer / "upgrade" / "ledger.yaml").write_text(LEDGER, "utf-8")
    (producer / "upgrade" / "evidence.txt").write_text("evidence\n", "utf-8")
    (producer / "upgrade" / "packages" / "alpha" / "manifest.yaml").write_text(
        MANIFEST, "utf-8")
    (producer / "skills" / "demo").mkdir(parents=True)
    (producer / "skills" / "demo" / "SKILL.md").write_text("# demo\n", "utf-8")
    # The delivery checks read the layout matrix of the plugin the producer
    # ships: the real matrix of the checkout, not a copy.
    (producer / "plugins" / "dsh-ontoship").mkdir(parents=True)
    shutil.copy(REPO / "plugins" / "dsh-ontoship" / "layouts.example.yaml",
                producer / "plugins" / "dsh-ontoship" / "layouts.example.yaml")
    (producer / "scripts").mkdir()
    (producer / "scripts" / "install.sh").write_text(INSTALL, "utf-8")
    (producer / "scripts" / "install.sh").chmod(0o755)
    _git(producer, "init", "-q")

    consumer = tmp_path / "consumer"
    consumer.mkdir()
    _git(consumer, "init", "-q")
    _git(consumer, "config", "user.email", "test@example.com")
    _git(consumer, "config", "user.name", "test")
    (consumer / "README.md").write_text("consumer\n", "utf-8")
    _git(consumer, "add", "-A")
    _git(consumer, "commit", "-m", "init")
    return producer, consumer


def _run(binary: Path, producer: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([str(binary), *args], cwd=producer,
                          capture_output=True, text=True, encoding="utf-8")


def test_upgrade_cli_json_contract(binary: Path, workspace) -> None:
    """spec: docs/plans/upgrade-engine.md#Г4 — `status --json` is one
    document naming version, drift, target and package verdicts; `apply
    --json` reports the finished run and `status` then reads the stamp."""
    producer, consumer = workspace
    result = _run(binary, producer, "status", "--consumer", str(consumer),
                  "--json")
    assert result.returncode == 0, result.stderr
    status = json.loads(result.stdout)
    assert status["version"] == "неизвестна"
    assert status["version_known"] is False
    assert status["drift"] == "не вычислим"
    assert status["target"] == "v1.0.0"
    assert [pkg["verdict"] for pkg in status["packages"]] == ["applicable"]

    plan = _run(binary, producer, "plan", "--consumer", str(consumer), "--json")
    assert plan.returncode == 0, plan.stderr
    steps = json.loads(plan.stdout)["steps"]
    # The delivery steps lead the plan, then the ledger record: the supply is
    # not a version package, it runs before the transitions.
    assert [(step["package"], step["type"]) for step in steps] == [
        ("supply", "run"), ("supply", "agent"), ("alpha", "run")]
    assert "spawn_role" in steps[1]["payload"]
    assert "roles_check" in steps[1]["payload"]

    # A fresh run stops at the init brief (exit 4): the calling session
    # executes it and resumes the run.
    applied = _run(binary, producer, "apply", "--consumer", str(consumer),
                   "--json")
    assert applied.returncode == 4, (applied.stdout, applied.stderr)
    brief = json.loads(applied.stdout)
    assert brief["result"] == "brief"
    assert brief["paused"]["package"] == "supply"
    assert "roles_check" in brief["paused"]["text"]
    assert not (consumer / "order.txt").exists()
    assert (consumer / ".agents/skills/demo/SKILL.md").is_file()

    resumed = _run(binary, producer, "apply", "--consumer", str(consumer),
                   "--resume", "--json")
    assert resumed.returncode == 0, resumed.stderr
    report = json.loads(resumed.stdout)
    assert report["result"] == "done"
    assert report["target"] == "v1.0.0"
    assert (consumer / "order.txt").read_text("utf-8") == "alpha\n"

    after = json.loads(_run(binary, producer, "status", "--consumer",
                            str(consumer), "--json").stdout)
    assert after["version"] == "v1.0.0"
    # The delivery step installed the core: the installed skill now equals the
    # canon of the target version, so the drift is gone.
    assert after["drift"] == "нет"

    verified = _run(binary, producer, "verify", "--consumer", str(consumer),
                    "--json")
    assert verified.returncode == 0, verified.stderr
    assert json.loads(verified.stdout)["ok"] is True


def test_upgrade_cli_rejects_manifest_with_to(binary: Path, workspace) -> None:
    """spec: docs/plans/plan-format.md#Г4 — поле `to` удалено из схемы
    манифеста: манифест с `to` отвергается с названной причиной."""
    producer, _ = workspace
    manifest = producer / "upgrade" / "packages" / "alpha" / "manifest.yaml"
    manifest.write_text("to: v1.0.0\n" + manifest.read_text("utf-8"), "utf-8")
    result = _run(binary, producer, "verify", "--package", "alpha")
    assert result.returncode == 2, (result.stdout, result.stderr)
    assert "field to not found" in result.stderr, result.stderr


def test_upgrade_cli_exit_codes(binary: Path, workspace) -> None:
    """spec: docs/plans/upgrade-engine.md#Г4 — a dirty consumer tree stops
    with code 2 after apply and leaves the run unstarted."""
    producer, consumer = workspace
    (consumer / "dirty.txt").write_text("x", "utf-8")
    result = _run(binary, producer, "apply", "--consumer", str(consumer))
    assert result.returncode == 2, (result.stdout, result.stderr)
    assert "грязное дерево" in result.stderr
    assert not (consumer / "order.txt").exists()
