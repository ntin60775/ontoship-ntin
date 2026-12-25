"""Contract for the to-tickets skill (workflow-skills ticket 02).

The bundle must be discoverable as ``<root>/to-tickets/SKILL.md``, carry the
phase-2 slicing mechanism (tracer-bullet vertical slices, demo path, base-commit
criteria, blocking edges, comprehension check) and stay agent-invoked: invoked
right after the plan gate; the frontmatter carries no ``disable-model-invocation``.

spec: docs/plans/workflow-skills.md#Г2 — skills/to-tickets/SKILL.md
spec: docs/decisions/ontoship-core.md#три фазы — one ask question per ticket,
criteria fall on the base commit, no file:line anchors
spec: docs/plans/to-tickets-agent.md#Г3 — agent invocation: the frontmatter
carries no ``disable-model-invocation``; «Скилл вызывает агент» in the body
spec: docs/plans/evidence-verification.md#Г1 — every acceptance criterion
names an observable artifact and a spec-sourced expectation in both "Срезы"
and "Порядок"; a green test is a signal to read the artifact, not proof
spec: docs/plans/critic-consilium.md#Г6 — пункт 6: to-tickets проверяет
файл `tickets/<slug>/00-projection-report.md`, а не папку.
spec: docs/plans/standards-autoship.md#Г6 — «Готово» 6: to-tickets несёт
тикетные грани бывшего чек-листа критика (покрытость «Готово», рёбра,
демо-пути, падение критериев) как самопроверку основной сессии и проверяет
запись гейта проекций до нарезки; записи нет — остановка вопросом, тихий
пропуск невозможен. Инвариант evidence-verification «нарезка замыкается
критиком» выведен из эксплуатации решением 17 стандартов-автошипа: его тест
уходит тем же изменением (canon: docs/decisions/ontoship-core.md#одно
правило качества), снятые формулировки запуска критика под запретом
spec: docs/plans/understanding-check.md#Г1 — step 3 of "Порядок" is
a comprehension check: the agent asks about its own understanding of every
slice («Задумка тикета N, как я её понял: … Верно?», self-sufficient);
a mismatch sends the slice back for rewording before publication; the
retired quiz wording stays out of the skill and the runbook, and inside
this test lives only in mutation probes and the contract ban (решения 1–5)
spec: docs/plans/core-team-boundaries.md#Г3 — «Готово» 3, решение 3,
триаж G4: to-tickets заканчивается приёмкой нарезки и самопроверкой; шаг
«Передача в цепочку» и команда «орк-промт» сняты, актор — сессия
планирования;
снятый словарь передачи под запретом в теле, description и «Когда
использовать», самопроверка замыкает «Порядок»
spec: docs/plans/critic-canon.md#Г3 — Г3: шаг 1 проверяет не только
файл `00-projection-report.md`, но строку вердикта первого прохода:
«инварианты сохранены» — нарезка идёт; «инварианты задеты» без записанного
решения оператора названной формы — стоп вопросом; строки вердикта нет —
стоп вопросом; «принять риск» при «задеты» снятием не является; литерал
вердикта — в кросс-паритете с critic/SKILL.md; поведение нарезки
контрактным тестам не приписывается
invariant: docs/plans/review-config.md#ограничения — skill texts name no harness root
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "to-tickets" / "SKILL.md"
NAME_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
DESCRIPTION_MAX = 500
ANCHOR_RE = re.compile(r"\b[\w-]+(?:\.[\w-]+)+:\d+")
REQUIRED_PHRASES = (
    "вертикальные срезы",
    "демо-путь",
    "базовом коммите",
    "блокирующие рёбра",
    "каждый файл несёт демо-путь, критерии и блокирующие рёбра",
    "критерии нового поведения падают на базовом коммите",
    "критерии-инварианты зелёные на базе",
    "сверка понимания",
    "file:line",
    "что я могу показать",
    ".scratch/<slug>/issues/",
    "один вопрос на тикет",
    "принять как предложено",
    "одно решение",
    "текст оператору — по правилу из agents.md",
    # bundle reference with the guard phrase (bundle-references ticket 01)
    "../testing/references/quality-rule.md",
    "файл бандла — первоисточник",
    "проект переопределяет его документом `docs/reference/quality-rule.md`",
    "написал свой, берите его",
    "вызывает агент",
    "сигнал к чтению артефакта, не доказательство",
)
EVIDENCE_SECTIONS = ("Срезы", "Порядок")
EVIDENCE_SECTION_PHRASES = ("наблюдаемый артефакт", "ожидание из спеки")
CARRIERS_PHRASE = "вывод команды, строка лога, файл, живая проба"
GATE_FILE_PHRASE = ("проверьте запись гейта проекций: файл "
                    "`tickets/<slug>/00-projection-report.md`")
GATE_PHRASES = (
    "запись гейта проекций",
    GATE_FILE_PHRASE,
    "записи нет — остановка и вопрос оператору",
    "тихий пропуск гейта не делается",
    "скилл `critic`",
)
# critic-canon Г3: the projection gate check grows a verdict line. The literal
# lives in both carriers — the critic writes it, to-tickets reads it.
VERDICT_GATE_PHRASES = (
    "проверьте строку вердикта",
    "«инварианты сохранены» — нарезка идёт",
    "«инварианты задеты» — нужна запись решения оператора названной формы",
    "«изменение инварианта»",
    "«правка спеки»",
    "«принять риск» при «задеты» снятием не является",
    "строки вердикта нет — стоп и вопрос оператору",
)
VERDICT_LITERALS = ("инварианты сохранены", "инварианты задеты")
CRITIC_SKILL = REPO / "skills" / "critic" / "SKILL.md"
SELF_CHECK_PHRASES = (
    "самопроверка нарезки",
    "после приёмки последнего тикета нарезки",
    "гейт идёт механически",
    "каждый пункт закрыт критерием",
    "`validate_criteria.py --check`",
    "пишет `00-obligations.md`",
    "`00-logic-report.md`",
    "блокирующие рёбра отражают реальные зависимости",
    "демо-путь",
    "падают на базовом коммите",
)
SLICING_DECISION_PHRASES = (
    "не спрашивайте оператора, резать ли план",
    "оценка — работа агента",
)
GATE_CONTRADICTIONS = (
    "запись гейта не проверяется",
    "тихий пропуск допустим",
    "отчёт триажа в папке",
    "— только пример имени",
)
# core-team-boundaries 03 («Готово» 3, decision 3, triage G4): the handoff
# step and the «орк-промт» command left the core — the actor is the planning
# session. The retired vocabulary is banned across the
# skill: body, description and «Когда использовать»; the self-check closes
# «Порядок». «после приёмки нарезки и самопроверки» stays out of the ban:
# the self-check step legitimately names the slicing acceptance.
RETIRED_HANDOFF_PHRASES = (
    "передача в цепочку",
    "инициирующий промпт",
    "«стартовый промпт»",
    "команда «цепочка»",
    "адрес юнита",
    "указатель на состояние",
    "не пересказ состояния",
    "оператор переносит промпт",
    "новую корневую сессию оркестратора",
    "межсессионного messaging нет",
    "«орк-промт»",
    "генерирует промпт повторно",
)
CHECK_SECTION_PHRASES = (
    "сверка понимания",
    "как я её понял",
    "верно?",
)
CHECK_FORBIDDEN_PHRASES = (
    "квиз перед публикацией",
    "что я увижу и где",
)
FORBIDDEN_PHRASES = (
    "нарезка — решение оператора",
    "проверяем на дереве",
    "файл проекта — первоисточник",
    "единственный источник",
    # retired user-invocation wording (to-tickets-agent): the skill is
    # agent-invoked right after the plan gate
    "вызывает пользователь",
    "вызванный пользователем скилл",
    "не запускай самостоятельно",
    # retired critic-trigger wording (standards-autoship decision 17):
    # the projection gate stands before slicing, the ticket facets live
    # in the slicing self-check
    "критик замыкает нарезку",
    "запуск критика до первого ship",
    "нарезка не закончена без критика",
    "критика запускает агент сам",
    "до первого ship",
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


def _sections(body: str) -> dict[str, str]:
    """Split the body into ``## `` sections keyed by heading text."""
    sections: dict[str, str] = {}
    current: str | None = None
    chunks: list[str] = []
    for line in body.splitlines():
        if line.startswith("## "):
            if current is not None:
                sections[current] = "\n".join(chunks)
            current = line[3:].strip()
            chunks = []
        elif current is not None:
            chunks.append(line)
    if current is not None:
        sections[current] = "\n".join(chunks)
    return sections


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
    if "disable-model-invocation" in fields:
        errors.append("frontmatter: disable-model-invocation must be absent — "
                      "the slicing follows the plan gate and is agent-invoked")
    if "вызывает пользователь" in description.lower():
        errors.append("frontmatter: description must call the agent "
                      "(«Скилл вызывает агент.»), not the user")
    if "орк-промт" in description:
        errors.append("frontmatter: description must not name the retired "
                      "command «орк-промт» (core-team-boundaries decision 3)")
    for phrase in RETIRED_HANDOFF_PHRASES:
        if phrase in description.lower():
            errors.append("frontmatter: description carries retired "
                          f"handoff phrase {phrase!r}")

    lowered = re.sub(r"\s+", " ", body.lower())
    for phrase in REQUIRED_PHRASES:
        if phrase not in lowered:
            errors.append(f"body: missing required phrase {phrase!r}")
    for phrase in FORBIDDEN_PHRASES:
        if phrase in lowered:
            errors.append(f"body: forbidden phrase {phrase!r}")
    for phrase in RETIRED_HANDOFF_PHRASES:
        if phrase in lowered:
            errors.append(f"body: forbidden retired handoff phrase {phrase!r}")
    sections = _sections(body)
    for title in EVIDENCE_SECTIONS:
        if title not in sections:
            errors.append(f"body: missing section {title!r}")
            continue
        section = re.sub(r"\s+", " ", sections[title].lower())
        for phrase in EVIDENCE_SECTION_PHRASES:
            if phrase not in section:
                errors.append(f"body: section {title!r} must require {phrase!r}")
    if "Срезы" in sections and CARRIERS_PHRASE not in re.sub(
            r"\s+", " ", sections["Срезы"].lower()):
        errors.append(f"body: section 'Срезы' must list the carriers "
                      f"({CARRIERS_PHRASE!r})")
    if "Порядок" in sections:
        sequence = re.sub(r"\s+", " ", sections["Порядок"].lower())
        for phrase in GATE_PHRASES:
            if phrase not in sequence:
                errors.append(f"body: section 'Порядок' must carry {phrase!r}")
        for phrase in VERDICT_GATE_PHRASES:
            if phrase not in sequence:
                errors.append(f"body: section 'Порядок' must carry {phrase!r}")
        for phrase in GATE_CONTRADICTIONS:
            if phrase in sequence:
                errors.append(f"body: section 'Порядок' carries "
                              f"contradictory phrase {phrase!r}")
        for phrase in SELF_CHECK_PHRASES:
            if phrase not in sequence:
                errors.append(f"body: section 'Порядок' must carry {phrase!r}")
        for phrase in SLICING_DECISION_PHRASES:
            if phrase not in sequence:
                errors.append(f"body: section 'Порядок' must carry {phrase!r}")
        gate_at = sequence.find("запись гейта проекций")
        offer_at = sequence.find("предложите срезы")
        if gate_at >= 0 and offer_at >= 0 and gate_at > offer_at:
            errors.append("body: the projection gate check must precede "
                          "the slicing offer")
        verdict_at = sequence.find("проверьте строку вердикта")
        if verdict_at >= 0 and offer_at >= 0 and verdict_at > offer_at:
            errors.append("body: the verdict check must precede "
                          "the slicing offer")
        publish_at = sequence.find("опубликуйте принятые тикеты")
        check_at = sequence.find("самопроверка нарезки")
        if publish_at >= 0 and check_at >= 0 and check_at < publish_at:
            errors.append("body: the slicing self-check must follow "
                          "the ticket publication")
        for phrase in CHECK_SECTION_PHRASES:
            if phrase not in sequence:
                errors.append(f"body: section 'Порядок' must carry {phrase!r}")
        for phrase in CHECK_FORBIDDEN_PHRASES:
            if phrase in sequence:
                errors.append(f"body: section 'Порядок' carries "
                              f"forbidden phrase {phrase!r}")
        # The self-check closes «Порядок»: a numbered step after it (the
        # retired handoff or anything else, bold title or not) reddens.
        starts = [m.start() for m in re.finditer(r"(?m)^\d+\.\s",
                                                 sections["Порядок"])]
        if not starts or "самопроверка нарезки" not in \
                sections["Порядок"][starts[-1]:].lower():
            errors.append("body: the slicing self-check must close 'Порядок'")
    when = sections.get("Когда использовать")
    if when is None:
        errors.append("body: missing section 'Когда использовать'")
    anchor = ANCHOR_RE.search(text)
    if anchor:
        errors.append(f"body: file:line anchor {anchor.group(0)!r}")
    # .zcode stays banned here: this skill names no channel roots.
    for root in (".dsh", ".zcode", ".qoder"):
        if root in text:
            errors.append(f"forbidden harness root {root!r}")
    return errors


