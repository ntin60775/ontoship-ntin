"""The version ledger `upgrade/ledger.yaml` (upgrade-engine ticket 01).

Schema `ontoship-ledger/1`: `base`, ordered records `version`, `tag`,
`packages`, `reason`; `version` is SemVer. The validator here is test-owned
on purpose: the Criterion is the fixture matrix, while the engine's
`verify --release` gate is a later ticket. The ledger is read with a small
parser because the project's pytest contour installs only pytest — no
PyYAML.

Red fixtures: broken record order, a hole (a tag not below `base` without a
record), empty `packages` without `reason`, an orphan package directory, a
package id in two records or twice in one record; the valid ledger is green.

spec: docs/plans/upgrade-engine.md#Г2 — реестр версий: схема, base, порядок
      записей, SemVer, дыра, reason, пакеты
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LEDGER = REPO / "upgrade" / "ledger.yaml"
PACKAGES = REPO / "upgrade" / "packages"
SEMVER_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
REQUIRED_FIELDS = ("version", "tag", "packages", "reason")


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _parse_scalar(value: str):
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [_unquote(part.strip()) for part in inner.split(",")]
    return _unquote(value)


def _parse_ledger(text: str) -> dict:
    """Parse the flat ledger shape: top-level scalar keys and a `versions`
    list of records whose fields are scalars or inline lists."""
    data: dict = {}
    records: list | None = None
    current: dict | None = None
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith("  - "):
            assert records is not None, f"record before versions: {line!r}"
            current = {}
            records.append(current)
            key, value = line[4:].split(":", 1)
            current[key.strip()] = _parse_scalar(value)
        elif line.startswith("    ") and current is not None:
            key, value = line[4:].split(":", 1)
            current[key.strip()] = _parse_scalar(value)
        else:
            assert not line.startswith(" "), f"unexpected indent: {line!r}"
            key, value = line.split(":", 1)
            key = key.strip()
            if key == "versions" and not value.strip():
                records = []
                data[key] = records
            else:
                data[key] = _parse_scalar(value) if value.strip() else ""
                if key == "versions":
                    records = None
            current = None
    return data


def _semver(value) -> tuple[int, int, int] | None:
    match = SEMVER_RE.fullmatch(value) if isinstance(value, str) else None
    return tuple(int(part) for part in match.groups()) if match else None


def validate_ledger(data: dict, packages_dir: Path, tags: list[str]) -> list[str]:
    """Return the ledger's violations as readable messages; empty — valid."""
    errors: list[str] = []
    if data.get("schema") != "ontoship-ledger/1":
        errors.append(f"схема: ожидалась ontoship-ledger/1, пришла "
                      f"{data.get('schema')!r}")
    base = _semver(data.get("base"))
    if base is None:
        errors.append(f"base: не SemVer: {data.get('base')!r}")
    versions = data.get("versions")
    if not isinstance(versions, list):
        errors.append("versions: нет списка записей")
        versions = []
    declared: set[str] = set()
    declared_by: dict[str, str] = {}
    recorded_tags: set[str] = set()
    previous: tuple[int, int, int] | None = None
    previous_version = None
    for record in versions:
        if not isinstance(record, dict):
            errors.append("запись: не отображение")
            continue
        version = record.get("version")
        for field in REQUIRED_FIELDS:
            if field not in record:
                errors.append(f"запись {version!r}: нет поля {field}")
        parsed = _semver(version)
        if parsed is None:
            errors.append(f"version: не SemVer: {version!r}")
        else:
            if previous is not None and parsed <= previous:
                errors.append(f"порядок записей: {version} не выше "
                              f"предыдущей {previous_version}")
            previous, previous_version = parsed, version
        tag = record.get("tag")
        if not isinstance(tag, str) or not tag:
            errors.append(f"запись {version!r}: tag пуст")
        else:
            recorded_tags.add(tag)
        packages = record.get("packages")
        if not isinstance(packages, list) or any(
                not isinstance(package, str) for package in packages):
            errors.append(f"запись {version!r}: packages не список строк")
            packages = []
        seen: set[str] = set()
        reported: set[str] = set()
        for package in packages:
            if not package.strip():
                continue
            if package in seen:
                if package not in reported:
                    errors.append(f"пакет {package} объявлен дважды в записи "
                                  f"{version}")
                    reported.add(package)
                continue
            seen.add(package)
            if package in declared_by and declared_by[package] != version:
                errors.append(f"пакет {package} объявлен в двух записях: "
                              f"{declared_by[package]} и {version}")
                continue
            declared_by.setdefault(package, version)
        declared.update(packages)
        if "reason" in record:
            reason = record.get("reason")
            if not isinstance(reason, str):
                errors.append(f"запись {version!r}: reason не строка")
            elif not packages and not reason.strip():
                errors.append(f"запись {version!r}: reason обязателен "
                              f"при пустом packages")
    available = ({path.name for path in packages_dir.iterdir() if path.is_dir()}
                 if packages_dir.is_dir() else set())
    for package in sorted(declared - available):
        errors.append(f"пакет не найден: {package}")
    for orphan in sorted(available - declared):
        errors.append(f"пакет-сирота: {orphan}")
    if base is not None:
        for tag in sorted(tags):
            parsed_tag = _semver(tag)
            if (parsed_tag is not None and parsed_tag >= base
                    and tag not in recorded_tags):
                errors.append(f"дыра: тег {tag} не ниже base "
                              f"{data.get('base')} без записи")
    return errors


