"""Carriers of the versioning regulation (upgrade-engine ticket 01).

The regulation `docs/reference/versioning.md` is the norm the release skill
reads: SemVer and what MAJOR/MINOR/PATCH mean for the method, the unit
version (a unit that changes the shipped surface), the duty to bring a
ledger record and a tag, and the release gate `upgrade verify --release`.
`docs/ops/upgrade.md` is the operator entry skeleton and links back to the
regulation; it names ask and бриф — the two stops of the engine.

spec: docs/plans/upgrade-engine.md#Г1 — регламент версий и вход оператора:
      SemVer, единица версии, запись и тег, гейт; скелет ops со ссылкой
"""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
VERSIONING = REPO / "docs" / "reference" / "versioning.md"
OPS = REPO / "docs" / "ops" / "upgrade.md"


def _flat(text: str) -> str:
    """The document with every whitespace run collapsed: a phrase pin must
    survive markdown line wrapping, which is presentation, not content."""
    return " ".join(text.split())


def test_versioning_names_semver_meaning_and_unit() -> None:
    """spec: docs/plans/upgrade-engine.md#Г1 — `versioning.md` names SemVer,
    the method meaning of MAJOR/MINOR/PATCH, unit = юнит, the unit's duty to
    bring a ledger record and a tag (`release` sets it), and the release gate
    `upgrade verify --release`."""
    assert VERSIONING.exists(), f"нет регламента версий: {VERSIONING}"
    flat = _flat(VERSIONING.read_text("utf-8"))
    anchors = (
        "SemVer `vMAJOR.MINOR.PATCH`",
        "MAJOR — потребителю нужен переход: носитель снят или заменён, "
        "контракт сломан",
        "MINOR — новая поверхность без обязательного перехода",
        "PATCH — исправление",
        "Единица версии — юнит, меняющий поставляемую поверхность",
        "Юнит приносит запись в реестр версий",
        "Тег ставит `release`",
        "`upgrade verify --release`",
        "запись версии есть в реестре версий, у каждой записи есть тег в git, "
        "пакеты записи валидны",
    )
    for anchor in anchors:
        assert anchor in flat, f"регламент не называет: {anchor!r}"


def test_upgrade_ops_skeleton_links_regulation() -> None:
    """spec: docs/plans/upgrade-engine.md#Г1 — `docs/ops/upgrade.md` exists
    as the operator entry skeleton, links the regulation, names the run
    commands and the two stops ask and бриф."""
    assert OPS.exists(), f"нет скелета входа оператора: {OPS}"
    raw = OPS.read_text("utf-8")
    flat = _flat(raw)
    assert "../reference/versioning.md" in raw, (
        "скелет не ссылается на регламент версий")
    for anchor in ("`upgrade status`", "`apply`", "ask", "бриф",
                   "Ask — остановка на решении оператора", "код `3`",
                   "Бриф — агентский шаг", "код `4`"):
        assert anchor in flat, f"скелет не называет: {anchor!r}"


def test_upgrade_ops_names_version_carrier_and_one_id_rule() -> None:
    """spec: docs/plans/plan-format.md#Г4 — пересказ правила версии в
    `docs/ops/upgrade.md` держит якоря: носитель версии — запись реестра и
    git-тег, пакет принадлежит записи, один id — одна запись, поле `to`
    отвергается парсером."""
    flat = _flat(OPS.read_text("utf-8"))
    anchors = (
        "Единственный носитель версии пакета — запись реестра версий и её git-тег",
        "Пакет принадлежит записи, где объявлен",
        "один id пакета объявлен ровно в одной записи",
        "Поле `to` из манифеста удалено",
        "манифест с `to` отвергается парсером с названной причиной",
    )
    for anchor in anchors:
        assert anchor in flat, f"вход оператора не называет: {anchor!r}"