def test_skill_is_a_discoverable_directory_bundle():
    """spec: docs/plans/workflow-skills.md#Г2 — skills/to-tickets/SKILL.md."""
    assert SKILL.is_file(), "the to-tickets skill is missing"
    fields, _ = _parse(SKILL.read_text("utf-8"))
    assert fields["name"] == "to-tickets"
    assert SKILL.parent.name == fields["name"], "bundle directory must match the skill name"
    assert 3 <= len(_unquote(fields["description"])) <= DESCRIPTION_MAX
    assert _contract_errors(SKILL.read_text("utf-8")) == []


def test_skill_is_agent_invoked():
    """spec: docs/plans/to-tickets-agent.md#Г3 — скилл вызывает агент:
    frontmatter без disable-model-invocation, description зовёт агента, тело
    несёт «Скилл вызывает агент» без снятых пользовательских формулировок;
    инвариант user-invoked выведен из эксплуатации, и его тест уходит тем же
    изменением (canon: docs/decisions/ontoship-core.md#одно правило
    качества)."""
    fields, body = _parse(SKILL.read_text("utf-8"))
    assert "disable-model-invocation" not in fields
    assert "вызывает агент" in _unquote(fields.get("description", ""))
    lowered = re.sub(r"\s+", " ", body.lower())
    assert "скилл вызывает агент" in lowered
    assert "вызывает пользователь" not in lowered
    assert "вызванный пользователем скилл" not in lowered
    assert "не запускай самостоятельно" not in lowered


