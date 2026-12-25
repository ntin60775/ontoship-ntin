"""Contract for the grilling skill (workflow-skills ticket 01).

The bundle must be discoverable as ``<root>/grilling/SKILL.md`` and carry the
phase-1 mechanism: design tree, frontier rounds with numbered questions and a
recommended answer, facts-vs-decisions split, and the spec exit at the plan gate.
The frontier additionally asks the price-of-evidence question of
evidence-verification ticket 03 before the spec is written (spec decision 5).
The exit section additionally carries the control read of the draft spec
before the plan gate of evidence-verification ticket 04 (spec decision 7).

spec: docs/plans/workflow-skills.md#Г1 — skills/grilling/SKILL.md
spec: docs/plans/workflow-skills.md#Г1 — no strict-profile apparatus,
autonomous flag is out of scope for v1
spec: docs/plans/evidence-verification.md#Г5 — во фронтир входит вопрос
«как каждый пункт будет доказываться и что будет дорого» до написания спеки
spec: docs/plans/evidence-verification.md#Г7 — контрольная вычитка спеки
перед план-гейтом: носители шагов, условные решения, факты с
первоисточником, командой и коммитом, без хардкода изменчивых счётчиков,
противоречия между разделами
spec: docs/plans/plan-gate-ask.md#Г1 — форма план-гейта ask-проходом и
ограда от правил автономии в «Раундах»
spec: docs/plans/standards-autoship.md#Г5 — «Готово» 5: выход grilling
называет проекции следующим шагом после план-гейта; отчёт триажа — запись
гейта проекций, без неё нарезка не идёт; снятая формулировка «критик после
нарезки» под запретом
spec: docs/plans/dry-contract.md#Г1 — Г1: выход grilling — спека жанра:
контрактная зона и зона записей «Решения»; хроника не пишется, даты
решений — git
invariant: docs/decisions/ontoship-core.md#три фазы — the agent never answers for the operator
invariant: docs/plans/review-config.md#ограничения — skill texts name no harness root
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "grilling" / "SKILL.md"
NAME_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
DESCRIPTION_MAX = 500
REQUIRED_PHRASES = (
    "дерево дизайна",
    "фронтир",
    "рекомендованный ответ",
    "факты — работа агента",
    "сломал скилл",
    "молчание оператора — не согласие",
    "docs/plans/<slug>.md",
    "цель, критерии готовности, рамки, ограничения, контекст",
    "план-гейт",
    "один вопрос на тикет",
    "ask-инструмент хоста",
    "текст оператору — по правилу из agents.md",
    "вне рамок",
    "не выдумывайте",
)
FORBIDDEN = ("challenger", "provenance", "реестр")
EVIDENCE_PHRASES = (
    "цена доказательства входит во фронтир",
    "задайте вопрос",
    "как каждый пункт будет доказываться и что будет дорого",
    "до написания спеки",
    "переформулируются или разрезаются на фронтире",
)
EVIDENCE_CONTRADICTION = "после написания спеки"
FRONTIER_HEADING = "дерево дизайна и фронтир"
EXIT_HEADING = "готовность и выход"
PROOFREAD_PHRASES = (
    "контрольная вычитка",
    "перед план-гейтом",
    "перечитайте её целиком",
    "носители шагов",
    "условные решения",
    "изменчивые числа",
    "не нормативны",
    "норма — предикат и первоисточник",
    "счёт — вывод команды или валидатора",
    "в спеке — только срез на коммите",
    "без iso-дат",
    "сверка фактов",
    "утверждение | первоисточник | команда/вывод | коммит | вердикт",
    "противоречия между разделами",
)

FACTS_HEADING = "раунды"
FACTS_PHRASES = (
    "каждое утверждение несите с первоисточником",
    "ишью и закрытая спека — вход, а не доказательство",
    "выводом команды на коммите",
    "спорную классификацию корпуса",
    "оператору ask-вопросом до план-гейта",
)
PROOFREAD_CONTRADICTIONS = (
    "не перечитывай",
    "не названы",
    "не сверяются",
    "не устранены",
    "правки — после гейта",
)
PROOFREAD_GATE_ITEM = "- **план-гейт:**"

# Projection handoff (standards-autoship ticket 04, «Готово» 5): the exit
# names projections as the next step after the plan gate, before slicing.
PROJECTION_PHRASES = (
    "следующий шаг после план-гейта",
    "проекционная валидация спеки",
    "скилл `critic`",
    "до нарезки",
    "запись гейта проекций",
    "без неё нарезка не идёт",
    "затем нарезка",
)
PROJECTION_CONTRADICTIONS = (
    "дальше нарезка",
    "проекции после нарезки",
)
RETIRED_CRITIC_PHRASE = "критик после нарезки"

# Spec genre (dry-contract ticket 01, «Готово» 1): a spec is the contract zone
# (Цель / Готово / Рамки / Ограничения / Контекст) plus the records zone
# «Решения» (номер/решение/кто); chronicle is not written, decision dates
# live in git.
GENRE_PHRASES = (
    "жанр спеки",
    "контрактная зона",
    "цель, критерии готовности, рамки, ограничения, контекст",
    "зона записей «решения»",
    "номер, решение, кто",
    "хроника не пишется",
    "даты решений — git",
    "инцидент — ссылка на ишью",
)

# Triviality filter (team-profiles ticket 14, decision 23): under full
# requirements the agent settles trivial reversible forks itself and names
# the choice in the spec and the report; the operator gets substantive and
# irreversible decisions; the criterion and the doubt guard live in «Раунды».
TRIVIALITY_HEADING = "раунды"
TRIVIALITY_PHRASES = (
    "фильтр тривиальности",
    "при полных требованиях",
    "тривиальные развилки",
    "имена, тексты, формат, маловлияющий выбор",
    "агент разрешает сам по рекомендации",
    "называет выбор в спеке и отчёте",
    "ask оператора — только содержательные и необратимые решения",
    "критерий тривиальности",
    "обратимость, малое влияние на цель, отсутствие явного требования",
    "сомнение в тривиальности — решение оператору",
    "фильтр не отменяет план-гейт и нарезку",
)
# The same rule's consistency edits outside «Раунды» (honesty item and the
# out-of-scope note) and the catalog description must not roll back silently.
TRIVIALITY_CONSISTENCY_PHRASES = (
    "тривиальное решение, принятое по фильтру раундов и названное в отчёте, — не дефект",
    "содержательные и необратимые решения фронтира идут оператору, тривиальные — по фильтру раундов",
)
TRIVIALITY_DESCRIPTION_PHRASE = (
    "тривиальные обратимые решения агент принимает сам по рекомендации"
)


def _parse(text: str) -> tuple[dict[str, str], str]:
    """Parse the simple single-line YAML frontmatter this skill uses."""
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        raise ValueError("SKILL.md must start with YAML frontmatter")
    try:
        close = lines.index("---", 1)
    except ValueError:
        raise ValueError("unterminated YAML frontmatter") from None
    fields: dict[str, str] = {}
    for line in lines[1:close]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, sep, value = line.partition(":")
        if not sep:
            raise ValueError(f"frontmatter line is not a key: {line!r}")
        fields[key.strip()] = value.strip()
    return fields, "\n".join(lines[close + 1:])


def _unquote(value: str) -> str:
    """Strip matching YAML quotes; the skill keeps its description quoted."""
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _section(body: str, heading: str) -> str:
    """Body of one ``## `` section matched case-insensitively by its heading."""
    lowered = body.lower()
    start = lowered.find(f"## {heading}")
    if start < 0:
        return ""
    return body[start:].split("\n## ", 1)[0]


