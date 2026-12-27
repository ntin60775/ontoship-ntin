"""Script guard for the unit merge, rollback, status and lock cycle.

The test replays the unit git cycle on a temporary repository without models:
two ticket commits on the unit branch, the unit merge, equality of `main` and
`merge-tip`, a red rollback to `merge-base`, a rework commit without removing
readiness lines, the repeated merge, the replacement of every readiness line
by one merged status line and the worktree lock/unlock removal contour.

spec: docs/plans/unit-worktree.md#Г4 — откат, доработка и повторное
      общее слияние юнита
"""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILLS = (
    REPO / "skills" / "ship" / "SKILL.md",
    REPO / "skills" / "orchestrator" / "SKILL.md",
    REPO / "docs" / "decisions" / "ontoship-core.md",
    REPO / "skills" / "ship" / "references" / "method-phases.md",
)
GIT_ENV = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
}
UNIT_CYCLE_ANCHORS = (
    "`refs/ontoship/review/<unit>/merge-base`",
    "`refs/ontoship/review/<unit>/merge-tip`",
    "`Статус: принят <дата>`",
    "`Статус: влит <дата>`",
)


def _git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True,
                          text=True, encoding="utf-8", env=GIT_ENV)


def _git_ok(cwd: Path, *args: str) -> str:
    result = _git(cwd, *args)
    assert result.returncode == 0, (
        f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def _commit(cwd: Path, message: str) -> str:
    _git_ok(cwd, "add", "-A")
    _git_ok(cwd, "-c", "commit.gpgsign=false", "-c", "user.name=t",
            "-c", "user.email=t@e", "commit", "-qm", message)
    return _git_ok(cwd, "rev-parse", "HEAD")


def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", text).lower()


def _unit_cycle_anchor_errors(text: str) -> list[str]:
    flat = _flat(text)
    return [anchor for anchor in UNIT_CYCLE_ANCHORS
            if _flat(anchor) not in flat]


def test_full_unit_merge_rollback_and_lock_cycle(tmp_path: Path) -> None:
    """spec: docs/plans/unit-worktree.md#Г4 — полный git-цикл юнита:
    две строки статуса готовности в ветке юнита, ссылки merge-base и
    merge-tip, общее слияние и равенство вершин, красный откат к
    merge-base, доработка новым коммитом без снятия статусов, перезапись
    ссылок и повторное слияние, замена статусов на влитие без дублей и
    ровно одна строка `Статус:`; замок lock/unlock и удаление worktree."""
    for carrier in SKILLS:
        assert _unit_cycle_anchor_errors(
            carrier.read_text("utf-8")) == [], carrier

    repo = tmp_path / "repo"
    repo.mkdir()
    _git_ok(repo, "init", "-q", "-b", "main")
    (repo / ".gitignore").write_text(
        ".agents/worktrees/\n", "utf-8")
    tickets = repo / "tickets" / "demo"
    tickets.mkdir(parents=True)
    (tickets / "01-one.md").write_text("# 01\n", "utf-8")
    (tickets / "02-two.md").write_text("# 02\n", "utf-8")
    (repo / "README.md").write_text("base\n", "utf-8")
    base_commit = _commit(repo, "base")
    main_start = _git_ok(repo, "rev-parse", "main")

    worktree = repo / ".agents" / "worktrees" / "demo"
    worktree.parent.mkdir(parents=True)
    _git_ok(repo, "worktree", "add", "-q", "-b", "demo",
            str(worktree), "HEAD")

    ticket_one = worktree / "tickets" / "demo" / "01-one.md"
    ticket_one.write_text(
        "# 01\n\nСтатус: принят 2026-12-27\n", "utf-8")
    ticket_tip_one = _commit(worktree, "ticket 01 accepted")
    ticket_two = worktree / "tickets" / "demo" / "02-two.md"
    ticket_two.write_text(
        "# 02\n\nСтатус: принят 2026-12-27\n", "utf-8")
    first_unit_tip = _commit(worktree, "ticket 02 accepted")
    assert first_unit_tip != ticket_tip_one

    _git_ok(repo, "update-ref",
            "refs/ontoship/review/demo/merge-base", main_start)
    _git_ok(repo, "update-ref",
            "refs/ontoship/review/demo/merge-tip", first_unit_tip)
    print(f"main_start={main_start}")
    print(f"ticket_tip_one={ticket_tip_one}")
    print(f"first_unit_tip={first_unit_tip}")

    _git_ok(repo, "merge", "--quiet", "demo")
    main_after_merge = _git_ok(repo, "rev-parse", "main")
    merge_tip_one = _git_ok(
        repo, "rev-parse", "refs/ontoship/review/demo/merge-tip")
    print(f"main_after_merge={main_after_merge}")
    print(f"merge_tip_one={merge_tip_one}")
    assert main_after_merge == merge_tip_one
    assert main_after_merge == first_unit_tip

    _git_ok(repo, "reset", "--hard", main_start)
    main_after_reset = _git_ok(repo, "rev-parse", "main")
    unit_after_reset = _git_ok(worktree, "rev-parse", "HEAD")
    print(f"main_after_reset={main_after_reset}")
    print(f"unit_after_reset={unit_after_reset}")
    assert main_after_reset == main_start
    assert unit_after_reset == first_unit_tip

    (worktree / "rework.txt").write_text("rework\n", "utf-8")
    rework_tip = _commit(worktree, "unit rework")
    ticket_one_text = ticket_one.read_text("utf-8")
    ticket_two_text = ticket_two.read_text("utf-8")
    assert "Статус: принят 2026-12-27" in ticket_one_text
    assert "Статус: принят 2026-12-27" in ticket_two_text
    print(f"rework_tip={rework_tip}")

    _git_ok(repo, "update-ref",
            "refs/ontoship/review/demo/merge-base", main_start)
    _git_ok(repo, "update-ref",
            "refs/ontoship/review/demo/merge-tip", rework_tip)
    _git_ok(repo, "merge", "--quiet", "demo")
    main_after_second_merge = _git_ok(repo, "rev-parse", "main")
    merge_tip_two = _git_ok(
        repo, "rev-parse", "refs/ontoship/review/demo/merge-tip")
    print(f"main_after_second_merge={main_after_second_merge}")
    print(f"merge_tip_two={merge_tip_two}")
    assert main_after_second_merge == merge_tip_two
    assert main_after_second_merge == rework_tip

    for path in (repo / "tickets" / "demo" / "01-one.md",
                 repo / "tickets" / "demo" / "02-two.md"):
        text = path.read_text("utf-8")
        assert text.count("Статус: принят 2026-12-27") == 1
        path.write_text(
            text.replace("Статус: принят 2026-12-27",
                         "Статус: влит 2026-12-27"), "utf-8")
    status_commit = _commit(repo, "unit statuses merged")
    print(f"status_commit={status_commit}")

    ancestor = _git(repo, "merge-base", "--is-ancestor",
                    rework_tip, "main")
    assert ancestor.returncode == 0, ancestor.stderr
    for path in (repo / "tickets" / "demo" / "01-one.md",
                 repo / "tickets" / "demo" / "02-two.md"):
        lines = path.read_text("utf-8").splitlines()
        status_lines = [line for line in lines
                        if line.startswith("Статус:")]
        print(f"{path.name}: {status_lines}")
        assert status_lines == ["Статус: влит 2026-12-27"]
        assert lines.count("Статус: влит 2026-12-27") == 1

    porcelain_before = _git_ok(worktree, "status", "--porcelain")
    assert porcelain_before == ""
    _git_ok(repo, "worktree", "lock", "--reason",
            "ontoship-unit:demo", str(worktree))
    locked = _git_ok(repo, "worktree", "list", "--porcelain")
    print("worktree_list_locked:")
    print(locked)
    assert "locked" in locked
    assert "ontoship-unit:demo" in locked

    _git_ok(worktree, "switch", "-q", "-c", "lock-probe")
    _git_ok(worktree, "switch", "-q", "demo")
    refused = _git(repo, "worktree", "remove", str(worktree))
    assert refused.returncode != 0, "locked worktree was removed without unlock"
    _git_ok(repo, "worktree", "unlock", str(worktree))
    _git_ok(repo, "worktree", "remove", str(worktree))
    final_list = _git_ok(repo, "worktree", "list", "--porcelain")
    print("worktree_list_after_remove:")
    print(final_list)
    assert str(worktree) not in final_list
    assert _git_ok(repo, "status", "--porcelain") == ""
    assert _git_ok(repo, "rev-parse", "main") == status_commit
    assert _git_ok(repo, "rev-parse", "demo") == rework_tip
