"""Release record of utr-adoption (ticket 05).

spec: docs/plans/utr-adoption.md#Г8 — выпуск MINOR записью с пустым packages
      и причиной УТР; тег и push после проверок
"""
from __future__ import annotations

import re
from pathlib import Path

import test_upgrade_ledger

REPO = Path(__file__).resolve().parent.parent
LEDGER = REPO / "upgrade" / "ledger.yaml"
VERSION = "v3.4.0"
PREVIOUS = "v3.3.0"
RECORD_RE = re.compile(r"(?ms)^  - version: v3\.4\.0\n(?:    .*\n?)+")


def _release_record_errors(text: str) -> list[str]:
    """Release record of the UTR unit: the next MINOR after v3.3.0, no
    packages, UTR reason. An independent check of the record, not a re-run of
    the engine."""
    data = test_upgrade_ledger._parse_ledger(text)
    records = [record for record in (data.get("versions") or [])
               if isinstance(record, dict)]
    positions = [index for index, record in enumerate(records)
                 if record.get("version") == PREVIOUS]
    if not positions:
        return [f"запись {PREVIOUS}: отсутствует"]
    after = records[positions[0] + 1:]
    if not after:
        return [f"запись после {PREVIOUS}: отсутствует"]
    record = after[0]
    earlier = test_upgrade_ledger._semver(PREVIOUS)
    assert earlier is not None
    expected = (earlier[0], earlier[1] + 1, 0)
    version = test_upgrade_ledger._semver(record.get("version"))
    errors: list[str] = []
    if version != expected:
        errors.append(f"запись {record.get('version')!r}: не следующая MINOR "
                      f"после {PREVIOUS}")
    if record.get("tag") != record.get("version"):
        errors.append(f"запись {record.get('version')!r}: тег не совпадает "
                      f"с версией")
    if record.get("packages") != []:
        errors.append(f"запись {record.get('version')!r}: packages должен "
                      f"быть пуст")
    reason = record.get("reason")
    if not isinstance(reason, str) or not reason.strip():
        errors.append(f"запись {record.get('version')!r}: нет причины")
    elif "УТР" not in reason:
        errors.append(f"запись {record.get('version')!r}: причина не "
                      f"называет УТР")
    return errors


def test_release_record_minor_no_packages() -> None:
    """spec: docs/plans/utr-adoption.md#Г8 — в реестре версий есть запись
    MINOR v3.4.0 с пустым packages и причиной УТР; мутация packages краснит."""
    text = LEDGER.read_text("utf-8")
    assert _release_record_errors(text) == []
    match = RECORD_RE.search(text)
    assert match, "блок записи v3.4.0: не найден"
    block = match.group(0)
    with_package = block.replace(
        "    packages: []", "    packages: [legacy]", 1)
    assert with_package != block, "в записи v3.4.0 нет строки packages: []"
    mutated = text.replace(block, with_package, 1)
    assert _release_record_errors(mutated), \
        "пакет в записи выпуска не краснит"