def _contract_errors(text: str) -> list[str]:
    """Return every violated skill contract; empty means the skill is sound."""
    try:
        fields, body = _parse(text)
    except ValueError as exc:
        return [str(exc)]

    errors: list[str] = []
    name = fields.get("name", "")
    raw_description = fields.get("description", "")
    description = _unquote(raw_description)
    if not name:
        errors.append("frontmatter: missing name")
    elif not NAME_RE.fullmatch(name):
        errors.append(f"frontmatter: invalid kebab-case name {name!r}")
    if not description:
        errors.append("frontmatter: missing description")
    elif len(description) > DESCRIPTION_MAX:
        errors.append(f"frontmatter: description is {len(description)} chars "
                      f"(catalog cap {DESCRIPTION_MAX})")
    if ": " in description and not (raw_description.startswith('"')
                                    and raw_description.endswith('"')):
        errors.append("frontmatter: description contains ': ' and must be quoted")

    lowered = re.sub(r"\s+", " ", body.lower())
    for phrase in REQUIRED_PHRASES:
        if phrase not in lowered:
            errors.append(f"body: missing required phrase {phrase!r}")
    frontier = re.sub(r"\s+", " ", _section(body, FRONTIER_HEADING).lower())
    for phrase in EVIDENCE_PHRASES:
        if phrase not in frontier:
            errors.append(f"frontier: missing evidence phrase {phrase!r}")
    if EVIDENCE_CONTRADICTION in frontier:
        errors.append(f"frontier: contradictory phrase {EVIDENCE_CONTRADICTION!r}")
    proofread = re.sub(r"\s+", " ", _section(body, EXIT_HEADING).lower())
    for phrase in PROOFREAD_PHRASES:
        if phrase not in proofread:
            errors.append(f"exit: missing proofread phrase {phrase!r}")
    facts = re.sub(r"\s+", " ", _section(body, FACTS_HEADING).lower())
    for phrase in FACTS_PHRASES:
        if phrase not in facts:
            errors.append(f"rounds: missing fact phrase {phrase!r}")
    for phrase in PROOFREAD_CONTRADICTIONS:
        if phrase in proofread:
            errors.append(f"exit: contradictory proofread phrase {phrase!r}")
    step_at = proofread.find("контрольная вычитка")
    gate_at = proofread.find(PROOFREAD_GATE_ITEM)
    if step_at >= 0 and gate_at >= 0 and step_at > gate_at:
        errors.append("exit: the control read must precede the plan gate item")
    for phrase in PROJECTION_PHRASES:
        if phrase not in proofread:
            errors.append(f"exit: missing projection phrase {phrase!r}")
    for phrase in PROJECTION_CONTRADICTIONS:
        if phrase in proofread:
            errors.append(f"exit: contradictory projection phrase {phrase!r}")
    proj_at = proofread.find("следующий шаг после план-гейта")
    slice_at = proofread.find("затем нарезка")
    if proj_at >= 0 and gate_at >= 0 and proj_at < gate_at:
        errors.append("exit: the projection step must follow the plan gate item")
    if proj_at >= 0 and slice_at >= 0 and slice_at < proj_at:
        errors.append("exit: slicing must follow the projection step")
    for phrase in GENRE_PHRASES:
        if phrase not in proofread:
            errors.append(f"exit: missing genre phrase {phrase!r}")
    if RETIRED_CRITIC_PHRASE in lowered:
        errors.append(f"body: retired phrase {RETIRED_CRITIC_PHRASE!r}")
    rounds = re.sub(r"\s+", " ", _section(body, TRIVIALITY_HEADING).lower())
    for phrase in TRIVIALITY_PHRASES:
        if phrase not in rounds:
            errors.append(f"rounds: missing triviality phrase {phrase!r}")
    for phrase in TRIVIALITY_CONSISTENCY_PHRASES:
        if phrase not in lowered:
            errors.append(f"body: missing triviality consistency phrase {phrase!r}")
    if TRIVIALITY_DESCRIPTION_PHRASE not in description.lower():
        errors.append("frontmatter: description lost the triviality filter clause")
    for term in FORBIDDEN:
        if re.search(rf"\b{re.escape(term)}\b", text, re.IGNORECASE):
            errors.append(f"forbidden strict-profile entity {term!r}")
    # .zcode stays banned here: this skill names no channel roots.
    for root in (".dsh", ".zcode", ".qoder"):
        if root in text:
            errors.append(f"forbidden harness root {root!r}")
    return errors


