"""The kb-dry-contract package: manifest, genre scan and the skip verdict.

The package brings the closed specs of a consumer to the dry-contract genre:
Г-ID 1:1, `spec:` addresses on plan items, the chronicle out of the text. The
manifest declares the work, its verification step and the skip policy; the
script is the machine part — the genre rules the brief cannot re-check by
reading prose. The probe run of the whole chain lives in the engine suite
(``upgrade/engine/drycontract_test.go``) and in the ticket evidence.

spec: docs/plans/upgrade-engine.md#Г7 — пакет kb-dry-contract: жанр спеки,
      адреса, вычистка, skip; шаги с expect и evidence; verify --package
"""
from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
ENGINE = REPO / "upgrade" / "engine"
PACKAGE = REPO / "upgrade" / "packages" / "kb-dry-contract"
SCRIPT = PACKAGE / "apply.sh"
MANIFEST = PACKAGE / "manifest.yaml"

OLD_SPEC = """\
---
node_type: plan
title: unit — старый жанр
status: active
unit: done
updated: 2026-11-02
---

# unit — старый жанр

## Цель

Показать старый жанр.

## Готово

- **Переход сделан.** Файл снят.
- **Доказательство.** Лог в тикете.

## Хроника

**12.10.2026.** Начали.

**20.10.2026.** Инцидент.
"""

DRY_SPEC = """\
---
node_type: plan
title: unit — старый жанр
status: active
unit: done
updated: 2026-12-15
---

# unit — старый жанр

## Цель

Показать старый жанр.

## Готово

- **Г1 — Переход сделан.** Файл снят.
- **Г2 — Доказательство.** Лог в тикете.
"""

OLD_TEST = '''\
"""Проверка перехода.

{marker}: docs/plans/unit.md#готово — адрес на секцию
"""


def test_transition():
    assert True
'''

DRY_TEST = '''\
"""Проверка перехода.

{marker}: docs/plans/unit.md#Г1 — адрес на пункт
"""


def test_transition():
    assert True
'''

OPEN_SPEC = """\
---
node_type: plan
title: open — открытый юнит
status: active
unit: open
updated: 2026-11-20
---

# open — открытый юнит

## Цель

Открытый юнит переход не трогает.

## Готово

- **Без ID.** Пункт открытой спеки не считается.
"""


def _consumer(tmp_path: Path) -> Path:
    """A project with one closed old-genre spec and one open spec."""
    root = tmp_path / "consumer"
    (root / "docs" / "plans").mkdir(parents=True)
    (root / "tests").mkdir()
    (root / "docs" / "plans" / "unit.md").write_text(OLD_SPEC, "utf-8")
    (root / "docs" / "plans" / "open.md").write_text(OPEN_SPEC, "utf-8")
    (root / "docs" / "plans" / "README.md").write_text(
        "# планы\n\n- [unit.md](unit.md)\n- [open.md](open.md)\n", "utf-8")
    _write_test(root / "tests" / "test_unit.py", OLD_TEST)
    return root


def _write_test(path: Path, body: str) -> None:
    """Write a fixture test; the marker word is filled here, so the module
    itself carries no line-start `spec:` marker the project guard would
    read as its own."""
    path.write_text(body.replace("{marker}", "spec"), "utf-8")


def _run(action: str, consumer: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["bash", str(SCRIPT), action, str(consumer)],
                          capture_output=True, text=True, encoding="utf-8")


