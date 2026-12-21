"""Release record of utr-adoption (ticket 05).

spec: docs/plans/utr-adoption.md#Г8 — выпуск MINOR записью с пустым packages
      и причиной УТР; тег и push после проверок
"""
from __future__ import annotations

from pathlib import Path

import test_upgrade_ledger

REPO = Path(__file__).resolve().parent.parent
LEDGER = REPO / "upgrade" / "ledger.yaml"
VERSION = "v3.4.0"
PREVIOUS = "v3.3.0"
PACKAGE_LINE = "    tag: v3.4.0\n    packages: []"


def _release_record_errors(text: str) -> list[str]:
    """Release record of the UTR unit: MINOR after v3.3.0, no packages, UTR
    reason. An independent check of the record, not a re-run of the engine."""
    data = test_upgrade_ledger._parse_ledger(text)
    versions = data.get("versions") or []
    records = {record.get("version"): record for record in versions}
    record = records.get(VERSION)
    previous = records.get(PREVIOUS)
    if record is None:
        return [f"запись {VERSION}: отсутствует"]
    errors: list[str] = []
    version = test_upgrade_ledger._semver(record.get("version"))
    if version is None or version[2] != 0:
        errors.append(f"запись {VERSION}: версия не MINOR")
    earlier = test_upgrade_ledger._semver(
        previous.get("version") if previous else None)
    if earlier is None:
        errors.append(f"запись {PREVIOUS}: отсутствует")
    elif version is not None and (version[0], version[1]) != (
            earlier[0], earlier[1] + 1):
        errors.append(f"запись {VERSION}: не следующая MINOR после {PREVIOUS}")
    if record.get("tag") != record.get("version"):
        errors.append(f"запись {VERSION}: тег не совпадает с версией")
    if record.get("packages") != []:
        errors.append(f"запись {VERSION}: packages должен быть пуст")
    reason = record.get("reason")
    if not isinstance(reason, str) or not reason.strip():
        errors.append(f"запись {VERSION}: нет причины")
    elif "УТР" not in reason:
        errors.append(f"запись {VERSION}: причина не называет УТР")
    return errors


def test_release_record_minor_no_packages() -> None:
    """spec: docs/plans/utr-adoption.md#Г8 — в реестре версий есть запись
    MINOR v3.4.0 с пустым packages и причиной УТР; мутация packages краснит."""
    text = LEDGER.read_text("utf-8")
    assert _release_record_errors(text) == []
    assert PACKAGE_LINE in text, "the v3.4.0 record is missing"
    with_package = text.replace(
        PACKAGE_LINE, "    tag: v3.4.0\n    packages: [legacy]", 1)
    assert with_package != text
    assert _release_record_errors(with_package), \
        "a package in the release record must redden"
