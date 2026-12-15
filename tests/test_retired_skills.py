"""Вывод проз перехода: бандл `migrate` и два runbook'а (юнит upgrade-engine, Т08).

Три перехода прежних версий исполняет движок обновления пакетами; второго
входа в процедуру нет. Эти проверки сторожат вывод: бандла `migrate` нет и
имя стоит в `RETIRED_SKILLS` установщика, оба runbook'а помечены
«Заменено.» и `status: deprecated`, живой runbook обновления их заменяет
(`supersedes`), мёртвых ссылок на снятый бандл нет, индексы согласованы.

Гвард умеет падать: мутационная проба возвращает бандл, имя в составе и
статус `active` — каждая поломка обязана покраснеть.

spec: docs/plans/upgrade-engine.md#Г7 — вывод проз: бандл в
      RETIRED_SKILLS, runbook'и помечены выводом, мёртвые ссылки сняты,
      индексы согласованы
invariant: docs/decisions/ontoship-core.md#одно правило качества — вывод
      носителя снимает его тесты тем же изменением
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
INSTALL = Path("scripts/install.sh")
SKILLS_INDEX = Path("skills/README.md")
OPS_INDEX = Path("docs/ops/README.md")
UPGRADE = Path("docs/ops/upgrade.md")
RETIRED = ("migrate",)
RUNBOOKS = {
    "docs/ops/migration-dry-contract.md": "kb-dry-contract",
    "docs/ops/registry-migration.md": "roles-layout",
}
LIVE_DIRS = ("docs", "skills", "scripts", "tests", "plugins", "upgrade")
LIVE_FILES = ("AGENTS.md", "README.md")


def _array(source: str, name: str) -> list[str]:
    """The words of one `readonly <name>=(...)` array; empty when absent."""
    match = re.search(rf"^readonly {name}=\(([^)]*)\)", source, re.MULTILINE)
    return match.group(1).split() if match else []


def _usage_listing(source: str) -> list[str]:
    """The bundle names of the usage block: the wrapped line after the colon."""
    match = re.search(
        r"symlink the skill bundles to this repository:\n((?: +[a-z0-9, .-]+\n)+)",
        source)
    if not match:
        return []
    return re.findall(r"[a-z0-9][a-z0-9-]*",
                      match.group(1).replace("\n", " "))


def _frontmatter(text: str) -> dict[str, str]:
    assert text.startswith("---\n"), "frontmatter is missing"
    end = text.find("\n---", 4)
    assert end > 0, "frontmatter is not closed"
    fields: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if not line.strip() or line.startswith((" ", "-")):
            continue
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    return fields


def _live_files(root: Path) -> list[Path]:
    files = [root / name for name in LIVE_FILES]
    for folder in LIVE_DIRS:
        base = root / folder
        if base.is_dir():
            files.extend(p for p in base.rglob("*") if p.is_file())
    return [p for p in files if p.is_file()]


def _retire_errors(root: Path) -> list[str]:
    """Every violated retirement rule; empty — the prose is withdrawn."""
    errors: list[str] = []
    for name in RETIRED:
        if (root / "skills" / name).exists():
            errors.append(f"бандл skills/{name} ещё в дереве")
    install = root / INSTALL
    if not install.is_file():
        return errors + ["scripts/install.sh отсутствует"]
    source = install.read_text("utf-8")
    shipped = _array(source, "SKILLS")
    retired = _array(source, "RETIRED_SKILLS")
    for name in RETIRED:
        if name in shipped:
            errors.append(f"install.sh всё ещё поставляет {name}")
        if name not in retired:
            errors.append(f"install.sh не называет {name} в RETIRED_SKILLS")
        if name in _usage_listing(source):
            errors.append(f"usage установщика всё ещё называет {name}")
        row = re.compile(rf"^- \[{re.escape(name)}/\]", re.MULTILINE)
        index = root / SKILLS_INDEX
        if index.is_file() and row.search(index.read_text("utf-8")):
            errors.append(f"skills/README.md всё ещё держит строку {name}")

    ops = (root / OPS_INDEX).read_text("utf-8") if (root / OPS_INDEX).is_file() else ""
    upgrade = (root / UPGRADE).read_text("utf-8") if (root / UPGRADE).is_file() else ""
    supersedes = re.search(r"^\s*supersedes:\s*\[([^]]*)\]",
                          upgrade, re.MULTILINE)
    supersedes = supersedes.group(1) if supersedes else ""
    for rel, package in RUNBOOKS.items():
        path = root / rel
        if not path.is_file():
            errors.append(f"{rel}: runbook исчез — история не удаляется")
            continue
        text = path.read_text("utf-8")
        head = _frontmatter(text) if text.startswith("---\n") else {}
        if head.get("status") != "deprecated":
            errors.append(f"{rel}: status {head.get('status')!r}, ожидался deprecated")
        note = f"[`{package}`](../../upgrade/packages/{package}/manifest.yaml)"
        if "**Заменено.**" not in text or note not in text:
            errors.append(f"{rel}: нет пометки вывода на пакет {package}")
        name = Path(rel).name
        if name not in ops:
            errors.append(f"{OPS_INDEX}: строка {name} пропала")
        if name not in supersedes:
            errors.append(f"{UPGRADE}: supersedes не называет {name}")
        if "skills/migrate" in text:
            errors.append(f"{rel}: мёртвая ссылка на skills/migrate")

    for path in _live_files(root):
        rel = path.relative_to(root).as_posix()
        if rel.startswith(("tickets/", ".agents/", ".git/")):
            continue
        if "__pycache__" in rel or path.suffix in (".pyc", ".db"):
            continue
        if rel.startswith("tests/") and path.name == "test_retired_skills.py":
            continue
        if rel.startswith("upgrade/probe/tree/"):
            continue
        if "skills/migrate" in path.read_text("utf-8", errors="replace"):
            errors.append(f"{rel}: мёртвая ссылка на skills/migrate")
    return errors


def test_retired_migrate_bundle_is_gone() -> None:
    """К8.4: файла бандла `migrate` нет, имя есть в `RETIRED_SKILLS`; оба
    runbook'а выведены, живой runbook их заменяет, мёртвых ссылок нет."""
    assert _retire_errors(REPO) == [], "\n".join(_retire_errors(REPO))


