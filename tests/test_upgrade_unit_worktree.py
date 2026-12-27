"""Пакет перехода unit-worktree и запись MAJOR в реестр версий (тикет 04).

Пакет останавливает обновление потребителя при поле `unit: open` во
frontmatter спек `docs/plans/*.md`. Закрытые спеки и старые спеки без поля
`unit:` переход не блокируют. Пакет не правит файлы потребителя, не читает
живой файл раскладок и не ставит теги.

spec: docs/plans/unit-worktree.md#Г7 — пакет migrate с шагом check,
      запись MAJOR с пакетом unit-worktree и пустым ONTOSHIP_TICKET на
      шаге post-merge
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PACKAGE = REPO / "upgrade" / "packages" / "unit-worktree"
SCRIPT = PACKAGE / "apply.sh"
MANIFEST = PACKAGE / "manifest.yaml"
README = PACKAGE / "README.md"
LEDGER = REPO / "upgrade" / "ledger.yaml"
APPROVAL = REPO / "tickets" / "unit-worktree" / "04-evidence" / "version-approval.json"
ENGINE = REPO / "upgrade" / "engine"
SEMVER_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
MAJOR_RE = re.compile(r"^v(\d+)\.0\.0$")

OPEN_SPEC = (
    "---\r\n"
    "node_type: plan\r\n"
    "title: active — открытый юнит\r\n"
    "unit: open\r\n"
    "---\r\n"
    "\r\n"
    "# active\r\n"
)
DONE_QUOTED_SPEC = """\
---
node_type: plan
title: done — закрытый юнит
unit: done
---

# done

Цитата из прежней версии метода:

unit: open
"""
CANCELLED_SPEC = """\
---
node_type: plan
title: cancelled — отменённый юнит
unit: cancelled
---

# cancelled
"""
OLD_SPEC = """\
---
node_type: plan
title: old — старая спека
status: active
---

