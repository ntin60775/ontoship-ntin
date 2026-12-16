"""The kb-plan-format transition package on a seeded old-genre corpus.

The package builds the planformat binary from tools/planformat, migrates the
checked corpus mechanically and then runs check. The test proves the script
through its own boundary: old-genre closed and open specs migrate, excluded
specs stay, an ISO date leaves the file unchanged and fails the check step.

spec: docs/plans/plan-format.md#Г6 — пакет kb-plan-format: сборка бинаря,
      migrate, check, останов на ISO-дате, без агентского шага
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
ENGINE = REPO / "upgrade" / "engine"
PACKAGE = REPO / "upgrade" / "packages" / "kb-plan-format"
SCRIPT = PACKAGE / "apply.sh"
MANIFEST = PACKAGE / "manifest.yaml"

OLD_CLOSED = """\
---
node_type: plan
title: zeta — закрытый старый жанр
service: _platform
status: active
unit: done
updated: 2026-12-01
---

# zeta

## Цель

Перевести спеку.

## Готово

- **Г1 — Переход.** Доказательство.

## Рамки

- Рамки.

## Ограничения

- Ограничение.

## Контекст

- Контекст.
"""

OLD_OPEN = """\
---
node_type: plan
title: beta — открытый старый жанр
service: _platform
status: active
unit: open
updated: 2026-12-01
---

# beta

## Решения

| # | решение |
|---|---|
| 1 | проба |

## Цель

Перевести открытую спеку.

## Готово

- **Г1 — Переход.** Доказательство.

## Рамки

- Рамки.

## Ограничения

- Ограничение.

## Контекст

- Контекст.
"""

EXCLUDED = """\
---
node_type: plan
title: entry — полный съём
service: _platform
status: active
unit: done
updated: 2026-12-01
---

# entry

## Готово

Дата 2026-11-02.
"""

DATED = """\
---
node_type: plan
title: dated — дата в теле
service: _platform
status: active
unit: open
updated: 2026-12-01
---

# dated

## Цель

Оставить файл без изменений.

## Критерии готовности

- **Г1 — Переход.** Доказательство.

## Рамки

- Рамки.

## Ограничения

- Ограничение.

## Контекст

Проверка 2026-12-15.

## Решения

| # | решение |
|---|---|
| 1 | проба |
"""

DATED_OLD = DATED.replace("## Критерии готовности", "## Готово")


def _write_consumer(root: Path, files: dict[str, str]) -> None:
    plans = root / "docs" / "plans"
    plans.mkdir(parents=True)
    for name, text in files.items():
        (plans / name).write_text(text, encoding="utf-8")


def _run(action: str, consumer: Path) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ, UPGRADE_PRODUCER=str(REPO))
    return subprocess.run(
        ["bash", str(SCRIPT), action, str(consumer)],
        capture_output=True, text=True, encoding="utf-8", env=env)


@pytest.fixture(scope="session")
def binary(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The engine binary; no Go toolchain is a named skip."""
    if shutil.which("go") is None:
        pytest.skip("go-toolchain: go отсутствует в PATH, бинарь не собран")
    target = tmp_path_factory.mktemp("upgrade-bin") / "upgrade"
    subprocess.run(["go", "build", "-o", str(target), "."], cwd=ENGINE,
                   check=True, capture_output=True)
    return target


def test_manifest_declares_transition_without_agent_step(binary: Path) -> None:
    """spec: docs/plans/plan-format.md#Г6 — пакет без `to` и без агентского
    шага: build, migrate, check; verify --package зелёный."""
    result = subprocess.run([str(binary), "verify", "--package",
                             "kb-plan-format"], cwd=REPO,
                            capture_output=True, text=True, encoding="utf-8")
    assert result.returncode == 0, result.stderr
    assert "verify: ok" in result.stdout

    text = MANIFEST.read_text("utf-8")
    assert not re.search(r"^to:", text, re.MULTILINE), text
    assert "applies_when: []" in text, text
    assert "type: agent" not in text, text
    assert re.findall(r"^  - type: (\w+)", text, re.MULTILINE) == [
        "run", "run", "check"], text
    for step in text.split("  - type: ")[1:]:
        assert "expect:" in step and "evidence:" in step, step