def test_skill_carries_the_slicing_mechanism():
    """spec: docs/plans/workflow-skills.md#Г2 — slices, demo path;
    spec: docs/plans/understanding-check.md#Г1 — comprehension check."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = re.sub(r"\s+", " ", body.lower())
    for phrase in ("вертикальные срезы", "демо-путь", "базовом коммите",
                   "блокирующие рёбра", "сверка понимания",
                   "что я могу показать"):
        assert phrase in lowered, f"the slicing phrase {phrase!r} is missing"


def test_criteria_fall_on_the_base_commit():
    """spec: docs/decisions/ontoship-core.md#три фазы — criteria fail on base."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = re.sub(r"\s+", " ", body.lower())
    assert "падают на базовом коммите" in lowered
    assert "должен упасть" in lowered
    assert "проверяем на дереве" not in lowered
    assert "что я могу показать" in lowered


def test_no_file_line_anchors():
    """spec: docs/decisions/ontoship-core.md#три фазы — anchors rot."""
    text = SKILL.read_text("utf-8")
    assert ANCHOR_RE.search(text) is None, "the skill text carries a file:line anchor"
    assert "file:line" in text, "the rule against anchors must be stated"


def test_tickets_publish_location():
    """spec: docs/plans/workflow-skills.md#Г2 — .scratch or project tracker."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    assert ".scratch/<slug>/issues/" in body
    assert "tickets/<slug>/" in body
    assert "каждый файл несёт" in re.sub(r"\s+", " ", body.lower())


def test_slicing_handoff_follows_the_canon():
    """spec: docs/decisions/ontoship-core.md#три фазы — agent decides; one ask per ticket."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = re.sub(r"\s+", " ", body.lower())
    assert "решение о нарезке принимает агент" in lowered
    assert "нарезка — решение оператора" not in lowered
    for phrase in SLICING_DECISION_PHRASES:
        assert phrase in lowered, \
            f"the slicing-decision phrase {phrase!r} is missing"
    assert "один вопрос на тикет" in lowered
    assert "одно решение" in lowered
    assert "принять как предложено" in lowered
    assert "изменить формулировку" in lowered
    assert "режут план; тикет принимают или нет" in lowered