def test_skill_is_a_discoverable_directory_bundle():
    """spec: docs/plans/workflow-skills.md#Г1 — skills/grilling/SKILL.md."""
    assert SKILL.is_file(), "the grilling skill is missing"
    fields, _ = _parse(SKILL.read_text("utf-8"))
    assert fields["name"] == "grilling"
    assert SKILL.parent.name == fields["name"], "bundle directory must match the skill name"
    assert 3 <= len(_unquote(fields["description"])) <= DESCRIPTION_MAX
    assert _contract_errors(SKILL.read_text("utf-8")) == []


def test_skill_carries_the_interview_mechanism():
    """spec: docs/plans/workflow-skills.md#Г1 — rounds, frontier, exit, gate."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = re.sub(r"\s+", " ", body.lower())
    for phrase in ("дерево дизайна", "фронтир", "рекомендованный ответ",
                   "ask-инструмент хоста",
                   "docs/plans/<slug>.md",
                   "цель, критерии готовности, рамки, ограничения, контекст",
                   "план-гейт"):
        assert phrase in lowered, f"the mechanism phrase {phrase!r} is missing"


def test_frontier_goes_through_the_host_ask_tool():
    """invariant: docs/decisions/ontoship-core.md#три фазы — frontier reaches the
    operator through the host ask tool, not as a wall of chat questions."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = re.sub(r"\s+", " ", body.lower())
    assert "ask-инструмент хоста" in lowered
    assert "полотно вопросов в чате — дефект" in lowered


def _operator_rule() -> str:
    """The full operator-text rule lives in the managed block of AGENTS.md."""
    text = (REPO / "AGENTS.md").read_text("utf-8")
    match = re.search(r"<!-- BEGIN ontoship -->\n(.*?)<!-- END ontoship -->",
                      text, re.DOTALL)
    assert match, "the managed block is missing from AGENTS.md"
    return re.sub(r"\s+", " ", match.group(1).lower())


def test_ask_question_field_carries_the_decision_not_the_report():
    """invariant: docs/decisions/ontoship-core.md#три фазы — the ask question
    field carries the decision, not the report; evidence stays in chat before
    the call, option descriptions carry consequences. The rule lives in the
    managed AGENTS.md block, the skill only points to it."""
    rule = _operator_rule()
    assert "поле вопроса несёт само решение" in rule
    assert "отчёт фактами и доказательства — в чате до вызова" in rule
    assert "следствие выбора, не свидетельства" in rule
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = re.sub(r"\s+", " ", body.lower())
    assert "текст оператору — по правилу из agents.md" in lowered