@pytest.fixture(scope="session")
def binary(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The engine binary; no Go toolchain is a named skip."""
    if shutil.which("go") is None:
        pytest.skip("go-toolchain: go отсутствует в PATH, бинарь не собран")
    target = tmp_path_factory.mktemp("upgrade-bin") / "upgrade"
    subprocess.run(["go", "build", "-o", str(target), "."], cwd=ENGINE,
                   check=True, capture_output=True)
    return target


def test_verify_package_is_green_and_manifest_declares_the_work(
        binary: Path) -> None:
    """К8.1: `verify --package` зелёный; манифест объявляет жанр спеки,
    адреса, вычистку и skip, шаги несут ожидание и доказательство."""
    result = subprocess.run([str(binary), "verify", "--package",
                             "kb-dry-contract"], cwd=REPO,
                            capture_output=True, text=True, encoding="utf-8")
    assert result.returncode == 0, result.stderr
    assert "verify: ok" in result.stdout

    text = MANIFEST.read_text("utf-8")
    assert "on_inapplicable: skip" in text
    assert re.search(r"applies_when:\n\s+- .*apply\.sh\" scan", text), text
    assert re.findall(r"^  - type: (\w+)", text, re.MULTILINE) == [
        "run", "agent", "check"], text
    assert "Г-ID" in text and "#Г<n>" in text, text
    assert "хроника" in text.lower(), text
    steps = text.split("  - type: ")[1:]
    for step in steps:
        assert "expect:" in step and "evidence:" in step, step


def test_scan_names_the_old_genre_and_passes_the_converted_tree(
        tmp_path: Path) -> None:
    """К8.1: скан называет оба класса находок на старом жанре и молчит на
    приведённом; открытая спека в счёт не идёт."""
    consumer = _consumer(tmp_path)
    corpus = _run("corpus", consumer)
    assert corpus.returncode == 0, corpus.stderr
    for want in ("пункт «Готово» без Г-ID", "#готово", "## Хроника",
                 "корпус: закрытых спек 1"):
        assert want in corpus.stdout, corpus.stdout
    assert "open.md" not in corpus.stdout, "открытая спека попала в корпус"

    scan = _run("scan", consumer)
    assert scan.returncode == 1, scan.stdout + scan.stderr
    assert "без Г-ID" in scan.stderr

    (consumer / "docs" / "plans" / "unit.md").write_text(DRY_SPEC, "utf-8")
    _write_test(consumer / "tests" / "test_unit.py", DRY_TEST)
    clean = _run("scan", consumer)
    assert clean.returncode == 0, clean.stderr

    report = _run("corpus", consumer)
    assert "приводить нечего" in report.stdout, report.stdout


def test_scan_refuses_an_address_to_a_missing_item(tmp_path: Path) -> None:
    """Адрес — пункт «Готово» своей спеки: `#Г2` без такого пункта и
    адрес на отсутствующий план — находки, а не тихий ноль."""
    consumer = _consumer(tmp_path)
    (consumer / "docs" / "plans" / "unit.md").write_text(DRY_SPEC, "utf-8")
    _write_test(consumer / "tests" / "test_unit.py",
                DRY_TEST.replace("#Г1", "#Г9"))
    scan = _run("scan", consumer)
    assert scan.returncode == 1, scan.stdout + scan.stderr
    assert "адрес #Г9 не найден" in scan.stderr, scan.stderr

    _write_test(consumer / "tests" / "test_unit.py",
                DRY_TEST.replace("unit.md", "gone.md"))
    scan = _run("scan", consumer)
    assert scan.returncode == 1, scan.stdout + scan.stderr
    assert "отсутствующий план" in scan.stderr, scan.stderr


def test_superseded_spec_gets_ids_but_keeps_its_text(tmp_path: Path) -> None:
    """Вытесненная спека (`> **Заменено.**`) получает Г-ID, но текст не
    переписывается: даты и хроника нормой не считаются, а пункт без ID —
    считается."""
    consumer = _consumer(tmp_path)
    note = "> **Заменено.** Другой контракт.\n"
    old = CHRONICLE_SPEC.replace("# unit — старый жанр\n",
                                 "# unit — старый жанр\n\n" + note, 1)
    (consumer / "docs" / "plans" / "unit.md").write_text(old, "utf-8")
    _write_test(consumer / "tests" / "test_unit.py", DRY_TEST)
    scan = _run("scan", consumer)
    assert scan.returncode == 1, scan.stdout + scan.stderr
    assert "без Г-ID" in scan.stderr, scan.stderr
    assert "дата в теле" not in scan.stderr, scan.stderr
    assert "процессное состояние" not in scan.stderr, scan.stderr
    assert "раздел вне жанра" not in scan.stderr, scan.stderr

    dry = DRY_SPEC.replace("# unit — старый жанр\n",
                           "# unit — старый жанр\n\n" + note, 1)
    (consumer / "docs" / "plans" / "unit.md").write_text(dry, "utf-8")
    assert _run("scan", consumer).returncode == 0


CHRONICLE_SPEC = OLD_SPEC.replace(
    "- **Переход сделан.** Файл снят.",
    "- **Переход сделан.** Гейт пройден, файл снят.").replace(
    "**12.10.2026.** Начали.", "**2026-10-12.** Начали.").replace(
    "## Хроника\n",
    "## Ревизия\n\nПравка формулировки.\n\n## Тикеты\n\n- 01.\n\n## Хроника\n",
    1)


def test_scan_names_chronicle_process_state_and_dates(tmp_path: Path) -> None:
    """Процессное состояние, ISO-дата и разделы хроники — находки; `Ревизия`
    и `Тикеты` называются один раз (хроника), а не вторым «разделом вне
    жанра»."""
    consumer = _consumer(tmp_path)
    (consumer / "docs" / "plans" / "unit.md").write_text(CHRONICLE_SPEC, "utf-8")
    scan = _run("scan", consumer)
    assert scan.returncode == 1, scan.stdout + scan.stderr
    assert "процессное состояние" in scan.stderr, scan.stderr
    assert "дата в теле" in scan.stderr, scan.stderr
    assert "раздел хроники: Ревизия/Тикеты — 2" in scan.stderr, scan.stderr
    assert "## Хроника" in scan.stderr, scan.stderr
    assert "## Ревизия" not in scan.stderr, "хроника названа дважды"


def test_scan_accepts_an_address_with_trailing_punctuation(tmp_path: Path) -> None:
    """`#Г1.` в конце адреса — тот же адрес: хвостовая пунктуация не
    превращает его в находку."""
    consumer = _consumer(tmp_path)
    (consumer / "docs" / "plans" / "unit.md").write_text(DRY_SPEC, "utf-8")
    _write_test(consumer / "tests" / "test_unit.py",
                DRY_TEST.replace("#Г1 —", "#Г1."))
    scan = _run("scan", consumer)
    assert scan.returncode == 0, scan.stderr


def test_scan_skips_symlinked_skill_alias_and_node_modules(
        tmp_path: Path) -> None:
    """Чужие копии и каталоги зависимостей не живой корпус: симлинк
    `.claude/skills -> .agents/skills` и `node_modules` с адресами на планы
    не делают скан красным."""
    consumer = _consumer(tmp_path)
    (consumer / "docs" / "plans" / "unit.md").write_text(DRY_SPEC, "utf-8")
    _write_test(consumer / "tests" / "test_unit.py", DRY_TEST)
    target = consumer / ".agents" / "skills" / "alias"
    target.mkdir(parents=True)
    (target / "check.py").write_text("spec: docs/plans/gone.md#Г1\n", "utf-8")
    (consumer / ".claude").mkdir()
    (consumer / ".claude" / "skills").symlink_to(
        "../.agents/skills", target_is_directory=True)
    (consumer / "node_modules").mkdir()
    (consumer / "node_modules" / "check.py").write_text(
        "spec: docs/plans/gone.md#Г1\n", "utf-8")

    scan = _run("scan", consumer)
    assert scan.returncode == 0, scan.stderr