# old
"""


def _cache_dir() -> Path:
    root = Path.home() / ".cache"
    root.mkdir(parents=True, exist_ok=True)
    return root


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] == '"':
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value[1:-1]
    if len(value) >= 2 and value[0] == value[-1] == "'":
        return value[1:-1].replace("''", "'")
    return value


def _parse_scalar(value: str):
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [_unquote(part.strip()) for part in inner.split(",")]
    return _unquote(value)


def _parse_flat(text: str, list_key: str) -> dict:
    """Разобрать плоскую схему реестра или манифеста без PyYAML.

    Верхние ключи — скаляры, а ключ `list_key` — список отображений с
    полями-скалярами или встроенными списками.
    """
    data: dict = {}
    records: list | None = None
    current: dict | None = None
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith("  - "):
            assert records is not None, f"элемент до {list_key}: {line!r}"
            current = {}
            records.append(current)
            key, value = line[4:].split(":", 1)
            current[key.strip()] = _parse_scalar(value)
        elif line.startswith("    ") and current is not None:
            key, value = line[4:].split(":", 1)
            current[key.strip()] = _parse_scalar(value)
        else:
            assert not line.startswith(" "), f"неожиданный отступ: {line!r}"
            key, value = line.split(":", 1)
            key = key.strip()
            if key == list_key and not value.strip():
                records = []
                data[key] = records
            else:
                data[key] = _parse_scalar(value) if value.strip() else ""
                if key == list_key:
                    records = None
            current = None
    return data


def _git(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        ["git", "-C", str(REPO), *args],
        capture_output=True, text=True, encoding="utf-8")
    if check and proc.returncode != 0:
        raise AssertionError(
            f"git {' '.join(args)}: код {proc.returncode}\n"
            f"{proc.stdout}\n{proc.stderr}")
    return proc


def _snapshot(root: Path) -> dict[str, str]:
    return {
        str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(root.rglob("*")) if path.is_file()
    }


def _write_plan(root: Path, name: str, text: str) -> None:
    plans = root / "docs" / "plans"
    plans.mkdir(parents=True, exist_ok=True)
    (plans / name).write_text(text, encoding="utf-8")


def _run_script(consumer: Path, *, home: Path | None = None,
                umask: int | None = None) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["UPGRADE_PRODUCER"] = str(REPO)
    env["UPGRADE_CONSUMER"] = str(consumer)
    if home is not None:
        env["HOME"] = str(home)
    if umask is None:
        command = ["bash", str(SCRIPT), "check", str(consumer)]
    else:
        command = [
            "bash", "-c", f'umask {umask:03o}; exec "$@"', "_",
            "bash", str(SCRIPT), "check", str(consumer),
        ]
    return subprocess.run(
        command, capture_output=True, text=True, encoding="utf-8", env=env)


def _assert_stop(result: subprocess.CompletedProcess[str]) -> None:
    output = result.stdout + result.stderr
    assert result.returncode == 1, output
    assert "active.md" in result.stdout, output
    assert "закройте" in output and "отмените" in output, output
    assert "открытый юнит" in output, output
    for name in ("done-quoted.md", "old.md"):
        assert name not in output, output


def test_unit_worktree_package_gate_contract() -> None:
    """spec: docs/plans/unit-worktree.md#Г7 — шаг check останавливает
    обновление при `unit: open` во frontmatter, печатает путь спеки и
    причину, не меняет файлы потребителя; без открытого юнита (закрытые
    спеки, отменённый юнит, старая спека без поля `unit:`) выходит с кодом
    0; цитата в теле закрытой спеки не ловится; живые раскладки не
    читаются, теги не ставятся."""
    assert SCRIPT.is_file(), f"пакет unit-worktree отсутствует: нет скрипта {SCRIPT}"
    assert stat.S_IMODE(SCRIPT.stat().st_mode) & 0o111 == 0o111, (
        f"скрипт пакета не исполняемый: {SCRIPT}")
    assert "layouts" not in SCRIPT.read_text("utf-8").lower(), (
        "скрипт пакета упоминает живой файл раскладок")
    tags_before = _git("tag", "--list").stdout

    with tempfile.TemporaryDirectory(
            prefix="unit-worktree-gate-", dir=_cache_dir()) as raw:
        temp = Path(raw)
        home = temp / "empty-home"
        home.mkdir()
        assert list(home.iterdir()) == []

        open_consumer = temp / "consumer-open"
        _write_plan(open_consumer, "active.md", OPEN_SPEC)
        _write_plan(open_consumer, "done-quoted.md", DONE_QUOTED_SPEC)
        _write_plan(open_consumer, "old.md", OLD_SPEC)
        before = _snapshot(open_consumer)

        result = _run_script(open_consumer, home=home)
        _assert_stop(result)
        assert _snapshot(open_consumer) == before

        for umask in (0o077, 0o022):
            result = _run_script(open_consumer, home=home, umask=umask)
            _assert_stop(result)
            assert _snapshot(open_consumer) == before, (
                f"файлы потребителя изменились при umask {umask:03o}")
        assert list(home.iterdir()) == [], (
            "проверка создала файлы в пустом HOME")

        missing = subprocess.run(
            ["bash", str(SCRIPT), "check"], capture_output=True, text=True,
            encoding="utf-8", env=dict(os.environ, HOME=str(home)))
        assert missing.returncode == 2, missing.stdout + missing.stderr
        not_dir = subprocess.run(
            ["bash", str(SCRIPT), "check", str(temp / "missing")],
            capture_output=True, text=True, encoding="utf-8",
            env=dict(os.environ, HOME=str(home)))
        assert not_dir.returncode == 2, not_dir.stdout + not_dir.stderr

        closed_consumer = temp / "consumer-closed"
        _write_plan(closed_consumer, "done-quoted.md", DONE_QUOTED_SPEC)
        _write_plan(closed_consumer, "cancelled.md", CANCELLED_SPEC)
        _write_plan(closed_consumer, "old.md", OLD_SPEC)
        closed_before = _snapshot(closed_consumer)
        result = _run_script(closed_consumer, home=home, umask=0o022)
        output = result.stdout + result.stderr
        assert result.returncode == 0, output
        for name in ("done-quoted.md", "cancelled.md", "old.md"):
            assert name not in output, output
        assert _snapshot(closed_consumer) == closed_before
        assert list(home.iterdir()) == []

    assert _git("tag", "--list").stdout == tags_before, "теги репо изменились"


def test_unit_worktree_package_manifest_and_text() -> None:
    """spec: docs/plans/unit-worktree.md#Г7 — манифест unit-worktree
    проходит валидатор движка обновлений: kind migrate, один шаг check с
    expect и evidence, файл evidence существует; скрипт исполняемый,
    текст пакета называет закрытие/отмену открытого `unit: open` до
    обновления и пустой `ONTOSHIP_TICKET` на `post-merge`; вывод скрипта
    содержит строку expect."""
    assert MANIFEST.is_file(), f"пакет unit-worktree отсутствует: нет манифеста {MANIFEST}"
    assert SCRIPT.is_file(), f"пакет unit-worktree отсутствует: нет скрипта {SCRIPT}"
    assert README.is_file(), f"пакет unit-worktree отсутствует: нет описания {README}"

    manifest = _parse_flat(MANIFEST.read_text("utf-8"), "steps")
    assert manifest.get("id") == "unit-worktree", manifest
    assert manifest.get("kind") == "migrate", manifest
    assert manifest.get("applies_when") == [], manifest
    assert manifest.get("on_inapplicable") == "stop", manifest
    assert "to" not in manifest, manifest
    steps = manifest.get("steps")
    assert isinstance(steps, list) and len(steps) == 1, steps
    step = steps[0]
    assert step.get("type") == "check", step
    check = step.get("check", "")
    expect = step.get("expect", "")
    evidence = step.get("evidence", "")
    for name, value in (("check", check), ("expect", expect),
                        ("evidence", evidence)):
        assert isinstance(value, str) and value.strip(), (name, value)
    assert "upgrade/packages/unit-worktree/apply.sh" in check, check
    assert 'check "$UPGRADE_CONSUMER"' in check, check
    assert (REPO / evidence).is_file(), f"evidence не найден: {evidence}"

    mode = stat.S_IMODE(SCRIPT.stat().st_mode)
    assert mode == 0o755, f"права apply.sh: {mode:03o}, ожидалось 755"
    tracked = _git(
        "ls-files", "-s", "--",
        "upgrade/packages/unit-worktree/apply.sh").stdout.strip()
    if tracked:
        assert tracked.startswith("100755 "), tracked

    raw_text = README.read_text("utf-8") + "\n" + MANIFEST.read_text("utf-8")
    text = " ".join(raw_text.split())
    lower = text.lower()
    assert "unit: open" in text, text
    assert "unit: done" in text, text
    assert "unit: cancelled" in text, text
    assert "закры" in lower and "отмен" in lower, text
    assert "ONTOSHIP_TICKET" in text, text
    assert "post-merge" in lower, text
    assert '""' in text, text
    assert "один раз" in lower, text
    assert "общего слияни" in lower, text
    assert "не правит" in lower, text

    with tempfile.TemporaryDirectory(
            prefix="unit-worktree-manifest-", dir=_cache_dir()) as raw:
        temp = Path(raw)
        consumer = temp / "consumer"
        _write_plan(consumer, "done.md", DONE_QUOTED_SPEC)
        home = temp / "empty-home"
        home.mkdir()
        env = dict(
            os.environ, UPGRADE_PRODUCER=str(REPO),
            UPGRADE_CONSUMER=str(consumer), HOME=str(home))
        result = subprocess.run(
            ["bash", "-c", check], cwd=consumer, env=env,
            capture_output=True, text=True, encoding="utf-8")
        assert result.returncode == 0, (result.stdout, result.stderr)
        assert expect in result.stdout, (expect, result.stdout)

        go = shutil.which("go")
        assert go is not None, "go отсутствует в PATH: движок не собран"
        tmpdir = temp / "tmp"
        gocache = temp / "gocache"
        gohome = temp / "go-home"
        for path in (tmpdir, gocache, gohome):
            path.mkdir()
        build_env = dict(
            os.environ, TMPDIR=str(tmpdir), GOTMPDIR=str(tmpdir),
            GOCACHE=str(gocache), HOME=str(gohome), GOWORK="off",
            GOFLAGS="-mod=vendor", GOPROXY="off", GOTOOLCHAIN="local")
        binary = temp / "upgrade"
        build = subprocess.run(
            [go, "build", "-o", str(binary), "."], cwd=ENGINE,
            env=build_env, capture_output=True, text=True, encoding="utf-8")
        assert build.returncode == 0, (build.stdout, build.stderr)
        verify = subprocess.run(
            [str(binary), "verify", "--package", "unit-worktree"],
            cwd=REPO, capture_output=True, text=True, encoding="utf-8")
        assert verify.returncode == 0, (verify.stdout, verify.stderr)
        assert "verify: ok" in verify.stdout, verify.stdout
        binary.unlink()
        assert not binary.exists(), "временный бинарь движка не удалён"


def test_ledger_major_entry_for_unit_worktree() -> None:
    """spec: docs/plans/unit-worktree.md#Г7 — реестр версий содержит ровно
    одну запись MAJOR с пакетом unit-worktree; версия равна следующему
    MAJOR от последнего тега и подтверждена оператором; reason называет
    пустой ONTOSHIP_TICKET на post-merge, остановку на unit: open, общий
    worktree и ветку юнита, статус готовности до общего слияния, одно
    общее слияние в main и отсутствие переписи тикетов; прежние записи
    не изменены; коммит записи меняет только реестр и идёт после коммита
    пакета и тестов."""
    ledger = _parse_flat(LEDGER.read_text("utf-8"), "versions")
    versions = ledger.get("versions")
    assert isinstance(versions, list), versions
    all_packages = [name for record in versions
                    for name in record.get("packages", [])]
    own = [record for record in versions
           if "unit-worktree" in record.get("packages", [])]
    assert len(own) == 1, (
        f"в реестре нет ровно одной записи с пакетом unit-worktree: "
        f"{all_packages}")
    assert all_packages.count("unit-worktree") == 1, all_packages
    record = own[0]
    assert record.get("packages") == ["unit-worktree"], record
    version = record.get("version")
    tag = record.get("tag")
    assert isinstance(version, str) and MAJOR_RE.fullmatch(version), version
    assert tag == version, (tag, version)

    assert APPROVAL.is_file(), (
        f"нет подтверждения номера оператором: {APPROVAL}")
    try:
        approval = json.loads(APPROVAL.read_text("utf-8"))
    except json.JSONDecodeError as error:
        raise AssertionError(
            f"файл подтверждения не JSON: {APPROVAL}: {error}") from error
    assert approval.get("operator_confirmed") is True, approval
    assert approval.get("version") == version, (approval, version)

    tags = [line.strip() for line in
            _git("tag", "--list", "v*").stdout.splitlines() if line.strip()]
    semver_tags = {
        name: tuple(int(part) for part in match.groups())
        for name in tags if (match := SEMVER_RE.fullmatch(name))
    }
    assert semver_tags, "нет тегов v* для расчёта следующего MAJOR"
    max_major = max(parts[0] for parts in semver_tags.values())
    expected = f"v{max_major + 1}.0.0"
    assert version == expected, (version, expected, sorted(semver_tags))
    assert tag not in tags, f"тег новой версии уже стоит: {tag}"

    reason = record.get("reason")
    assert isinstance(reason, str) and reason.strip(), reason
    lower = reason.lower()
    assert "ONTOSHIP_TICKET" in reason, reason
    assert "post-merge" in lower, reason
    assert "пуст" in lower, reason
    assert "unit: open" in reason, reason
    assert "закры" in lower or "отмен" in lower, reason
    assert "обновлен" in lower, reason
    assert "worktree" in lower, reason
    assert "ветк" in lower, reason
    assert "статус" in lower and "готов" in lower, reason
    assert "одн" in lower, reason
    assert "main" in lower, reason
    assert "слияни" in lower, reason
    assert "тикет" in lower and "перепис" in lower, reason

    ledger_commit = _git(
        "log", "-1", "--format=%H", "--", "upgrade/ledger.yaml").stdout.strip()
    assert ledger_commit, "нет коммита записи реестра"
    changed = [line.strip() for line in
               _git("show", "--name-only", "--format=",
                    ledger_commit).stdout.splitlines() if line.strip()]
    assert changed == ["upgrade/ledger.yaml"], (
        f"коммит записи меняет не только реестр: {changed}")
    skills_changed = _git(
        "diff-tree", "--no-commit-id", "--name-only", "-r",
        ledger_commit, "--", "skills/").stdout.strip()
    assert skills_changed == "", (
        f"коммит записи меняет skills: {skills_changed}")
    parent = f"{ledger_commit}^"
    for path in ("upgrade/packages/unit-worktree/manifest.yaml",
                 "upgrade/packages/unit-worktree/apply.sh",
                 "tests/test_upgrade_unit_worktree.py"):
        check = _git("cat-file", "-e", f"{parent}:{path}", check=False)
        assert check.returncode == 0, (
            f"в родителе коммита записи нет {path}")

    before_text = _git("show", f"{parent}:upgrade/ledger.yaml").stdout
    after_text = _git("show", f"{ledger_commit}:upgrade/ledger.yaml").stdout
    before = _parse_flat(before_text, "versions")
    after = _parse_flat(after_text, "versions")
    before_versions = before.get("versions")
    after_versions = after.get("versions")
    assert isinstance(before_versions, list), before
    assert isinstance(after_versions, list), after
    assert after_versions[:len(before_versions)] == before_versions, (
        "прежние записи реестра изменились")
    assert len(after_versions) == len(before_versions) + 1, (
        f"добавлено записей: {len(after_versions) - len(before_versions)}")
    assert after_versions[-1] == record, (after_versions[-1], record)
    before_top = {key: value for key, value in before.items()
                  if key != "versions"}
    after_top = {key: value for key, value in after.items()
                 if key != "versions"}
    assert after_top == before_top, (after_top, before_top)
