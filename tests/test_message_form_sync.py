"""Operator-message form carriers (issue 23).

target: issues/23-operator-message-readability.md — сообщение ревью-панели
шло оператору сухим агрегатом с кодами приоритета и именами ролей; один
блок «Форма сообщения оператору», ссылки на него из скиллов и разделение
внутреннего агрегата и отчёта оператору закрывают этот разрыв.
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TEXT_STYLE = REPO / "docs/reference/text-style.md"
AGENTS = REPO / "AGENTS.md"
CANON = REPO / "docs/decisions/ontoship-core.md"
MIRROR = REPO / "skills/ship/references/method-phases.md"
BLOCK_FILE = REPO / "skills/ship/references/message-form.md"
SHIP = REPO / "skills/ship/SKILL.md"
REVIEW_PANEL = REPO / "skills/ship/references/review-panel.md"
REVIEW_ROLES = REPO / "docs/reference/review-roles.md"

SKILLS = ("grilling", "to-tickets", "critic", "deliver", "ship", "pack")
STYLE_HEADING = "## Жанр сообщения оператору"
BLOCK_HEADING = "# Форма сообщения оператору"
POINTER = "«Форма сообщения оператору»"
SKILL_POINTERS = {
    "grilling": "`../ship/references/message-form.md`",
    "to-tickets": "`../ship/references/message-form.md`",
    "critic": "`../ship/references/message-form.md`",
    "deliver": "`../ship/references/message-form.md`",
    "ship": "`references/message-form.md`",
    "pack": "`../ship/references/message-form.md`",
}

BLOCK_ANCHORS = (
    "Первая строка — ответ или статус словами: что сделано, что решено, "
    "что идёт или что нужно от оператора",
    "Детали — списком, каждый пункт с новой строки",
    "плотное перечисление в скобках через запятую — дефект",
    "Внутренние коды (короткие обозначения из документов проекта), "
    "сокращения, имена ролей и юнитов не употребляются",
    "смысл называется словами",
    "номер тикета и путь к файлу допустимы",
    "Находка — что не так и что делать; приоритет словами, не кодом",
    "Сухие строки находок с приоритетом и местом остаются для файла "
    "тикета и исполнителя",
    "Промежуточный статус называет, что уже проверено, что ещё идёт и "
    "что дальше",
    "Тесты-ревью: 4 P2 и 2 P3",
    "Проверка тестов нашла четыре обязательных замечания",
)


def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("*", "")).strip().lower()


def _section(text: str, heading: str) -> str:
    lines = text.splitlines()
    wanted = heading.lower()
    for index, line in enumerate(lines):
        if line.strip().lower() == wanted:
            body = []
            for following in lines[index + 1:]:
                if following.startswith("## "):
                    break
                body.append(following)
            return "\n".join(body).strip()
    return ""


def _skills() -> dict[str, str]:
    return {skill: (REPO / "skills" / skill / "SKILL.md").read_text("utf-8")
            for skill in SKILLS}


def _block_errors(text: str) -> list[str]:
    if not text.strip():
        return ["the single block file is empty"]
    errors = []
    if BLOCK_HEADING not in text:
        errors.append(f"missing heading {BLOCK_HEADING!r}")
    flat = _flat(text)
    missing = [anchor for anchor in BLOCK_ANCHORS
               if _flat(anchor) not in flat]
    if missing:
        errors.append(f"block lost {missing!r}")
    if "docs/" in text:
        errors.append("the block names a docs/ path")
    if "Любое сообщение оператору этого скилла" in flat:
        errors.append("the block still carries the old per-skill text")
    return errors


def _skill_errors(texts: dict[str, str] | None = None) -> list[str]:
    errors = []
    texts = texts or _skills()
    for skill, text in texts.items():
        flat = _flat(text)
        if BLOCK_HEADING in text:
            errors.append(f"{skill}: duplicates the block section")
        if "Любое сообщение оператору этого скилла" in flat:
            errors.append(f"{skill}: duplicates the old block text")
        if _flat(SKILL_POINTERS[skill]) not in flat:
            errors.append(f"{skill}: lost the pointer to message-form.md")
        pointer = SKILL_POINTERS[skill].strip("`")
        target = (REPO / "skills" / skill / pointer).resolve()
        if target != BLOCK_FILE.resolve():
            errors.append(f"{skill}: pointer does not resolve to the block")
        if POINTER.lower() not in flat:
            errors.append(f"{skill}: pointer does not name the block")
    return errors


def _style_errors(text: str) -> list[str]:
    section = _section(text, STYLE_HEADING)
    if not section:
        return [f"section {STYLE_HEADING!r} is missing"]
    flat = _flat(section)
    errors = []
    if "message-form.md" not in flat:
        errors.append("the genre section does not link message-form.md")
    if POINTER.lower() not in flat:
        errors.append("the genre section does not name the block")
    if "Тесты-ревью: 4 P2" in _flat(text):
        errors.append("the genre section duplicates the block example")
    return errors


def _agents_errors(text: str) -> list[str]:
    section = _section(text, "## Форма")
    if not section:
        return ["the project AGENTS.md has no «Форма» section"]
    flat = _flat(section)
    errors = []
    if "жанр сообщения оператору" not in flat:
        errors.append("AGENTS lost «жанр сообщения оператору»")
    if "message-form.md" not in flat:
        errors.append("AGENTS does not link message-form.md")
    return errors


def _canon_mirror_errors() -> list[str]:
    errors = []
    for name, path in (("canon", CANON), ("mirror", MIRROR)):
        flat = _flat(path.read_text("utf-8"))
        if "жанр сообщения оператору" not in flat:
            errors.append(f"{name}: lost «жанр сообщения оператору»")
        if "message-form.md" not in flat:
            errors.append(f"{name}: does not link message-form.md")
    return errors


def _ship_report_errors(text: str) -> list[str]:
    panel = _section(text, "## Ревью-панель").lower()
    if not panel:
        return ["missing section «Ревью-панель»"]
    start = panel.find("**один отчёт")
    end = panel.find("**провал роли", start + 1)
    if start == -1 or end == -1:
        return ["the aggregate block «Один отчёт» lost its bounds"]
    report = panel[start:end]
    flat = _flat(report)
    errors = []
    if "сухой агрегат" not in flat:
        errors.append("the aggregate is no longer dry")
    if "агрегат остаётся внутренним" not in flat:
        errors.append("the aggregate stopped being internal")
    if "оператору — одно сообщение по блоку" not in flat:
        errors.append("the operator message is not separated from the aggregate")
    if POINTER.lower() not in flat:
        errors.append("the operator message does not name its block")
    if "собери находки в один отчёт оператору" in flat:
        errors.append("the internal aggregate is still sent to the operator")
    return errors


def _review_errors(texts: dict[str, str] | None = None) -> list[str]:
    if texts is None:
        texts = {"panel": REVIEW_PANEL.read_text("utf-8"),
                 "roles": REVIEW_ROLES.read_text("utf-8")}
    errors = []
    for name, text in texts.items():
        flat = _flat(text)
        if "агрегат остаётся внутренним" not in flat:
            errors.append(f"{name}: lost the internal aggregate rule")
        if "message-form.md" not in flat:
            errors.append(f"{name}: does not link message-form.md")
    return errors


def test_single_block_file():
    """target: issues/23-operator-message-readability.md — блок один и
    самодостаточен без docs/."""
    text = BLOCK_FILE.read_text("utf-8")
    assert _block_errors(text) == []

    planted = text.replace("Внутренние коды", "Коды", 1)
    assert planted != text
    assert any("block lost" in error or "missing heading" in error
               for error in _block_errors(planted))

    with_docs = text.replace(
        "Первая строка — ответ или статус словами",
        "Первая строка — ответ или статус словами (docs/reference/text-style.md)", 1)
    assert with_docs != text
    assert any("docs/" in error for error in _block_errors(with_docs))


def test_skills_link_the_single_block():
    """target: issues/23-operator-message-readability.md — скиллы не несут
    копию блока, а ссылаются на message-form.md."""
    assert _skill_errors() == []

    texts = _skills()
    broken = dict(texts)
    broken["ship"] = texts["ship"].replace(
        "`references/message-form.md`", "`references/old.md`", 1)
    assert broken["ship"] != texts["ship"]
    assert any("ship" in error and "pointer" in error
               for error in _skill_errors(broken))

    duplicated = dict(texts)
    duplicated["critic"] = texts["critic"].replace(
        "## Сообщения оператору",
        "## Форма сообщения оператору\n\n## Сообщения оператору", 1)
    assert duplicated["critic"] != texts["critic"]
    assert any("critic" in error and "duplicates" in error
               for error in _skill_errors(duplicated))


def test_text_style_links_the_block():
    """target: issues/23-operator-message-readability.md — канон текстов
    ссылается на блок, а не пересказывает его."""
    text = TEXT_STYLE.read_text("utf-8")
    assert _style_errors(text) == []

    without_link = text.replace("message-form.md", "old-form.md")
    assert without_link != text
    assert any("does not link" in error
               for error in _style_errors(without_link))


def test_agents_links_the_block():
    """target: issues/23-operator-message-readability.md — строка в проектном
    AGENTS.md ведёт к блоку."""
    text = AGENTS.read_text("utf-8")
    assert _agents_errors(text) == []

    without_link = text.replace("message-form.md", "old-form.md")
    assert without_link != text
    assert any("does not link" in error
               for error in _agents_errors(without_link))


def test_canon_and_mirror_link_the_block():
    """target: issues/23-operator-message-readability.md — канон и зеркало
    называют жанр и ведут к блоку."""
    assert _canon_mirror_errors() == []


def test_ship_operator_report_is_not_the_dry_aggregate():
    """target: issues/23-operator-message-readability.md — сухой агрегат
    остаётся для файла тикета и исполнителя; оператору — одно сообщение по
    блоку «Форма сообщения оператору»."""
    text = SHIP.read_text("utf-8")
    assert _ship_report_errors(text) == []

    mutated = text.replace("Агрегат остаётся внутренним", "Агрегат идёт оператору", 1)
    assert mutated != text
    assert any("stopped being internal" in error
               for error in _ship_report_errors(mutated))


def test_review_panel_and_roles_link_the_single_block():
    """target: issues/23-operator-message-readability.md — справочник панели
    и KB-страница ролей ссылаются на один блок."""
    panel = REVIEW_PANEL.read_text("utf-8")
    roles = REVIEW_ROLES.read_text("utf-8")
    assert _review_errors({"panel": panel, "roles": roles}) == []

    mutated = dict(panel=panel, roles=roles)
    mutated["panel"] = panel.replace("message-form.md", "old-form.md", 1)
    assert mutated["panel"] != panel
    assert any("panel" in error and "does not link" in error
               for error in _review_errors(mutated))