def test_criteria_carry_artifact_and_expectation():
    """spec: docs/plans/evidence-verification.md#Г1 — artifact + spec-sourced expectation in every criterion, in both sections."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    sections = _sections(body)
    for title in EVIDENCE_SECTIONS:
        section = re.sub(r"\s+", " ", sections.get(title, "").lower())
        assert section, f"section {title!r} is missing from the skill body"
        for phrase in EVIDENCE_SECTION_PHRASES:
            assert phrase in section, (
                f"section {title!r} lost the requirement {phrase!r}")
    slices = re.sub(r"\s+", " ", sections.get("Срезы", "").lower())
    assert CARRIERS_PHRASE in slices, "the carriers list is missing from 'Срезы'"
    lowered = re.sub(r"\s+", " ", body.lower())
    assert "сигнал к чтению артефакта, не доказательство" in lowered


def test_step_three_is_a_comprehension_check():
    """spec: docs/plans/understanding-check.md#Г1 — шаг 3 «Порядка» —
    сверка понимания: вопрос агента о собственном понимании каждого среза,
    самодостаточный; фразы ищутся в разделе «Порядок», не по всему телу."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = re.sub(r"\s+", " ", _sections(body).get("Порядок", "").lower())
    assert section, "section 'Порядок' is missing from the skill body"
    for phrase in CHECK_SECTION_PHRASES:
        assert phrase in section, f"the phrase {phrase!r} is missing from 'Порядок'"
    for phrase in CHECK_FORBIDDEN_PHRASES:
        assert phrase not in section, (
            f"the retired phrase {phrase!r} survives in 'Порядок'")


def _step_three_block(text: str) -> str:
    """Return the full step-3 block inside «Порядок»: the ``3. `` line and
    its continuation lines, up to the next numbered step. A ``3. `` line
    elsewhere in the skill must not steer a probe."""
    lines = text.splitlines()
    order = next(i for i, line in enumerate(lines) if line == "## Порядок")
    start = next(i for i in range(order + 1, len(lines))
                 if lines[i].startswith("3. "))
    end = next(i for i in range(start + 1, len(lines))
               if re.match(r"\d+\. ", lines[i]))
    return "\n".join(lines[start:end])


def test_comprehension_check_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества — the
    contract check can fail: возврат «квиза», потеря «как я её понял»
    и удаление шага 3 красят контракт to-tickets (мутационные пробы,
    решение 4 understanding-check)."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    # The full retired step text carries both forbidden phrases; planting it
    # back must trip the ban, not just the missing-phrase check.
    old_step = (
        "3. Квиз перед публикацией: два-три проверочных вопроса оператору "
        "о срезах и\n"
        "   рёбрах; среди них — «что я увижу и где»: какой артефакт покажет "
        "тикет и где\n"
        "   его читать; расхождение в понимании — возврат в `grilling`."
    )
    quiz_back = text.replace(_step_three_block(text), old_step, 1)
    assert quiz_back != text
    assert any("must carry 'сверка понимания'" in error
               for error in _contract_errors(quiz_back))
    assert any("forbidden phrase 'квиз перед публикацией'" in error
               for error in _contract_errors(quiz_back))
    assert any("forbidden phrase 'что я увижу и где'" in error
               for error in _contract_errors(quiz_back))

    no_phrase = text.replace("как я её понял", "как он задуман", 1)
    assert no_phrase != text
    assert any("must carry 'как я её понял'" in error
               for error in _contract_errors(no_phrase))

    no_step = text.replace(_step_three_block(text) + "\n", "", 1)
    assert no_step != text
    errors = _contract_errors(no_step)
    assert any("must carry 'сверка понимания'" in error for error in errors)
    assert any("must carry 'как я её понял'" in error for error in errors)
    assert any("must carry 'верно?'" in error for error in errors)


def test_evidence_contract_can_fail():
    """invariant: docs/plans/evidence-verification.md#критерии-готовности — losing the artifact requirement or a section fails the contract."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    # The phrase may be wrapped across lines in «Срезы»; mutating the word
    # itself kills the requirement after whitespace normalisation.
    no_artifact = text.replace("наблюдаемый", "обычный", 1)
    assert no_artifact != text
    assert any("section 'Срезы' must require 'наблюдаемый артефакт'" in error
               for error in _contract_errors(no_artifact))

    # The same requirement must be catchable when it dies in «Порядок» too.
    no_artifact_anywhere = text.replace("наблюдаемый", "обычный")
    assert no_artifact_anywhere != no_artifact
    assert any("section 'Порядок' must require 'наблюдаемый артефакт'" in error
               for error in _contract_errors(no_artifact_anywhere))

    no_section = text.replace("## Порядок", "## Ход работы", 1)
    assert no_section != text
    assert any("missing section 'Порядок'" in error
               for error in _contract_errors(no_section))


def test_projection_gate_is_checked_before_slicing():
    """spec: docs/plans/standards-autoship.md#Г6 — «Готово» 6: to-tickets
    проверяет запись гейта проекций до нарезки; записи нет — остановка
    вопросом, тихий пропуск невозможен. Фразы ищутся в разделе «Порядок»,
    проверка гейта стоит раньше предложения срезов."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = re.sub(r"\s+", " ", _sections(body).get("Порядок", "").lower())
    assert section, "section 'Порядок' is missing from the skill body"
    for phrase in GATE_PHRASES:
        assert phrase in section, f"the phrase {phrase!r} is missing from 'Порядок'"
    for phrase in GATE_CONTRADICTIONS:
        assert phrase not in section, \
            f"the contradictory phrase {phrase!r} survives in 'Порядок'"
    gate_at = section.find("запись гейта проекций")
    offer_at = section.find("предложите срезы")
    assert -1 < gate_at < offer_at, \
        "the gate check must stand before the slicing offer"