def test_retirement_guard_can_fail(tmp_path: Path) -> None:
    """Мутационная проба: возвращённый бандл, имя в составе, `status:
    active` и снятый `supersedes` краснеют — гвард видит поломку, а не
    пустой корпус."""
    def carriers(mutate) -> Path:
        root = tmp_path / "root"
        for rel in (INSTALL, SKILLS_INDEX, OPS_INDEX, UPGRADE, *RUNBOOKS):
            dest = root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text((REPO / rel).read_text("utf-8"), "utf-8")
        (root / "skills").mkdir(exist_ok=True)
        mutate(root)
        return root

    def restore_bundle(root: Path) -> None:
        (root / "skills" / "migrate").mkdir()
        (root / "skills" / "migrate" / "SKILL.md").write_text("# old\n", "utf-8")

    assert any("skills/migrate" in error
               for error in _retire_errors(carriers(restore_bundle)))

    def ship_again(root: Path) -> None:
        path = root / INSTALL
        path.write_text(path.read_text("utf-8").replace(
            "readonly SKILLS=(kb-search", "readonly SKILLS=(migrate kb-search"),
            "utf-8")

    assert any("поставляет migrate" in error
               for error in _retire_errors(carriers(ship_again)))

    def resurrect_runbook(root: Path) -> None:
        path = root / "docs/ops/migration-dry-contract.md"
        path.write_text(path.read_text("utf-8").replace(
            "status: deprecated", "status: active"), "utf-8")

    assert any("ожидался deprecated" in error
               for error in _retire_errors(carriers(resurrect_runbook)))

    def drop_supersedes(root: Path) -> None:
        path = root / UPGRADE
        path.write_text(path.read_text("utf-8").replace(
            "  supersedes: [migration-dry-contract.md, registry-migration.md]\n",
            ""), "utf-8")

    assert any("supersedes" in error
               for error in _retire_errors(carriers(drop_supersedes)))