def test_agent_never_answers_for_the_operator():
    """invariant: docs/decisions/ontoship-core.md#три фазы — the agent never answers for the operator; silence is not consent."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = re.sub(r"\s+", " ", body.lower())
    assert "факты — работа агента" in lowered
    assert "сломал скилл" in lowered
    assert "молчание оператора — не согласие" in lowered


def test_slicing_handoff_follows_the_canon():
    """spec: docs/decisions/ontoship-core.md#три фазы — one ask question per ticket."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    assert "один вопрос на тикет" in body


def test_autonomous_flag_is_out_of_scope_for_v1():
    """spec: docs/plans/workflow-skills.md#Г1 — flag deferred."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = re.sub(r"\s+", " ", body.lower())
    assert "автономный режим" in lowered
    assert "вне рамок" in lowered


def test_frontier_asks_the_price_of_evidence():
    """spec: docs/plans/evidence-verification.md#Г5 — во фронтир входит
    вопрос «как каждый пункт будет доказываться и что будет дорого» — до
    написания спеки; дорогие пункты переформулируются или разрезаются на
    фронтире (решение 5). Проверяется по месту: фразы ищутся внутри раздела
    «Дерево дизайна и фронтир», не по всему телу скилла."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = re.sub(r"\s+", " ", _section(body, FRONTIER_HEADING).lower())
    for phrase in EVIDENCE_PHRASES:
        assert phrase in section, f"the phrase {phrase!r} is missing from the frontier section"
    assert EVIDENCE_CONTRADICTION not in section, \
        "the frontier section must not carry the contradicting wording"


def test_evidence_contract_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества — the
    contract check can fail: потеря вопроса, сдвиг момента, отрицание
    членства во фронтире и потеря императива красят контракт grilling
    (мутационные пробы)."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    no_price = text.replace("и что будет дорого", "и сколько это стоит", 1)
    assert no_price != text
    assert any("как каждый пункт будет доказываться" in error
               for error in _contract_errors(no_price))

    late = text.replace("до написания спеки", "после написания спеки", 1)
    assert late != text
    assert any("до написания спеки" in error for error in _contract_errors(late))

    no_member = text.replace("входит во фронтир", "не входит во фронтир", 1)
    assert no_member != text
    assert any("цена доказательства входит во фронтир" in error
               for error in _contract_errors(no_member))

    no_imperative = text.replace("Задайте вопрос", "Обсуди", 1)
    assert no_imperative != text
    assert any("задайте вопрос" in error for error in _contract_errors(no_imperative))


def test_spec_gets_a_control_read_before_the_plan_gate():
    """spec: docs/plans/evidence-verification.md#Г7 — контрольная вычитка
    спеки перед план-гейтом: носители шагов, условные решения, факты с
    первоисточником, командой и коммитом, без хардкода изменчивых счётчиков,
    противоречия между разделами (решение 7). Фразы ищутся внутри раздела
    «Готовность и выход», не по всему телу скилла."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = re.sub(r"\s+", " ", _section(body, EXIT_HEADING).lower())
    for phrase in PROOFREAD_PHRASES:
        assert phrase in section, \
            f"the phrase {phrase!r} is missing from the exit section"


def test_rounds_facts_name_primary_source():
    """spec: docs/plans/evidence-verification.md#Г7 — факты до раунда несут
    первоисточник, команду и коммит; ишью и закрытая спека — вход, а не
    доказательство; спорная классификация корпуса — вопрос оператору до
    план-гейта. Фразы ищутся внутри раздела «Раунды»."""
    text = SKILL.read_text("utf-8")
    body = _parse(text)[1]
    section = re.sub(r"\s+", " ", _section(body, FACTS_HEADING).lower())
    for phrase in FACTS_PHRASES:
        assert phrase in section, \
            f"the phrase {phrase!r} is missing from the rounds section"
    missing = _remove_phrase(text, "ишью и закрытая спека — вход, а не доказательство")
    assert missing != text
    assert any("rounds: missing fact phrase" in error
               for error in _contract_errors(missing))


def test_proofread_contract_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества — the
    contract check can fail: потеря названия шага, сдвиг момента, выпадение
    элемента перечня, отрицание требования, отказ от вычитки и перестановка
    шага после план-гейта красят контракт grilling (мутационные пробы)."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    no_step = text.replace("Контрольная вычитка", "Финальный просмотр", 1)
    assert no_step != text
    assert any("контрольная вычитка" in error
               for error in _contract_errors(no_step))

    late = text.replace("перед план-гейтом", "после план-гейта", 1)
    assert late != text
    assert any("перед план-гейтом" in error for error in _contract_errors(late))

    no_carriers = text.replace("Носители шагов", "Шаги", 1)
    assert no_carriers != text
    assert any("носители шагов" in error
               for error in _contract_errors(no_carriers))

    no_contradictions = re.sub(
        r"Противоречия между\s+разделами", "несостыковки", text, count=1)
    assert no_contradictions != text
    assert any("противоречия между разделами" in error
               for error in _contract_errors(no_contradictions))

    no_numbers = text.replace("Изменчивые числа", "Цифры", 1)
    assert no_numbers != text
    assert any("изменчивые числа" in error
               for error in _contract_errors(no_numbers))

    no_table = text.replace("команда/вывод", "команда", 1)
    assert no_table != text
    assert any("утверждение | первоисточник" in error
               for error in _contract_errors(no_table))

    no_read = text.replace("Перечитайте её целиком", "Не перечитывайте её", 1)
    assert no_read != text
    assert any("перечитайте её целиком" in error
               for error in _contract_errors(no_read))
    assert any("не перечитывай" in error
               for error in _contract_errors(no_read))

    unbounded = text.replace("Найденное правится до гейта; спека после гейта "
                             "меняется только\n  решением оператора.",
                             "Правки — после гейта, на усмотрение агента.", 1)
    assert unbounded != text
    assert any("правки — после гейта" in error
               for error in _contract_errors(unbounded))

    gate_first = text.replace("- **Контрольная вычитка",
                              "- **План-гейт:** (ранний дубль) — **Контрольная вычитка", 1)
    assert gate_first != text
    assert any("must precede the plan gate item" in error
               for error in _contract_errors(gate_first))


@pytest.mark.parametrize("root", (".dsh", ".zcode", ".qoder"))
def test_skill_names_no_harness_root(root: str):
    """invariant: docs/plans/review-config.md#ограничения — no harness-specific skill root in skill texts."""
    text = SKILL.read_text("utf-8")
    assert root not in text
    leaked = text + f"\nInstall into {root}/skills instead.\n"
    assert any(root in error for error in _contract_errors(leaked))


