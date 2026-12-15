"""Operator-message form carriers (issue 23).

target: issues/23-operator-message-readability.md — сообщение ревью-панели
шло оператору сухим агрегатом с кодами приоритета и именами ролей; жанр
сообщения оператору, одинаковый блок в шести скиллах и разделение
внутреннего агрегата и отчёта оператору закрывают этот разрыв.
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TEXT_STYLE = REPO / "docs/reference/text-style.md"
AGENTS = REPO / "AGENTS.md"
SHIP = REPO / "skills/ship/SKILL.md"
REVIEW_PANEL = REPO / "skills/ship/references/review-panel.md"

SKILLS = ("grilling", "to-tickets", "critic", "deliver", "ship", "pack")
GENRE_HEADING = "## Жанр сообщения оператору"
BLOCK_HEADING = "## Форма сообщения оператору"
POINTER = "«Форма сообщения оператору»"

GENRE_ANCHORS = (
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

BLOCK_ANCHORS = (
    "Первая строка — ответ или статус словами",
    "Детали списком, каждый пункт с новой строки",
    "плотное перечисление в скобках — дефект",
    "Внутренние коды, сокращения, имена ролей и юнитов не употребляются",
    "смысл называется словами",
    "номер тикета и путь к файлу допустимы",
    "Находка — что не так и что делать; приоритет словами, не кодом",
    "Сухие строки находок с приоритетом и местом остаются для файла "
    "тикета и исполнителя",
    "Промежуточный статус называет, что уже проверено, что ещё идёт и "
    "что дальше",
    "Любое сообщение оператору этого скилла — по блоку "
    "«Форма сообщения оператору»",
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


def _genre_errors(text: str) -> list[str]:
    section = _section(text, GENRE_HEADING)
    if not section:
        return [f"section {GENRE_HEADING!r} is missing"]
    flat = _flat(section)
    return [f"genre rule lost {anchor!r}"
            for anchor in GENRE_ANCHORS if _flat(anchor) not in flat]


def _block_errors(texts: dict[str, str] | None = None) -> list[str]:
    errors = []
    texts = texts or _skills()
    blocks = {skill: _section(text, BLOCK_HEADING)
              for skill, text in texts.items()}
    for skill, block in blocks.items():
        if not block:
            errors.append(f"{skill}: section {BLOCK_HEADING!r} is missing")
            continue
        flat = _flat(block)
        missing = [anchor for anchor in BLOCK_ANCHORS
                   if _flat(anchor) not in flat]
        if missing:
            errors.append(f"{skill}: block lost {missing!r}")
    if len(blocks) == len(SKILLS):
        distinct = {block.strip() for block in blocks.values() if block}
        if len(distinct) != 1:
            errors.append("the six operator-message blocks are not identical")
    return errors


def _docs_path_errors(texts: dict[str, str] | None = None) -> list[str]:
    texts = texts or _skills()
    return [f"{skill}: the block names a docs/ path"
            for skill, text in texts.items()
            if "docs/" in _section(text, BLOCK_HEADING)]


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
        errors.append("the operator message does not point to its form")
    if "собери находки в один отчёт оператору" in flat:
        errors.append("the internal aggregate is still sent to the operator")
    return errors


def test_genre_section():
    """target: issues/23-operator-message-readability.md — жанр сообщения
    оператору в каноне текстов."""
    text = TEXT_STYLE.read_text("utf-8")
    assert _genre_errors(text) == []

    planted = text.replace("Внутренние коды", "Коды", 1)
    assert planted != text
    assert any("genre rule lost" in error for error in _genre_errors(planted))


def test_six_skill_blocks_and_pointers():
    """target: issues/23-operator-message-readability.md — одинаковый блок
    «Форма сообщения оператору» в шести скиллах; каждое сообщение оператору
    указывает на блок."""
    assert _block_errors() == []

    texts = _skills()
    without_pointer = dict(texts)
    without_pointer["ship"] = texts["ship"].replace(
        "Любое сообщение оператору этого скилла — по блоку «Форма сообщения\n"
        "оператору», если скилл не задаёт для него отдельную форму.",
        "Сообщение оператору пишется как получится.", 1)
    assert without_pointer["ship"] != texts["ship"]
    assert any("-message blocks are not identical" in error
               for error in _block_errors(without_pointer))

    without_block = dict(texts)
    without_block["ship"] = texts["ship"].replace(
        _section(texts["ship"], BLOCK_HEADING), "", 1)
    assert without_block["ship"] != texts["ship"]
    assert any("section" in error and "missing" in error
               for error in _block_errors(without_block))

    diverged = dict(texts)
    diverged["ship"] = texts["ship"].replace(
        "Первая строка — ответ или статус словами",
        "Первая строка — что угодно", 1)
    assert diverged["ship"] != texts["ship"]
    assert any("-message blocks are not identical" in error
               for error in _block_errors(diverged))


def test_blocks_have_no_docs_paths():
    """target: issues/23-operator-message-readability.md — блок самодостаточен
    без docs/."""
    assert _docs_path_errors() == []

    texts = _skills()
    planted = dict(texts)
    planted["critic"] = texts["critic"].replace(
        "Внутренние коды, сокращения, имена ролей и юнитов не употребляются",
        "Внутренние коды, сокращения, имена ролей и юнитов не употребляются "
        "(docs/reference/text-style.md)", 1)
    assert planted["critic"] != texts["critic"]
    assert any("critic" in error and "docs/" in error
               for error in _docs_path_errors(planted))


def test_agents_digest_line():
    """target: issues/23-operator-message-readability.md — строка в проектном
    AGENTS.md."""
    text = AGENTS.read_text("utf-8")
    section = _section(text, "## Форма")
    assert section, "the project AGENTS.md has no «Форма» section"
    assert "жанр сообщения оператору" in _flat(section)

    mutated = text.replace("жанр сообщения оператору", "жанр сообщения", 1)
    assert mutated != text
    assert "жанр сообщения оператору" not in _flat(_section(mutated, "## Форма"))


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


def test_review_panel_points_to_operator_form():
    """target: issues/23-operator-message-readability.md — справочник панели
    не отправляет сухой агрегат оператору молча."""
    text = REVIEW_PANEL.read_text("utf-8")
    assert POINTER.lower() in _flat(text)
    assert "агрегат остаётся внутренним" in _flat(text)
