"""Script guard for the unit worktree entry links, lock and removal.

The unit worktree gets ordinary `.agents/skills` and `.agents/packs`
directories with symlinks to individual entries of the main checkout. The
script checks both main-checkout shapes (with and without packs), the
idempotent second run, the clean porcelain, the worktree lock field and the
forced-unlock rule before `git worktree remove`.

spec: docs/plans/unit-worktree.md#Г1 — один worktree и одна ветка юнита
spec: docs/plans/unit-worktree.md#Г5 — ссылки записей и снятие замка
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
)
ENTRY_LINK_ANCHORS = (
    "обычные каталоги `.agents/skills` и `.agents/packs`",
    "ссылки на отдельные записи",
    "если в основном checkout нет `.agents/packs`, в worktree создаётся "
    "пустой обычный каталог",
    "перед каждым тикетом и гейтами восстанавливаются отсутствующие или "
    "битые ссылки записей без вложенных ссылок каталога",
    "существующие ссылки записей проверяются на битость",
)


def _git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True,
                          text=True, encoding="utf-8")


def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", text).lower()


def _entry_link_errors(text: str) -> list[str]:
    flat = _flat(text)
    return [anchor for anchor in ENTRY_LINK_ANCHORS if anchor not in flat]


def _sync_entries(main: Path, worktree: Path) -> None:
    """Create ordinary dirs and entry links; repair missing or broken links."""
    for folder in ("skills", "packs"):
        dest = worktree / ".agents" / folder
        if dest.is_symlink() or (dest.exists() and not dest.is_dir()):
            dest.unlink()
        dest.mkdir(parents=True, exist_ok=True)
        source = main / ".agents" / folder
        entries = sorted(source.iterdir()) if source.is_dir() else []
        for entry in entries:
            link = dest / entry.name
            if link.is_symlink():
                if (link.exists()
                        and link.resolve() == entry.resolve()):
                    continue
                link.unlink()
            elif link.exists():
                continue
            os.symlink(entry, link, target_is_directory=entry.is_dir())


def _make_main(base: Path, with_packs: bool) -> Path:
    main = base / "main"
    main.mkdir(parents=True)
    assert _git(main, "init", "-q").returncode == 0
    assert _git(main, "config", "user.email", "t@e").returncode == 0
    assert _git(main, "config", "user.name", "t").returncode == 0
    (main / ".gitignore").write_text(
        ".agents/skills/\n.agents/packs/\n.agents/worktrees/\n", "utf-8")
    (main / "README.md").write_text("base\n", "utf-8")
    for name in ("alpha", "beta"):
        entry = main / ".agents" / "skills" / name
        entry.mkdir(parents=True)
        (entry / "SKILL.md").write_text(f"{name}\n", "utf-8")
    if with_packs:
        pack = main / ".agents" / "packs" / "pack-a"
        pack.mkdir(parents=True)
        (pack / "SKILL.md").write_text("pack\n", "utf-8")
    assert _git(main, "add", ".gitignore", "README.md").returncode == 0
    assert _git(main, "-c", "user.name=t", "-c", "user.email=t@e",
                "commit", "-qm", "base").returncode == 0
    return main


def _link_names(directory: Path) -> list[tuple[str, str]]:
    return sorted((path.name, os.readlink(path))
                  for path in directory.iterdir() if path.is_symlink())


def test_symlink_entries_clean_and_removal(tmp_path: Path) -> None:
    """spec: docs/plans/unit-worktree.md#Г1 — один worktree юнита, ссылки
    записей и уборка только с замком и без --force.
    spec: docs/plans/unit-worktree.md#Г5 — обычные каталоги .agents/skills
    и .agents/packs, идемпотентное восстановление ссылок записей.

    The carriers must describe the entry links, not a directory symlink.
    Then the script replays both main-checkout shapes on a temporary repo.
    """
    for carrier in SKILLS:
        text = carrier.read_text("utf-8")
        assert _entry_link_errors(text) == [], carrier
        mutated = re.sub(
            re.escape("ссылки на отдельные записи"),
            "симлинк всего каталога", text, count=1, flags=re.IGNORECASE)
        assert mutated != text
        assert _entry_link_errors(mutated) != [], carrier

    for with_packs in (True, False):
        main = _make_main(tmp_path / ("packs" if with_packs else "nopacks"),
                          with_packs)
        worktree = main / ".agents" / "worktrees" / "demo"
        assert _git(main, "worktree", "add", "-q", "-b", "demo",
                    str(worktree), "HEAD").returncode == 0

        _sync_entries(main, worktree)
        for folder in ("skills", "packs"):
            directory = worktree / ".agents" / folder
            assert directory.is_dir() and not directory.is_symlink()
        assert (worktree / ".agents" / "skills" / "alpha" / "SKILL.md").is_file()
        assert (worktree / ".agents" / "skills" / "beta" / "SKILL.md").is_file()
        if with_packs:
            assert (worktree / ".agents" / "packs" / "pack-a"
                    / "SKILL.md").is_file()
        else:
            assert list((worktree / ".agents" / "packs").iterdir()) == []
            assert (main / ".agents" / "packs").exists() is False

        assert _git(worktree, "status", "--porcelain",
                    "--", ".agents").stdout.strip() == ""
        assert _git(worktree, "status", "--porcelain").stdout.strip() == ""

        before = _link_names(worktree / ".agents" / "skills")
        _sync_entries(main, worktree)
        assert _link_names(worktree / ".agents" / "skills") == before
        assert _git(worktree, "status", "--porcelain").stdout.strip() == ""

        broken = worktree / ".agents" / "skills" / "alpha"
        broken.unlink()
        os.symlink("/nonexistent/unit-worktree-entry", broken)
        _sync_entries(main, worktree)
        assert broken.is_symlink()
        assert broken.resolve() == (
            main / ".agents" / "skills" / "alpha").resolve()

        assert _git(main, "worktree", "lock", "--reason",
                    "ontoship-unit:demo", str(worktree)).returncode == 0
        porcelain = _git(main, "worktree", "list", "--porcelain").stdout
        assert "locked" in porcelain
        assert "ontoship-unit:demo" in porcelain

        refused = _git(main, "worktree", "remove", str(worktree))
        assert refused.returncode != 0
        assert _git(main, "worktree", "unlock", str(worktree)).returncode == 0
        removed = _git(main, "worktree", "remove", str(worktree))
        assert removed.returncode == 0, removed.stderr

        assert (main / ".agents" / "skills" / "alpha" / "SKILL.md").is_file()
        assert (main / ".agents" / "skills" / "beta" / "SKILL.md").is_file()
        if with_packs:
            assert (main / ".agents" / "packs" / "pack-a"
                    / "SKILL.md").is_file()