def test_slicing_carries_the_self_check():
    """spec: docs/plans/standards-autoship.md#Г6 — «Готово» 6: тикетные
    грани бывшего чек-листа критика (покрытость «Готово» по носителям,
    рёбра, демо-пути, падение критериев) — самопроверка основной сессии
    после приёмки последнего тикета нарезки (решение 17). Формулировки
    покрытости «по носителям, названным в строках» и «новых спек»
    унаследованы от evidence-verification (решение 2) и перенесены сюда
    решением 17 — источник фраз шире, чем «Готово» 6."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = re.sub(r"\s+", " ", _sections(body).get("Порядок", "").lower())
    assert section, "section 'Порядок' is missing from the skill body"
    for phrase in SELF_CHECK_PHRASES:
        assert phrase in section, f"the phrase {phrase!r} is missing from 'Порядок'"
    publish_at = section.find("опубликуйте принятые тикеты")
    check_at = section.find("самопроверка нарезки")
    assert -1 < publish_at < check_at, \
        "the self-check must follow the ticket publication"


def test_gate_and_self_check_contract_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    the contract check can fail: потеря проверки гейта, ослабление
    остановки, возврат критик-триггера и перенос самопроверки раньше
    публикации красят контракт to-tickets (мутационные пробы)."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    no_gate = text.replace("проверьте запись гейта проекций",
                           "прочитай спеку ещё раз", 1)
    assert no_gate != text
    assert any("must carry 'запись гейта проекций'" in error
               for error in _contract_errors(no_gate))

    folder = re.sub(
        r"проверьте запись гейта проекций: файл\s+`tickets/<slug>/"
        r"00-projection-report\.md`",
        "проверь запись гейта проекций в папке юнита трекера: "
        "`tickets/<slug>/00-projection-report.md` — только пример имени",
        text, count=1)
    assert folder != text
    assert any("must carry" in error for error in _contract_errors(folder))

    silent = text.replace("Тихий пропуск гейта не делается",
                          "Тихий пропуск допустим", 1)
    assert silent != text
    errors = _contract_errors(silent)
    assert any("тихий пропуск гейта не делается" in error for error in errors)
    assert any("contradictory phrase 'тихий пропуск допустим'" in error
               for error in errors)

    no_stop = text.replace("Записи нет — остановка и\n   вопрос оператору",
                           "Записи нет — продолжай", 1)
    assert no_stop != text
    assert any("записи нет — остановка и вопрос оператору" in error
               for error in _contract_errors(no_stop))

    critic_back = text.replace(
        "6. **Самопроверка нарезки.**",
        "6. **Критик замыкает нарезку.** Нарезка не закончена без критика; "
        "запуск критика до первого ship; критика запускает агент сам. "
        "**Самопроверка нарезки.**", 1)
    assert critic_back != text
    errors = _contract_errors(critic_back)
    for phrase in ("критик замыкает нарезку",
                   "нарезка не закончена без критика",
                   "запуск критика до первого ship",
                   "критика запускает агент сам"):
        assert any(f"forbidden phrase {phrase!r}" in error
                   for error in errors), (phrase, errors)

    no_carriers = text.replace("Каждый пункт закрыт критерием",
                               "по тикетам", 1)
    assert no_carriers != text
    assert any("каждый пункт закрыт критерием" in error
               for error in _contract_errors(no_carriers))

    early_check = text.replace(
        "2. Предложите срезы",
        "2. Самопроверка нарезки (ранний дубль): после приёмки последнего "
        "тикета нарезки.\n2. Предложи срезы", 1)
    assert early_check != text
    assert any("self-check must follow" in error
               for error in _contract_errors(early_check))


def _drop_phrase(text: str, phrase: str) -> str:
    """Remove every occurrence of a phrase regardless of case and internal
    line wrapping, keeping the line structure (section headings survive)."""
    pattern = re.escape(phrase).replace("\\ ", r"\s+")
    return re.sub(pattern, "", text, flags=re.IGNORECASE)


@pytest.mark.parametrize("phrase", GATE_PHRASES + SELF_CHECK_PHRASES)
def test_every_gate_and_self_check_phrase_has_a_failing_probe(phrase: str) -> None:
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    removing any gate or self-check phrase, however short, reddens the
    «Порядок» contract (зацепка P3-2 ревью-панели тикета 04)."""
    text = SKILL.read_text("utf-8")
    mutated = _drop_phrase(text, phrase)
    assert mutated != text, f"the mutation must remove {phrase!r}"
    errors = _contract_errors(mutated)
    assert any(f"must carry {phrase!r}" in error for error in errors), errors