@pytest.mark.parametrize("term", FORBIDDEN)
def test_skill_omits_strict_profile_entities(term: str):
    """spec: docs/decisions/ontoship-core.md#вне умолчания — no strict profile."""
    text = SKILL.read_text("utf-8")
    assert not re.search(rf"\b{re.escape(term)}\b", text, re.IGNORECASE), \
        f"SKILL.md mentions the strict-profile entity {term!r}"


def test_contract_check_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества — the contract check rejects a missing phrase and a forbidden entity."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    missing_phrase = re.sub("дерево дизайна", "список идей", text, flags=re.IGNORECASE)
    assert missing_phrase != text
    assert any("дерево дизайна" in error for error in _contract_errors(missing_phrase))

    stuffed = re.sub(r"Текст\s+оператору\s+—\s+по\s+правилу\s+из\s+AGENTS\.md",
                     "Текст оператору — по старому блоку",
                     text, flags=re.IGNORECASE)
    assert stuffed != text
    assert any("текст оператору — по правилу из agents.md" in error
               for error in _contract_errors(stuffed))

    leaked_entity = text.replace("# Skill: grilling",
                                 "# Skill: grilling\n\nApparatus: challenger.", 1)
    assert leaked_entity != text
    assert any("challenger" in error for error in _contract_errors(leaked_entity))

    missing_name = "\n".join(line for line in text.splitlines()
                             if not line.startswith("name:"))
    assert missing_name != text
    assert any("name" in error for error in _contract_errors(missing_name))


# --- plan-gate ask form and the autonomy fence (plan-gate-ask ticket 01) ---

PLAN_GATE_SPEC = REPO / "docs" / "plans" / "plan-gate-ask.md"
ROUNDS_HEADING = "раунды"
SILENCE_SENTENCE = ("молчание оператора — не согласие: "
                    "интервью стоит, пока оператор не ответит")
FENCE_LEAD = ("правило проекта или памяти об автономии — "
              "«продолжай без ответа», «иди по рекомендации»")
FENCE_ANCHORS = (
    "не отменяет этой остановки",
    "не действует на раунды и план-гейт",
)
GATE_FORM_ANCHORS = (
    "утверждает оператор через ask-инструмент хоста",
    "условные решения спеки идут вариантами того же вопроса",
)


def _normalized(text: str) -> str:
    """Collapse every whitespace run; carriers wrap prose freely."""
    return " ".join(text.split())


def _spec_plan_gate_text() -> str:
    """Verbatim plan-gate text quoted in the unit spec («Готово» 1).

    The unit spec is durable and stays in docs/plans/, so reading it at
    run time is stable; archiving the plan would redden the form check
    — a known boundary, not an accident.
    """
    lines = PLAN_GATE_SPEC.read_text("utf-8").splitlines()
    start = next((i for i, line in enumerate(lines)
                  if line.lstrip().startswith("> **План-гейт:**")), None)
    if start is None:
        raise ValueError("spec: цитата «Готово» 1 не найдена в "
                         "docs/plans/plan-gate-ask.md")
    quoted = []
    for line in lines[start:]:
        stripped = line.strip()
        if not stripped.startswith(">"):
            break
        quoted.append(stripped[1:].strip())
    return _normalized(" ".join(quoted))