def test_ledger_shape_and_base(tmp_path: Path) -> None:
    """spec: docs/plans/upgrade-engine.md#Г2 — `upgrade/ledger.yaml` exists
    with schema `ontoship-ledger/1` and `base`; a record carries `version`,
    `tag`, `packages`, `reason`, and `version` is SemVer."""
    assert LEDGER.exists(), f"нет реестра версий: {LEDGER}"
    data = _parse_ledger(LEDGER.read_text("utf-8"))
    assert data.get("schema") == "ontoship-ledger/1", data
    assert _semver(data.get("base")) is not None, data.get("base")
    assert isinstance(data.get("versions"), list), data.get("versions")
    declared_packages = set()
    for entry in data["versions"]:
        declared_packages.update(entry.get("packages") or [])
    declared = tmp_path / "declared-packages"
    declared.mkdir()
    for package in declared_packages:
        (declared / package).mkdir()
    assert validate_ledger(data, declared, []) == [], (
        validate_ledger(data, declared, []))
    if data["versions"] and PACKAGES.is_dir():
        actual = {path.name for path in PACKAGES.iterdir()
                  if path.is_dir()}
        assert not actual - declared_packages, (
            f"пакет-сирота: {sorted(actual - declared_packages)}")
        for package in sorted(declared_packages):
            assert (PACKAGES / package).is_dir(), (
                f"пакет без каталога: {package}")

    packages = tmp_path / "packages"
    (packages / "alpha").mkdir(parents=True)
    record = {"version": "v1.0.0", "tag": "v1.0.0",
              "packages": ["alpha"], "reason": "первый выпуск"}

    def ledger(entry: dict) -> dict:
        return {"schema": "ontoship-ledger/1", "base": "v1.0.0",
                "versions": [entry]}

    assert validate_ledger(ledger(record), packages, ["v1.0.0"]) == []
    for field in REQUIRED_FIELDS:
        broken = dict(record)
        del broken[field]
        assert validate_ledger(ledger(broken), packages, ["v1.0.0"]), (
            f"запись без поля {field} принята")
    not_semver = dict(record, version="1.0")
    assert validate_ledger(ledger(not_semver), packages, ["v1.0.0"]), (
        "version не SemVer принят")


VALID = """\
schema: ontoship-ledger/1
base: v1.0.0
versions:
  - version: v1.0.0
    tag: v1.0.0
    packages: [alpha]
    reason: первый выпуск
"""