@pytest.mark.parametrize("phrase", SLICING_DECISION_PHRASES)
def test_every_slicing_decision_phrase_has_a_failing_probe(phrase: str) -> None:
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    removing the prohibition on the meta-question «резать ли план» reddens
    the «Порядок» contract (усиление по анализу отклонения review-output,
    tickets/review-output/00-process-note.md)."""
    text = SKILL.read_text("utf-8")
    mutated = _drop_phrase(text, phrase)
    assert mutated != text, f"the mutation must remove {phrase!r}"
    errors = _contract_errors(mutated)
    assert any(f"must carry {phrase!r}" in error for error in errors), errors


def test_slicing_ends_with_the_self_check():
    """spec: docs/plans/core-team-boundaries.md#Г3 — «Готово» 3, решение 3,
    триаж G4: to-tickets заканчивается приёмкой нарезки и самопроверкой;
    шаг «Передача в цепочку» и команда «орк-промт» сняты, актор — сессия
    планирования.
    Снятый словарь отсутствует в теле, description и «Когда использовать»;
    самопроверка — финальный шаг «Порядка»."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    fields, body = _parse(text)
    lowered = re.sub(r"\s+", " ", body.lower())
    for phrase in RETIRED_HANDOFF_PHRASES:
        assert phrase not in lowered, \
            f"the retired handoff phrase {phrase!r} survives in the body"
    description = _unquote(fields["description"]).lower()
    for phrase in RETIRED_HANDOFF_PHRASES:
        assert phrase not in description, \
            f"the retired phrase {phrase!r} survives in the description"
    when = re.sub(
        r"\s+", " ", _sections(body).get("Когда использовать", "").lower())
    assert "орк-промт" not in when
    assert "инициирующий промпт" not in when
    section = _sections(body).get("Порядок", "")
    starts = [m.start() for m in re.finditer(r"(?m)^\d+\.\s", section)]
    assert starts and "самопроверка нарезки" in section[starts[-1]:].lower(), \
        "the slicing self-check must close «Порядок»"


def test_retired_handoff_contract_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    the retired-handoff ban can fail: возврат шага «Передача в цепочку»,
    команды «орк-промт» в description и «Когда использовать», шаг после
    самопроверки красят контракт to-tickets (мутационные пробы)."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    step_back = text.replace(
        "## Честность",
        "7. **Передача в цепочку.** После приёмки нарезки и самопроверки "
        "сессия планирования генерирует инициирующий промпт оркестратора "
        "и пишет его в continue.md.\n\n## Честность", 1)
    assert step_back != text
    errors = _contract_errors(step_back)
    assert any("forbidden retired handoff phrase 'передача в цепочку'" in error
               for error in errors), errors
    assert any("must close 'Порядок'" in error for error in errors), errors

    description_back = text.replace(
        "Скилл вызывает агент.\"",
        "Скилл вызывает агент. Команда «орк-промт» генерирует промпт.\"", 1)
    assert description_back != text
    assert any("description must not name the retired command" in error
               for error in _contract_errors(description_back))

    when_back = text.replace(
        "- Фронтир пуст,",
        "- Оператор дал команду «орк-промт»: сгенерируй инициирующий "
        "промпт оркестратора.\n- Фронтир пуст,", 1)
    assert when_back != text
    errors = _contract_errors(when_back)
    assert any("forbidden retired handoff phrase '«орк-промт»'" in error
               for error in errors), errors
    assert any("forbidden retired handoff phrase 'инициирующий промпт'" in error
               for error in errors), errors

    late_step = text.replace(
        "## Честность",
        "7. **Хвост после самопроверки.** Ещё один шаг.\n\n## Честность", 1)
    assert late_step != text
    assert any("must close 'Порядок'" in error
               for error in _contract_errors(late_step))

    # A plain (non-bold) tail step is caught too (panel 03).
    plain_tail = text.replace(
        "## Честность",
        "7. Хвост после самопроверки. Ещё один шаг.\n\n## Честность", 1)
    assert plain_tail != text
    assert any("must close 'Порядок'" in error
               for error in _contract_errors(plain_tail))

    # The description runs through the same ban (panel 03).
    description_phrase = text.replace(
        "Скилл вызывает агент.\"",
        "Скилл вызывает агент. Инициирующий промпт оркестратора.\"", 1)
    assert description_phrase != text
    assert any("description carries retired handoff phrase "
               "'инициирующий промпт'" in error
               for error in _contract_errors(description_phrase))


@pytest.mark.parametrize("phrase", RETIRED_HANDOFF_PHRASES)
def test_every_retired_handoff_phrase_is_banned(phrase: str) -> None:
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    planting any retired handoff phrase back into the body reddens the
    contract (the same guard the gate and self-check phrases carry)."""
    text = SKILL.read_text("utf-8")
    mutated = text + "\n" + phrase + "\n"
    errors = _contract_errors(mutated)
    assert any(f"forbidden retired handoff phrase {phrase!r}" in error
               for error in errors), errors


@pytest.mark.parametrize("root", (".dsh", ".zcode", ".qoder"))
def test_skill_names_no_harness_root(root: str):
    """invariant: docs/plans/review-config.md#ограничения — no harness-specific skill root in skill texts."""
    text = SKILL.read_text("utf-8")
    assert root not in text
    leaked = text + f"\nInstall into {root}/skills instead.\n"
    assert any(root in error for error in _contract_errors(leaked))