def _plan_gate_item_text(skill_text: str) -> str:
    """Full text of the «План-гейт» item, header included, or empty.

    Continuation lines are indented deeper than the item marker, so a
    nested sub-bullet smuggled under the item belongs to its text and
    cannot escape the verbatim check.
    """
    body = _parse(skill_text)[1]
    lines = _section(body, EXIT_HEADING).splitlines()
    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped.startswith("- **План-гейт:**"):
            continue
        indent = len(line) - len(line.lstrip())
        chunk = [stripped[len("- "):]]
        for follow in lines[i + 1:]:
            if not follow.strip() or follow.lstrip().startswith("#"):
                break
            if (len(follow) - len(follow.lstrip())) <= indent:
                break
            chunk.append(follow.strip())
        return _normalized(" ".join(chunk))
    return ""


def _needle_pattern(phrase: str) -> str:
    """Whitespace-flexible needle: carrier prose wraps phrases freely."""
    return r"\s+".join(re.escape(word) for word in phrase.split())


def _remove_phrase(text: str, phrase: str) -> str:
    """Drop every case-insensitive occurrence of phrase (mutation probe)."""
    return re.sub(_needle_pattern(phrase), "", text, flags=re.IGNORECASE)


def _replace_phrase(text: str, phrase: str, replacement: str) -> str:
    """Replace every case-insensitive occurrence of phrase."""
    return re.sub(_needle_pattern(phrase), replacement, text, flags=re.IGNORECASE)


def _gate_form_errors(skill_text: str) -> list[str]:
    """Plan-gate form errors: item text must equal the spec quote verbatim."""
    actual = _plan_gate_item_text(skill_text)
    if not actual:
        return ["exit: the plan-gate item marker «- **План-гейт:**» "
                "is not found in the exit section"]
    expected = _spec_plan_gate_text()
    if actual != expected:
        at = next((k for k, (x, y) in enumerate(zip(actual, expected))
                   if x != y), min(len(actual), len(expected)))
        return [f"exit: the plan-gate item text diverges from the spec "
                f"quote at char {at}: "
                f"carrier={actual[at:at + 40]!r} spec={expected[at:at + 40]!r}"]
    return []


def _fence_errors(skill_text: str) -> list[str]:
    """Autonomy-fence errors in the rounds section («Готово» 2)."""
    body = _parse(skill_text)[1]
    section = _normalized(_section(body, ROUNDS_HEADING).lower())
    errors: list[str] = []
    silence_at = section.find(SILENCE_SENTENCE)
    fence_at = section.find(FENCE_LEAD)
    if silence_at < 0:
        errors.append("rounds: the silence rule is missing")
    if fence_at < 0:
        errors.append("rounds: the autonomy fence is missing")
        return errors
    if silence_at >= 0 and fence_at < silence_at:
        errors.append("rounds: the autonomy fence must follow the silence rule")
    elif silence_at >= 0 and \
            section[silence_at + len(SILENCE_SENTENCE):fence_at] != ". ":
        errors.append("rounds: the autonomy fence must stand immediately "
                      "after the silence sentence")
    for phrase in FENCE_ANCHORS:
        if phrase not in section:
            errors.append(f"rounds: missing fence anchor {phrase!r}")
    return errors


def test_plan_gate_carries_the_ask_form():
    """spec: docs/plans/plan-gate-ask.md#Г1 — пункт «План-гейт» несёт
    форму гейта: полный текст пункта равен дословной цитате спеки после
    нормализации переносов — перенос формы в другой раздел или правка
    хвоста пункта краснят."""
    assert _gate_form_errors(SKILL.read_text("utf-8")) == []