BROKEN_ORDER = """\
schema: ontoship-ledger/1
base: v1.0.0
versions:
  - version: v1.1.0
    tag: v1.1.0
    packages: [beta]
    reason: второй выпуск
  - version: v1.0.0
    tag: v1.0.0
    packages: [alpha]
    reason: первый выпуск
"""

EMPTY_WITHOUT_REASON = """\
schema: ontoship-ledger/1
base: v1.0.0
versions:
  - version: v1.0.0
    tag: v1.0.0
    packages: []
    reason: ""
"""

ORPHAN = VALID
WRONG_SCHEMA = VALID.replace("schema: ontoship-ledger/1",
                             "schema: ontoship-ledger/2")
BAD_BASE = VALID.replace("base: v1.0.0", "base: 1.0")
MISSING_PACKAGE = VALID.replace("packages: [alpha]", "packages: [missing]")
DUPLICATE = """\
schema: ontoship-ledger/1
base: v1.0.0
versions:
  - version: v1.0.0
    tag: v1.0.0
    packages: [alpha]
    reason: первый выпуск
  - version: v1.1.0
    tag: v1.1.0
    packages: [alpha]
    reason: повтор id в двух записях
"""

DUPLICATE_IN_ONE_RECORD = VALID.replace(
    "packages: [alpha]", "packages: [alpha, alpha]")


def _errors(tmp_path: Path, name: str, text: str, packages: tuple[str, ...],
            tags: list[str]) -> list[str]:
    root = tmp_path / name
    packages_dir = root / "upgrade" / "packages"
    packages_dir.mkdir(parents=True)
    for package in packages:
        (packages_dir / package).mkdir()
    return validate_ledger(_parse_ledger(text), packages_dir, tags)


def test_ledger_red_fixtures(tmp_path: Path) -> None:
    """spec: docs/plans/upgrade-engine.md#Г2 — the fixture matrix: broken
    record order, a hole (tag not below `base` without a record), empty
    `packages` without `reason`, an orphan package, a foreign schema, a
    non-SemVer `base`, a declared package without its directory, a package
    id in two records and a package id twice in one record are red; the valid
    ledger is green."""
    assert _errors(tmp_path, "valid", VALID, ("alpha",),
                   ["v1.0.0"]) == []

    errors = _errors(tmp_path, "order", BROKEN_ORDER, ("alpha", "beta"),
                     ["v1.0.0", "v1.1.0"])
    assert errors, "нарушенный порядок записей не покраснел"

    errors = _errors(tmp_path, "hole", VALID, ("alpha",),
                     ["v1.0.0", "v1.1.0"])
    assert errors, "дыра не покраснела"

    errors = _errors(tmp_path, "empty", EMPTY_WITHOUT_REASON, (),
                     ["v1.0.0"])
    assert errors, "пустой packages без reason не покраснел"

    errors = _errors(tmp_path, "orphan", ORPHAN, ("alpha", "orphan"),
                     ["v1.0.0"])
    assert errors, "пакет-сирота не покраснел"

    assert _errors(tmp_path, "schema", WRONG_SCHEMA, ("alpha",),
                   ["v1.0.0"]), "чужая схема не покраснела"
    assert _errors(tmp_path, "base", BAD_BASE, ("alpha",),
                   ["v1.0.0"]), "base не SemVer не покраснел"
    assert _errors(tmp_path, "missing", MISSING_PACKAGE, (),
                   ["v1.0.0"]), "пакет без каталога не покраснел"

    errors = _errors(tmp_path, "duplicate", DUPLICATE, ("alpha",),
                     ["v1.0.0", "v1.1.0"])
    assert any("пакет alpha объявлен в двух записях" in error
               for error in errors), (
        f"повтор id в двух записях не покраснел: {errors}")

    errors = _errors(tmp_path, "duplicate-one-record",
                     DUPLICATE_IN_ONE_RECORD, ("alpha",), ["v1.0.0"])
    assert any("пакет alpha объявлен дважды в записи v1.0.0" in error
               for error in errors), (
        f"повтор id внутри одной записи не покраснел: {errors}")