def test_contract_check_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества — the
    contract check rejects a planted ``disable-model-invocation`` flag, a lost
    agent-invocation anchor, a retired user-invocation wording, an anchor,
    and regressions."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    planted = text.replace("---\n", "---\ndisable-model-invocation: true\n", 1)
    assert planted != text
    assert any("disable-model-invocation must be absent" in error
               for error in _contract_errors(planted))

    # Case-insensitive, every occurrence: the spec's «Ограничения» — the
    # probe must not survive a register change in the carrier.
    no_agent = _body_mutated_ci(text, "вызывает агент")
    assert any("вызывает агент" in error
               for error in _contract_errors(no_agent))

    user_back = _body_mutated(
        text,
        "Скилл вызывает агент: нарезка идёт ask-проходом после план-гейта "
        "и гейта проекций.",
        "Скилл вызывает пользователь; модель его не вызывает.")
    errors = _contract_errors(user_back)
    assert any("forbidden phrase 'вызывает пользователь'" in error
               for error in errors)
    assert any("missing required phrase 'вызывает агент'" in error
               for error in errors)

    bullet_back = text.replace(
        "## Когда использовать",
        "## Когда использовать\n\n"
        "- Не запускай самостоятельно: frontmatter несёт флаг.", 1)
    assert bullet_back != text
    assert any("forbidden phrase 'не запускай самостоятельно'" in error
               for error in _contract_errors(bullet_back))

    anchored = text.replace("## Срезы", "## Срезы\n\nСмотри `skills/kb-search/gitmark.py:42`.", 1)
    assert anchored != text
    assert any("gitmark.py:42" in error for error in _contract_errors(anchored))

    missing_name = "\n".join(line for line in text.splitlines()
                             if not line.startswith("name:"))
    assert missing_name != text
    assert any("name" in error for error in _contract_errors(missing_name))

    operator_decides = text.replace("Решение о нарезке принимает агент",
                                    "Нарезка — решение оператора", 1)
    assert operator_decides != text
    assert any("нарезка — решение оператора" in error
               for error in _contract_errors(operator_decides))

    weakened = text.replace("такой критерий должен упасть",
                            "такой критерий проверяем на дереве", 1)
    assert weakened != text
    assert any("проверяем на дереве" in error
               for error in _contract_errors(weakened))

    unbounded = text.replace("одно решение",
                             "выдержка любой длины", 1)
    assert unbounded != text
    assert any("одно решение" in error
               for error in _contract_errors(unbounded))


def test_artifact_rule_comes_from_the_testing_bundle():
    """spec: docs/plans/bundle-references.md#Г1 — «Артефакт и ожидание»
    ведёт в references/ бандла testing (../testing/references/quality-rule.md)
    с guard-фразой: файл бандла — первоисточник, проект переопределяет его
    документом docs/reference/quality-rule.md — написал свой, бери его.
    Проектный носитель v0.3.0 из среза убран."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = re.sub(r"\s+", " ", body.lower())
    assert "../testing/references/quality-rule.md" in lowered
    assert "файл бандла — первоисточник" in lowered
    assert "проект переопределяет его документом " \
           "`docs/reference/quality-rule.md`" in lowered
    assert "написал свой, берите его" in lowered
    assert "docs/reference/testing.md" not in lowered


def _body_mutated(text: str, old: str, new: str, count: int = 1) -> str:
    """Replace in a whitespace-normalized body, frontmatter intact: a probe
    that survives any reflow of the carrier. count=-1 hits every occurrence —
    a phrase the carrier repeats (the guard now lives in two blocks)."""
    body = _parse(text)[1]
    flat = re.sub(r"\s+", " ", body)
    mutated = flat.replace(old, new, count)
    assert mutated != flat, "the mutation must change the body"
    return text.replace(body, mutated, 1)


def _body_mutated_ci(text: str, old: str) -> str:
    """Remove every case variant of a phrase from the whitespace-normalized
    body (frontmatter intact): the spec's «case-insensitive, все вхождения»."""
    body = _parse(text)[1]
    flat = re.sub(r"\s+", " ", body)
    mutated = re.sub(re.escape(old), "", flat, flags=re.IGNORECASE)
    assert mutated != flat, "the mutation must change the body"
    return text.replace(body, mutated, 1)


def test_reference_guard_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    the contract rejects a lost bundle reference, a lost guard phrase, a
    priority inversion, an only-source claim and a renamed override doc."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    no_ref = text.replace("../testing/references/quality-rule.md",
                          "../testing/references/absent-rule.md")
    assert no_ref != text
    assert any("../testing/references/quality-rule.md" in error
               for error in _contract_errors(no_ref))

    no_guard = _body_mutated(text, "написал свой, берите его", "проект решает сам",
                             count=-1)
    assert any("написал свой, берите его" in error
               for error in _contract_errors(no_guard))

    inverted = _body_mutated(text, "Файл бандла — первоисточник",
                             "Файл проекта — первоисточник")
    assert any("файл проекта — первоисточник" in error
               for error in _contract_errors(inverted))

    only_source = _body_mutated(text, "Файл бандла — первоисточник",
                                "Файл бандла — единственный источник")
    assert any("единственный источник" in error
               for error in _contract_errors(only_source))

    renamed = _body_mutated(text, "docs/reference/quality-rule.md",
                            "docs/reference/review-panel.md")
    assert any("проект переопределяет его документом "
               "`docs/reference/quality-rule.md`" in error
               for error in _contract_errors(renamed))


def test_criteria_table_shape() -> None:
    """spec: docs/plans/formal-convergence.md#Г3 — Г3: таблица
    «Критерии приёмки» с шестью полями, самопроверка валидатором и
    логическим гейтом, стоп без `logika`;
    spec: docs/plans/criteria-class-and-runner.md#Г3 — Г3: поле `вид`,
    формы `pytest`, `probe`, `run`, фразы требований по виду и фраза
    описания о проверке на базе и мутациях по виду."""
    fields, body = _parse(SKILL.read_text("utf-8"))
    for needle in ("Критерии\n  приёмки", "`К<n>.<m>`", "`проверяет`",
                   "`вид`", "`артефакт`", "`проверка`", "`ожидание`",
                   "`spec`", "`invariant`", "`target`", "`strengthen`",
                   "`run <команда>`", "`validate_criteria.py --check`",
                   "`00-obligations.md`", "`00-logic-report.md`", "`logika`"):
        assert needle in body, f"missing {needle}"
    flat = re.sub(r"\s+", " ", body)
    for needle in ("`pytest <путь>::<тест>`", "`probe <путь>`",
                   "`run <команда>`"):
        assert needle in flat, f"missing form {needle}"
    for phrase in (
            "`spec` и `target` требуют `падает на базовом коммите`",
            "`invariant` требует `зелёный на базе` и `падает на "
            "мутационной пробе`",
            "`strengthen` требует `зелёный регресс` и `падает на "
            "мутации ожидания`"):
        assert phrase in flat, f"missing expectation phrase {phrase}"
    description = _unquote(fields.get("description", ""))
    assert "критериями с проверкой на базе и мутациями по виду" in description