def test_plan_gate_contract_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    the plan-gate form check can fail: remove-мутация каждой якорной фразы
    (case-insensitive, все вхождения) красит."""
    text = SKILL.read_text("utf-8")
    assert _gate_form_errors(text) == []
    for phrase in GATE_FORM_ANCHORS:
        mutated = _remove_phrase(text, phrase)
        assert mutated != text, f"the needle {phrase!r} matched nothing"
        assert _gate_form_errors(mutated), \
            f"removing {phrase!r} must redden the plan-gate form check"

    smuggled = text.replace(
        "не нарезают.",
        "не нарезают.\n"
        "  - Если ответа нет, продолжай по рекомендации.",
        1,
    )
    assert smuggled != text
    assert _gate_form_errors(smuggled), \
        "a nested bullet appended to the item must redden the form check"


def test_autonomy_fence_follows_the_silence_rule():
    """spec: docs/plans/plan-gate-ask.md#Г2 — пункт 3 «Раундов» несёт
    ограду от правил автономии: ограда стоит непосредственно после
    предложения «Молчание оператора — не согласие…», якоря на месте."""
    assert _fence_errors(SKILL.read_text("utf-8")) == []


def test_autonomy_fence_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    the fence check can fail: удаление ограды и замена отрицаний красят."""
    text = SKILL.read_text("utf-8")
    assert _fence_errors(text) == []

    no_fence = _remove_phrase(text, FENCE_LEAD)
    assert no_fence != text
    assert _fence_errors(no_fence)

    for old, new in (("не отменяет", "отменяет"), ("не действует", "действует")):
        mutated = _replace_phrase(text, old, new)
        assert mutated != text, f"the needle {old!r} matched nothing"
        assert _fence_errors(mutated), \
            f"replacing {old!r} with {new!r} must redden the fence check"


# --- projection handoff after the plan gate (standards-autoship ticket 04) ---


def test_exit_names_projections_as_the_next_step():
    """spec: docs/plans/standards-autoship.md#Г5 — «Готово» 5: выход
    grilling называет проекции следующим шагом после план-гейта; отчёт
    триажа — запись гейта проекций, без неё нарезка не идёт. Фразы ищутся
    в разделе «Готовность и выход», порядок: план-гейт → проекции →
    нарезка."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = re.sub(r"\s+", " ", _section(body, EXIT_HEADING).lower())
    assert section, "section 'Готовность и выход' is missing"
    for phrase in PROJECTION_PHRASES:
        assert phrase in section, \
            f"the phrase {phrase!r} is missing from the exit section"
    gate_at = section.find(PROOFREAD_GATE_ITEM)
    proj_at = section.find("следующий шаг после план-гейта")
    slice_at = section.find("затем нарезка")
    assert -1 < gate_at < proj_at < slice_at, \
        "the exit order must be plan gate, projections, slicing"


def test_projection_exit_contract_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    the projection handoff check can fail: remove-мутация каждой фразы,
    возврат прямой нарезки и снятого «критика после нарезки», перестановка
    проекций раньше план-гейта красят контракт grilling."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    for phrase in PROJECTION_PHRASES:
        mutated = _remove_phrase(text, phrase)
        assert mutated != text, f"the needle {phrase!r} matched nothing"
        assert any(f"missing projection phrase {phrase!r}" in error
                   for error in _contract_errors(mutated)), phrase

    direct_slicing = text.replace(
        "- Следующий шаг после план-гейта — проекционная валидация спеки (скилл\n"
        "  `critic`). Агент запускает её до нарезки, один прогон на юнит. Отчёт\n"
        "  триажа в папке юнита трекера — запись гейта проекций. Без неё нарезка\n"
        "  не идёт. Затем нарезка — по правилу канона:",
        "- Дальше нарезка — по правилу канона:", 1)
    assert direct_slicing != text
    errors = _contract_errors(direct_slicing)
    assert any("contradictory projection phrase 'дальше нарезка'" in error
               for error in errors), errors

    critic_back = text.replace("чем их поймают проекции до нарезки",
                               "чем их поймает критик после нарезки", 1)
    assert critic_back != text
    assert any(f"retired phrase '{RETIRED_CRITIC_PHRASE}'" in error
               for error in _contract_errors(critic_back))

    early = text.replace("- **План-гейт:**",
                         "- Проекции (ранний дубль): следующий шаг после "
                         "план-гейта.\n- **План-гейт:**", 1)
    assert early != text
    assert any("must follow the plan gate item" in error
               for error in _contract_errors(early))


def test_triviality_filter_contract():
    """spec: docs/decisions/ontoship-core.md#три фазы — решение 23
    (юнит team-profiles, носитель нормы — канон):
    grilling фильтрует тривиальные развилки в раундах — при полных
    требованиях агент решает их сам и называет выбор в спеке и отчёте,
    оператору идут только содержательные и необратимые решения; критерий
    тривиальности и ограждение «сомнение — оператору» на месте. Мутации:
    потеря каждой фразы фильтра, подмена ограждения и снятие называния
    выбора краснят контракт."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    body = _parse(text)[1]
    rounds = re.sub(r"\s+", " ", _section(body, TRIVIALITY_HEADING).lower())
    for phrase in TRIVIALITY_PHRASES:
        assert phrase in rounds, f"the phrase {phrase!r} left «Раунды»"

    for phrase in TRIVIALITY_PHRASES:
        mutated = _remove_phrase(text, phrase)
        assert mutated != text, f"the needle {phrase!r} matched nothing"
        assert any("missing triviality phrase" in error
                   for error in _contract_errors(mutated)), phrase

    for phrase, replacement in (
        ("сомнение в тривиальности — решение оператору",
         "сомнение в тривиальности — решает агент"),
        ("называет выбор в спеке и отчёте",
         "фиксирует выбор в спеке и отчёте"),
        ("при полных требованиях", "при любых требованиях"),
        ("агент разрешает сам по рекомендации", "агент решает молча"),
        ("фильтр не отменяет план-гейт и нарезку", "фильтр заменяет план-гейт"),
    ):
        mutated = _replace_phrase(text, phrase, replacement)
        assert mutated != text, phrase
        assert any("missing triviality phrase" in error
                   for error in _contract_errors(mutated)), \
            (phrase, _contract_errors(mutated))

    for phrase in TRIVIALITY_CONSISTENCY_PHRASES:
        mutated = _remove_phrase(text, phrase)
        assert mutated != text, phrase
        assert any("missing triviality consistency phrase" in error
                   for error in _contract_errors(mutated)), phrase

    mutated_desc = _replace_phrase(
        text, TRIVIALITY_DESCRIPTION_PHRASE, "решения принимает оператор")
    assert mutated_desc != text
    assert any("description lost the triviality filter clause" in error
               for error in _contract_errors(mutated_desc)), \
        _contract_errors(mutated_desc)