def test_script_migrates_closed_and_open_specs_and_checks_zero(
        tmp_path: Path) -> None:
    """spec: docs/plans/plan-format.md#Г6 — check до миграции красный,
    migrate переименовывает и переносит, check после — ноль; исключённая
    спека не тронута."""
    consumer = tmp_path / "consumer"
    _write_consumer(consumer, {
        "zeta.md": OLD_CLOSED,
        "beta.md": OLD_OPEN,
        "entry-and-continuity.md": EXCLUDED,
    })
    before_excluded = (consumer / "docs" / "plans" /
                       "entry-and-continuity.md").read_bytes()

    built = _run("build", consumer)
    assert built.returncode == 0, built.stderr
    before = _run("check", consumer)
    assert before.returncode == 1, before.stdout + before.stderr
    assert "неканоническое имя раздела «Готово»" in before.stdout
    assert "проверено 2, исключено 1" in before.stdout

    migrated = _run("migrate", consumer)
    assert migrated.returncode == 0, migrated.stderr
    assert "изменено 2, оставлено ручных 0" in migrated.stdout, migrated.stdout
    after = _run("check", consumer)
    assert after.returncode == 0, after.stdout + after.stderr
    assert "проверено 2, исключено 1" in after.stdout

    zeta = (consumer / "docs" / "plans" / "zeta.md").read_text("utf-8")
    assert "## Готово" not in zeta
    assert "## Критерии готовности" in zeta
    assert zeta.endswith("\n## Решения\n"), zeta
    beta = (consumer / "docs" / "plans" / "beta.md").read_text("utf-8")
    headings = [line[3:].strip() for line in beta.splitlines()
                if line.startswith("## ")]
    assert headings[-1] == "Решения"
    assert headings[:5] == [
        "Цель", "Критерии готовности", "Рамки", "Ограничения", "Контекст"]
    assert "## Готово" not in beta
    assert (consumer / "docs" / "plans" /
            "entry-and-continuity.md").read_bytes() == before_excluded


def test_iso_date_stops_check_and_leaves_the_file_unchanged(
        tmp_path: Path) -> None:
    """spec: docs/plans/plan-format.md#Г6 — migrate не правит дату, check
    выходит 1 списком нарушений; файл с датой остаётся байт-в-байт."""
    consumer = tmp_path / "consumer"
    _write_consumer(consumer, {
        "zeta.md": OLD_CLOSED,
        "dated.md": DATED,
    })
    dated_before = (consumer / "docs" / "plans" / "dated.md").read_bytes()
    assert _run("build", consumer).returncode == 0
    migrated = _run("migrate", consumer)
    assert migrated.returncode == 0, migrated.stderr
    assert "изменено 1, оставлено ручных 1" in migrated.stdout, migrated.stdout
    assert "ISO-дата в теле" in migrated.stdout, migrated.stdout
    assert (consumer / "docs" / "plans" / "dated.md").read_bytes() == dated_before
    check = _run("check", consumer)
    assert check.returncode == 1, check.stdout + check.stderr
    assert "ISO-дата в теле: 2026-12-15" in check.stdout, check.stdout
    assert "dated.md" in check.stdout
    assert (consumer / "docs" / "plans" / "dated.md").read_bytes() == dated_before


def test_migrate_preserves_iso_date_when_it_renames(tmp_path: Path) -> None:
    """spec: docs/plans/plan-format.md#Г6 — механическая миграция старого
    жанра переименовывает раздел, но не трогает ISO-дату: check её назовёт."""
    consumer = tmp_path / "consumer"
    _write_consumer(consumer, {"dated-old.md": DATED_OLD})
    assert _run("build", consumer).returncode == 0
    migrated = _run("migrate", consumer)
    assert migrated.returncode == 0, migrated.stderr
    assert "изменено 1, оставлено ручных 1" in migrated.stdout, migrated.stdout
    assert "ISO-дата в теле" in migrated.stdout, migrated.stdout
    text = (consumer / "docs" / "plans" / "dated-old.md").read_text("utf-8")
    assert "## Критерии готовности" in text
    assert "2026-12-15" in text
    check = _run("check", consumer)
    assert check.returncode == 1, check.stdout + check.stderr
    assert "ISO-дата в теле: 2026-12-15" in check.stdout, check.stdout


def test_build_without_go_fails_with_named_reason(tmp_path: Path) -> None:
    """spec: docs/plans/plan-format.md#Г6 — без Go шаг build отказывает
    названной причиной, а не skip и не сырым unbound variable."""
    consumer = tmp_path / "consumer"
    _write_consumer(consumer, {"zeta.md": OLD_CLOSED})
    empty = tmp_path / "empty-path"
    empty.mkdir()
    bash = shutil.which("bash")
    assert bash is not None
    env = dict(os.environ, UPGRADE_PRODUCER=str(REPO), PATH=str(empty))
    result = subprocess.run(
        [bash, str(SCRIPT), "build", str(consumer)],
        capture_output=True, text=True, encoding="utf-8", env=env)
    assert result.returncode != 0, result.stdout + result.stderr
    assert "Go не найден в PATH" in result.stderr, result.stderr
    assert "unbound variable" not in result.stderr, result.stderr


def test_build_without_producer_fails_with_named_reason(tmp_path: Path) -> None:
    """spec: docs/plans/plan-format.md#Г6 — шаг build не падает сырым
    unbound variable без UPGRADE_PRODUCER."""
    consumer = tmp_path / "consumer"
    _write_consumer(consumer, {"zeta.md": OLD_CLOSED})
    bash = shutil.which("bash")
    assert bash is not None
    env = dict(os.environ)
    env.pop("UPGRADE_PRODUCER", None)
    result = subprocess.run(
        [bash, str(SCRIPT), "build", str(consumer)],
        capture_output=True, text=True, encoding="utf-8", env=env)
    assert result.returncode != 0, result.stdout + result.stderr
    assert "не задан UPGRADE_PRODUCER" in result.stderr, result.stderr
    assert "unbound variable" not in result.stderr, result.stderr
