"""Single operator-text rule (operator-text ticket 01).

spec: docs/plans/operator-text.md#Г2 — один полный текст, старые носители
      убраны, контрактные тесты и якоря обновлены
spec: docs/plans/operator-text.md#Г3 — закрытый план помечен заменой
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
POINTER = "Текст оператору — по правилу из AGENTS.md."
OLD_NAME_RE = re.compile(
    r"форм(?:а|ы|е|у|ой)?\s+(?:ask-вопроса|сообщения\s+оператору)"
    r"|жанр\w*\s+(?:ask-вопроса|сообщения\s+оператору)"
    r"|message-form",
    re.IGNORECASE,
)
SKILLS = ("grilling", "to-tickets", "critic", "deliver", "ship", "pack")
POINTER_CARRIERS = (
    *(REPO / "skills" / skill / "SKILL.md" for skill in SKILLS),
    REPO / "docs/reference/text-style.md",
    REPO / "docs/decisions/ontoship-core.md",
    REPO / "skills/ship/references/method-phases.md",
    REPO / "skills/ship/references/review-panel.md",
    REPO / "docs/reference/review-roles.md",
    REPO / "skills/pack/references/pack-contract.md",
    REPO / "skills/orchestrator/SKILL.md",
    REPO / "docs/plans/orchestrator-role.md",
    REPO / "AGENTS.md",
)
CONTRACT_TESTS = (
    "test_canon_sync.py",
    "test_skill_ship.py",
    "test_skill_grilling.py",
    "test_skill_to_tickets.py",
)
OLD_PLAN = REPO / "docs/plans/ask-question-readability.md"
ASK_GATE = REPO / "plugins" / "dsh-ontoship" / "src" / "ask-format.ts"
ASK_GATE_TEST = (REPO / "plugins" / "dsh-ontoship" / "test"
                 / "ask-format.test.ts")
RULE_MARKERS = (
    "поле вопроса несёт само решение",
    "первая строка — ответ или статус словами",
    "находка — что не так и что делать",
)


def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("*", "")).strip().lower()


def _working_files() -> list[Path]:
    """Normative carriers: skills, KB references, canon and the root AGENTS."""
    files = [REPO / "AGENTS.md", REPO / "docs/ontology.md"]
    for root in (REPO / "skills", REPO / "docs/decisions",
                 REPO / "docs/reference"):
        files.extend(sorted(root.rglob("*.md")))
    return [path for path in files if path.is_file()]


def _old_name_errors(text: str) -> list[str]:
    flat = re.sub(r"\s+", " ", text)
    return [match.group(0) for match in OLD_NAME_RE.finditer(flat)]


def _old_name_hits(files: list[Path] | None = None) -> list[str]:
    hits = []
    for path in files if files is not None else _working_files():
        for name in _old_name_errors(path.read_text("utf-8")):
            hits.append(f"{path.relative_to(REPO).as_posix()}: {name}")
    return hits


def _pointer_texts() -> dict[Path, str]:
    return {carrier: carrier.read_text("utf-8")
            for carrier in POINTER_CARRIERS}


def _pointer_errors(texts: dict[Path, str]) -> list[str]:
    return [carrier.relative_to(REPO).as_posix()
            for carrier, text in texts.items()
            if _flat(POINTER) not in _flat(text)]


def _rule_repetition_errors(texts: dict[Path, str]) -> list[str]:
    errors = []
    for carrier, text in texts.items():
        if carrier.name == "AGENTS.md":
            continue
        flat = _flat(text)
        for marker in RULE_MARKERS:
            if marker in flat:
                errors.append(
                    f"{carrier.relative_to(REPO).as_posix()}: repeats the "
                    f"full rule ({marker!r})")
    return errors


def test_old_forms_removed_and_pointers_present():
    """spec: docs/plans/operator-text.md#Г2 — старых форм и файла нет;
    рабочая норма несёт одну строку-указатель, полный текст не повторяет;
    старый пересказ в проектном AGENTS.md вне блока убран."""
    assert not (REPO / "skills/ship/references/message-form.md").exists()
    assert _old_name_hits() == []

    style = (REPO / "docs/reference/text-style.md").read_text("utf-8")
    assert "## Жанр ask-вопроса" not in style
    assert "## Жанр сообщения оператору" not in style

    texts = _pointer_texts()
    assert _pointer_errors(texts) == []
    assert _rule_repetition_errors(texts) == []

    agents = (REPO / "AGENTS.md").read_text("utf-8")
    outside = re.sub(
        r"<!-- BEGIN ontoship -->.*?<!-- END ontoship -->", "",
        agents, flags=re.DOTALL)
    assert "жанр ask-вопроса" not in outside.lower()
    assert "жанр сообщения оператору" not in outside.lower()

    for name in ("Форма ask-вопроса", "Форма сообщения оператору",
                 "Жанр ask-вопроса", "Жанр сообщения оператору",
                 "message-form"):
        wrapped = "текст\n" + name.replace(" ", "\n") + "\n"
        assert _old_name_errors(wrapped), name

    for carrier in (REPO / "docs/reference/text-style.md",
                    REPO / "skills/grilling/SKILL.md", REPO / "AGENTS.md"):
        planted = _pointer_texts()
        planted[carrier] += "\nФорма ask-вопроса\n"
        assert _old_name_errors(planted[carrier]), carrier

    for carrier in (REPO / "docs/reference/text-style.md",
                    REPO / "skills/ship/SKILL.md"):
        missing = _pointer_texts()
        missing[carrier] = missing[carrier].replace(
            POINTER, "текст оператору ищет правило")
        assert missing[carrier] != texts[carrier]
        assert carrier.relative_to(REPO).as_posix() in _pointer_errors(missing)

    repeated = _pointer_texts()
    repeated[REPO / "docs/decisions/ontoship-core.md"] += (
        "\nПоле вопроса несёт само решение.\n")
    assert _rule_repetition_errors(repeated)


def test_contract_tests_and_anchors_updated():
    """spec: docs/plans/operator-text.md#Г2 — старые тесты формы удалены;
    пять якорей test_canon_sync обновлены на строку-указатель; контрактные
    тесты ship, grilling и to-tickets держат новую строку; суть якорей
    (отчёт фактами до вызова, следствия выбора) сохранена в доме правила."""
    assert not (REPO / "tests/test_ask_form_sync.py").exists()
    assert not (REPO / "tests/test_message_form_sync.py").exists()

    canon = (REPO / "tests/test_canon_sync.py").read_text("utf-8")
    assert canon.count(POINTER) >= 2
    flat_canon = _flat(canon)
    for old in ("жанр ask-вопроса", "жанр сообщения оператору",
                "message-form"):
        assert old not in flat_canon, old

    for name in CONTRACT_TESTS[1:]:
        flat = _flat((REPO / "tests" / name).read_text("utf-8"))
        assert "текст оператору — по правилу из agents.md" in flat, name

    rule = _flat((REPO / "AGENTS.md").read_text("utf-8"))
    assert "отчёт фактами и доказательства — в чате до вызова" in rule
    assert "следствие выбора, не свидетельства" in rule


def _criterion_blocks(text: str) -> dict[str, str]:
    parts = re.split(r"(?m)^(?=- \*\*Г\d)", text)
    blocks = {}
    for part in parts:
        match = re.match(r"- \*\*Г(\d)", part)
        if match:
            blocks[match.group(1)] = part
    return blocks


def _replacement_errors(text: str) -> list[str]:
    blocks = _criterion_blocks(text)
    errors = []
    for number in "1234":
        block = blocks.get(number, "")
        if "Заменено." not in block:
            errors.append(f"Г{number}: replacement mark is missing")
        if "operator-text.md" not in block:
            errors.append(f"Г{number}: new home plan is missing")
        if "AGENTS.md" not in block:
            errors.append(f"Г{number}: rule home is missing")
    if not blocks.get("5"):
        errors.append("Г5: live probe criterion is missing")
    elif "Заменено." in blocks["5"]:
        errors.append("Г5: live probe criterion must keep working")
    return errors


def test_old_plan_marked_replaced():
    """spec: docs/plans/operator-text.md#Г3 — Г1–Г4 закрытого плана
    помечены «Заменено.» с новым домом; Г5 сохраняет силу."""
    text = OLD_PLAN.read_text("utf-8")
    assert _replacement_errors(text) == []

    for number in "1234":
        mutated = re.sub(
            rf"(?m)^(- \*\*Г{number}[^\n]*?)\s*Заменено\.",
            r"\1", text, count=1)
        assert mutated != text, number
        assert _replacement_errors(mutated), number

    g5 = re.search(r"(?ms)^- \*\*Г5[^\n]*\n.*?(?=^- \*\*Г6)", text)
    assert g5, "the Г5 block is missing"
    mutated = text.replace(g5.group(0),
                           g5.group(0).replace("Живая проба",
                                               "Заменено. Живая проба"), 1)
    assert mutated != text
    assert _replacement_errors(mutated)


def test_semicolon_enumeration_detail_is_anchored():
    """spec: docs/plans/utr-adoption.md#Г7 — потерянная деталь формы
    «перечисление через `;`» держится механическим гейтом ask-формата."""
    gate = ASK_GATE.read_text("utf-8")
    assert "question.question.includes(';')" in gate
    assert "перечисление идёт строкой через «;»" in gate
    test = ASK_GATE_TEST.read_text("utf-8")
    assert "real one-line semicolon question is refused" in test
    assert "перечисление.*«;»" in test