def test_spec_genre_contract_and_records_zones():
    """spec: docs/plans/dry-contract.md#Г1 — Г1: выход grilling отдаёт
    спеку жанра: контрактная зона (цель, готово, рамки, ограничения,
    контекст) + зона записей «Решения» (номер/решение/кто); хроника не
    пишется, даты решений — git. Мутации: снятие каждой якорной фразы
    краснит контракт."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    body = _parse(text)[1]
    exit_text = re.sub(r"\s+", " ", _section(body, EXIT_HEADING).lower())
    for phrase in GENRE_PHRASES:
        assert phrase in exit_text, f"the phrase {phrase!r} left the exit"
        mutated = _remove_phrase(text, phrase)
        assert mutated != text, f"the needle {phrase!r} matched nothing"
        assert any("missing genre phrase" in error
                   for error in _contract_errors(mutated)), phrase


def test_spec_items_carry_gotovo_ids() -> None:
    """spec: docs/plans/formal-convergence.md#Г2 — Г2: пункт «Готово»
    несёт ID «Г<n>», контрольная вычитка спеки идёт через `logika` с
    отчётом `00-logic-spec.md`; скилла нет — стоп."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    for needle in ("`Г<n>`", "00-logic-spec.md", "`logika`",
                   "скилла нет — стоп"):
        assert needle in body, f"missing {needle}"


# --- architectural boundaries and interface surfaces (specialist-roles-flow 01) ---

BOUNDARY_SECTION = "рамки спеки"
BOUNDARY_PHRASES = (
    "вложенные разделы «архитектурные границы» и «интерфейсные поверхности»",
    "группы изменений",
    "владельцев ответственности",
    "разрешённые связи",
    "общие части",
    "перечисляет публичные поверхности",
    "прямо фиксирует их отсутствие",
    "публичный api и внешние контракты",
    "архитектор решает технические споры внутри утверждённых границ",
    "новую публичную границу, исключение из неё и смену инварианта "
    "утверждает оператор",
    "размер модуля не критерий",
)


def _boundary_errors(text: str) -> list[str]:
    """The «Рамки спеки» section must name both nested sections and their
    composition; empty means the skill carries the boundary contract."""
    body = _parse(text)[1]
    section = re.sub(r"\s+", " ", _section(body, BOUNDARY_SECTION).lower())
    if not section:
        return ["boundary: the «Рамки спеки» section is missing"]
    return [f"boundary: missing phrase {phrase!r}"
            for phrase in BOUNDARY_PHRASES if phrase not in section]


def test_grilling_requires_boundary_and_interface_sections():
    """spec: docs/plans/specialist-roles-flow.md#Г1 — grilling требует в
    «Рамках» вложенные разделы «Архитектурные границы» (группы изменений,
    владельцы, разрешённые связи, общие части) и «Интерфейсные поверхности»
    (список или явное отсутствие); публичная граница — публичный API и
    внешние контракты; архитектор решает споры внутри утверждённых границ,
    оператор утверждает новую границу, исключение и смену инварианта;
    модули и методы заранее не назначаются, размер модуля не критерий.
    Мутации потери каждой фразы и возврата старого перечня краснят."""
    text = SKILL.read_text("utf-8")
    assert _boundary_errors(text) == []

    for phrase in BOUNDARY_PHRASES:
        mutated = _remove_phrase(text, phrase)
        assert mutated != text, f"the needle {phrase!r} matched nothing"
        assert _boundary_errors(mutated), \
            f"removing {phrase!r} must redden the boundary check"

    no_section = text.replace("## Рамки спеки", "## Рамки", 1)
    assert no_section != text
    assert _boundary_errors(no_section) == [
        "boundary: the «Рамки спеки» section is missing"]
