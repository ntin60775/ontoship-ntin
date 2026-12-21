"""Spec tests for the ask rule and its closed contracts (utr-adoption 02).

spec: docs/plans/utr-adoption.md#Г3 — маркер рекомендации
spec: docs/plans/utr-adoption.md#Г4 — одно решение и анализ вариантов
spec: docs/plans/utr-adoption.md#Г6 — перепись закрытых ask-спек
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
EVIDENCE = REPO / "tickets" / "utr-adoption" / "02-evidence"
ASK_SKILLS = ("grilling", "to-tickets", "critic", "deliver", "ship", "pack")
POINTER = "Текст оператору — по правилу из AGENTS.md."
OLD_RECOMMENDATION = re.compile(
    r"\(\s*(?:рекоменд|совет|одобр|поддерж|предлаг|лучше)[а-яё]*\s*\)",
    re.IGNORECASE)
RULE_CARRIERS = (
    REPO / "AGENTS.md",
    REPO / "skills" / "init" / "SKILL.md",
    REPO / "docs" / "reference" / "text-style.md",
    REPO / "docs" / "decisions" / "ontoship-core.md",
)
RULE_SCAN = (
    RULE_CARRIERS
    + tuple(sorted((REPO / "skills").rglob("*.md")))
    + tuple(sorted((REPO / "docs" / "reference").rglob("*.md")))
    + tuple(sorted((REPO / "docs" / "decisions").rglob("*.md")))
    + (
        REPO / "docs" / "plans" / "ask-question-readability.md",
        REPO / "docs" / "plans" / "plan-gate-ask.md",
    )
    + tuple(sorted((REPO / "tests").glob("*.py")))
    + tuple(sorted((REPO / "plugins" / "dsh-ontoship" / "test").glob("*.ts")))
)


def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def _managed_block(text: str) -> str:
    match = re.search(
        r"<!-- BEGIN ontoship -->\n(.*?)\n<!-- END ontoship -->",
        text, re.DOTALL)
    assert match, "managed OntoShip block is missing"
    return match.group(1) + "\n"


def _init_block() -> str:
    text = (REPO / "skills" / "init" / "SKILL.md").read_text("utf-8")
    blocks = [match for match in re.findall(
        r"^````markdown\n(.*?)^````$", text, re.MULTILINE | re.DOTALL)
        if "<!-- BEGIN ontoship -->" in match]
    assert len(blocks) == 1, "init has no single managed-block template"
    return blocks[0]


def test_marker_rule_in_rule_and_skills() -> None:
    """spec: docs/plans/utr-adoption.md#Г3 — маркер `(Recommended)` есть в
    управляемом блоке, глобальном правиле и ask-скиллах; русские пометки
    убраны; скиллы не дублируют полную форму правила."""
    block = _init_block()
    root_block = _managed_block((REPO / "AGENTS.md").read_text("utf-8"))
    anchors = (
        "Рекомендованный вариант — первым; к его названию дописан ровно "
        "машинный литерал `(Recommended)`",
        "UI скрывает литерал и показывает значок «Рекомендуется» с предвыбором",
        "Один ask-вызов несёт один вопрос; несколько вопросов — отдельные вызовы.",
        "Агент сам исследует варианты, отбрасывает негодные и приносит одну "
        "рекомендацию с обоснованием.",
        "Перекладывать анализ на оператора — дефект.",
        "Вопрос и варианты самодостаточны без истории чата; в описании "
        "варианта — следствие выбора; рекомендация обоснована.",
    )
    for carrier, text in (("блок init", block), ("блок AGENTS.md", root_block)):
        flat = _flat(text)
        for anchor in anchors:
            assert _flat(anchor) in flat, f"{carrier}: нет {anchor!r}"

    for skill in ASK_SKILLS:
        text = (REPO / "skills" / skill / "SKILL.md").read_text("utf-8")
        flat = _flat(text)
        assert "машинный литерал `(Recommended)`" in flat, skill
        assert "значок «Рекомендуется» с предвыбором" in flat, skill
        assert POINTER in text, skill
        for full_rule_marker in (
                "Поле вопроса несёт само решение",
                "Отчёт фактами и доказательства — в чате до вызова"):
            assert full_rule_marker not in flat, \
                f"{skill}: повторяет полную форму правила"

    for path in RULE_SCAN:
        if not path.is_file():
            continue
        text = path.read_text("utf-8")
        match = OLD_RECOMMENDATION.search(text)
        assert match is None, f"{path}: русская пометка {match.group(0)!r}"

    marker_log = (EVIDENCE / "marker.log").read_text("utf-8")
    assert "(Recommended)" in marker_log
    assert "Один ask-вызов несёт один вопрос" in marker_log
    assert "Перекладывать анализ на оператора — дефект." in marker_log
    assert OLD_RECOMMENDATION.search(marker_log) is None


def test_one_question_and_analysis_rule() -> None:
    """spec: docs/plans/utr-adoption.md#Г4 — один ask-вызов несёт один
    вопрос; анализ вариантов делает агент; сверка понимания — один вопрос
    о согласии с нарезкой целиком; исключение to-tickets снято."""
    block = _init_block()
    flat_rule = _flat(block)
    for phrase in (
            "Один ask-вызов несёт один вопрос; несколько вопросов — отдельные вызовы.",
            "Агент сам исследует варианты, отбрасывает негодные и приносит "
            "одну рекомендацию с обоснованием.",
            "Вопрос оператору — только для содержательного решения оператора: "
            "цена, риск, необратимость, явное требование.",
            "Перекладывать анализ на оператора — дефект.",
            "Тривиальные технические развилки агент решает сам до вопроса.",
            "Вопрос и варианты самодостаточны без истории чата"):
        assert _flat(phrase) in flat_rule, phrase

    tickets = _flat((REPO / "skills" / "to-tickets" / "SKILL.md").read_text("utf-8"))
    assert "лимит поля вопроса" not in tickets.lower()
    assert "Один ask-вызов несёт один вопрос; несколько вопросов — отдельные вызовы." in tickets
    assert "Сверка понимания — один вопрос о согласии с нарезкой целиком" in tickets
    assert "пункты списка в вопросе — иллюстрация, а не второй вопрос" in tickets
    assert "Вопрос и варианты самодостаточны без истории чата" in tickets

    grilling = _flat((REPO / "skills" / "grilling" / "SKILL.md").read_text("utf-8"))
    assert "Один вопрос — один вызов" in grilling

    ask_plan = _flat((REPO / "docs" / "plans" / "ask-question-readability.md")
                     .read_text("utf-8"))
    assert "один вопрос о согласии с нарезкой целиком" in ask_plan
    assert "пункты списка — иллюстрация, а не второй вопрос" in ask_plan

    form_log = (EVIDENCE / "form.log").read_text("utf-8")
    assert "один вопрос о согласии с нарезкой целиком" in form_log
    assert "Перекладывать анализ на оператора — дефект." in form_log


def _criterion(text: str, number: int) -> str:
    match = re.search(
        rf"(?ms)^- \*\*Г{number}\b.*?(?=^- \*\*Г{number + 1}\b|\Z)", text)
    return match.group(0) if match else ""


def _decision(text: str, number: int) -> str:
    match = re.search(rf"(?m)^\| {number} \|.*$", text)
    return match.group(0) if match else ""


def test_closed_specs_ask_contracts() -> None:
    """spec: docs/plans/utr-adoption.md#Г6 — закрытые ask-планы переписаны:
    решения 1, 4, 6, 7 отражают новую правду, пометки «Заменено.» у Г1–Г4
    сохранены, примеры без русской пометки; план-гейт переписан по УТР."""
    ask_plan = (REPO / "docs" / "plans" / "ask-question-readability.md") \
        .read_text("utf-8")
    for number in range(1, 5):
        block = _criterion(ask_plan, number)
        assert "Заменено." in block, number
        assert "operator-text.md" in block, number
        assert "AGENTS.md" in block, number
    g5 = _criterion(ask_plan, 5)
    assert "Живая проба" in g5
    assert "Заменено." not in g5
    assert OLD_RECOMMENDATION.search(ask_plan) is None
    for old in ("лимит поля вопроса", "до 30 слов", "личный файл не трогается"):
        assert old not in ask_plan.lower(), old

    assert "один ask-вызов — один вопрос" in _decision(ask_plan, 1)
    assert "`(Recommended)`" in _decision(ask_plan, 1)
    assert "Личный `AGENTS.md` правит оператор" in _decision(ask_plan, 4)
    row6 = _decision(ask_plan, 6)
    assert "один вопрос о согласии с нарезкой целиком" in row6
    assert "иллюстрация" in row6
    row7 = _decision(ask_plan, 7)
    assert "План-гейт" in row7
    assert "дословно" in row7

    gate_plan = (REPO / "docs" / "plans" / "plan-gate-ask.md").read_text("utf-8")
    quote_text = _flat(re.sub(r"(?m)^\s*>\s?", "", gate_plan))
    assert "До утверждения код не пишут и тикеты не нарезают." in quote_text
    for old in ("не пишется и тикеты не нарезаются",
                "sess_5c94852b", "dwfrun-82b9d971", "1c-zcode"):
        assert old not in gate_plan, old

    closed_log = (EVIDENCE / "closed-specs.log").read_text("utf-8")
    assert "plan-gate-ask" in closed_log
    assert "ask-question-readability" in closed_log