def test_runbook_checklist_lines() -> None:
    """spec: docs/plans/continue-removal.md#Г9 — «Готово» Г9: чек-лист
    фазовых переходов живёт в бандле ship — четыре записи гейтов и триггер
    `--closure`; файл состояния его больше не несёт."""
    phases = (REPO / "skills" / "ship" / "references" / "method-phases.md")
    text = phases.read_text("utf-8")
    for needle in ("`00-logic-spec.md`", "`00-obligations.md`",
                   "`00-logic-report.md`", "`00-closure.md`",
                   "логическая вычитка `logika`",
                   "перед закрытием юнита — `validate_criteria.py --closure`"):
        assert needle in text, f"missing {needle}"


def test_verdict_gate_branches() -> None:
    """spec: docs/plans/critic-canon.md#Г3 — Г3: шаг 1 проверяет строку
    вердикта первого прохода: «инварианты сохранены» — нарезка идёт;
    «инварианты задеты» без записанного решения оператора названной формы
    («изменение инварианта» или «правка спеки») — стоп вопросом; строки
    вердикта нет — стоп вопросом; «принять риск» при «задеты» снятием не
    является. Проверка вердикта стоит до предложения срезов. Пины красны на
    базовом коммите по отсутствию веток."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = re.sub(r"\s+", " ", _sections(body).get("Порядок", "").lower())
    assert section, "section 'Порядок' is missing from the skill body"
    for phrase in VERDICT_GATE_PHRASES:
        assert phrase in section, (
            f"the verdict phrase {phrase!r} is missing from 'Порядок'")
    verdict_at = section.find("проверьте строку вердикта")
    offer_at = section.find("предложите срезы")
    assert -1 < verdict_at < offer_at, (
        "the verdict check must stand before the slicing offer")


def _verdict_parity_errors(carriers: tuple[tuple[str, str], ...]) -> list[str]:
    """Literal parity of the verdict: every carrier carries both literals."""
    return [f"{name} lost the verdict literal {literal!r}"
            for name, text in carriers for literal in VERDICT_LITERALS
            if literal not in re.sub(r"\s+", " ", text.lower())]


def test_verdict_literal_parity() -> None:
    """spec: docs/plans/critic-canon.md#Г3 — Г3: литерал вердикта один на
    оба носителя — critic/SKILL.md пишет, to-tickets/SKILL.md читает;
    кросс-паритет по обоим литералам."""
    carriers = (("critic", CRITIC_SKILL.read_text("utf-8")),
                ("to-tickets", SKILL.read_text("utf-8")))
    assert _verdict_parity_errors(carriers) == []


def test_verdict_literal_parity_can_fail() -> None:
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    the parity check reddens when either carrier renames the literal;
    probes mutate the carrier texts in memory."""
    carriers = (("critic", CRITIC_SKILL.read_text("utf-8")),
                ("to-tickets", SKILL.read_text("utf-8")))
    assert _verdict_parity_errors(carriers) == []

    critic = _drop_phrase(CRITIC_SKILL.read_text("utf-8"),
                          "инварианты сохранены")
    errors = _verdict_parity_errors((("critic", critic), carriers[1]))
    assert any("critic lost" in error for error in errors), errors

    tickets = _drop_phrase(SKILL.read_text("utf-8"), "инварианты задеты")
    errors = _verdict_parity_errors((carriers[0], ("to-tickets", tickets)))
    assert any("to-tickets lost" in error for error in errors), errors


def test_verdict_gate_can_fail() -> None:
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    the verdict gate check can fail: «задеты» без решения, «принять риск»
    как снятие, отсутствие вердикта и потеря ветки «сохранены» краснят
    контракт to-tickets (мутационные пробы, решение Г3)."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    no_resolution = _drop_phrase(
        text, "нужна запись решения оператора названной формы")
    errors = _contract_errors(no_resolution)
    assert any("«инварианты задеты» — нужна запись решения оператора "
               "названной формы" in error for error in errors), errors

    risk_as_resolution = _drop_phrase(
        text, "«принять риск» при «задеты» снятием не является")
    errors = _contract_errors(risk_as_resolution)
    assert any("«принять риск» при «задеты» снятием не является" in error
               for error in errors), errors

    no_absent_branch = _drop_phrase(
        text, "Строки вердикта нет — стоп и вопрос оператору")
    errors = _contract_errors(no_absent_branch)
    assert any("строки вердикта нет — стоп и вопрос оператору" in error
               for error in errors), errors

    no_saved_branch = _drop_phrase(
        text, "«инварианты сохранены» — нарезка идёт")
    errors = _contract_errors(no_saved_branch)
    assert any("«инварианты сохранены» — нарезка идёт" in error
               for error in errors), errors


@pytest.mark.parametrize("phrase", VERDICT_GATE_PHRASES)
def test_every_verdict_phrase_has_a_failing_probe(phrase: str) -> None:
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    removing any verdict phrase reddens the «Порядок» contract; the literal
    «инварианты сохранены» is pinned branch by branch."""
    text = SKILL.read_text("utf-8")
    mutated = _drop_phrase(text, phrase)
    assert mutated != text, f"the mutation must remove {phrase!r}"
    errors = _contract_errors(mutated)
    assert any(f"must carry {phrase!r}" in error for error in errors), errors
