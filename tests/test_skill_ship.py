"""Contract for the ship skill (workflow-skills ticket 03, review-config
ticket 04, ship-isolation ticket 01, standards-autoship ticket 05).

The bundle must be discoverable as ``<root>/ship/SKILL.md`` and carry the
phase-3 single pass — worktree, implementation, proof tests, exactly one
review pass, dev/prod checks, the pack mechanical gates, merge — with stop
points read from the spec's «Ограничения» section, review yielding leads
instead of a convergence loop, and readiness independent of a remote: a local
commit in the target branch and a named sync gap, catch-up when the remote
appears later, never a faked PR.

Step one demands an isolated worktree unconditionally (ship-isolation
ticket 01): the phrase «изолированный worktree» lives in step 1 of the
«Один проход» section, and the permissive «или ветку» is forbidden
anywhere in the skill file, frontmatter included.

standards-autoship ticket 05 (decisions 10, 11, 15) flips the executor:
the frontmatter drops ``disable-model-invocation`` — model invocation
stays open; core-team-boundaries ticket 03 (decision 3) removes the
driver context lines: the core names the manual ``/ship`` channel and
keeps model invocation open; ticket
acceptance is automatic on the fully green contour (criteria proven, panel
after one fix pass without open P1/P2, dev/prod passed, pack gates green,
stop points passed), P3 is triaged in the same pass, anything open or a stop
is an operator question; the pass carries the pack mechanical-gate step
(configs-as-data executed by the core); the panel assembles from core and
pack roles, ``reviewer-code`` receives the standards sources in priority
order; an unavailable route stops the pass — no model fallback. The critic
gate becomes the projection gate (decision 16): the unit's first ship needs
the triage-report record.

The review pass runs as a specialists panel (review-config ticket 04): roles
from the active host layout run in parallel in one pass, the executor
deduplicates findings into one report; a role's input is its scope and
checklist, its output a verdict and findings with priorities and leads;
independence is artifacts, never the run's story. `spawn_role` hands out the
route; `roles_check` names the profile, the layout and a base-set or pack
role without a route before launch; that gap is named in the report, never a
silent skip.

spec: docs/plans/workflow-skills.md#Г3 — skills/ship/SKILL.md
spec: docs/plans/standards-autoship.md#Г3 — «Готово» 3 (часть ship), 8, 9:
model invocation, auto-acceptance, pack gates, core+pack panel
spec: docs/plans/standards-autoship.md#Г8 — решения 10, 11,
15, 16: зелёный контур автоприёмки, ship вызывает модель, гейт проекций
вместо критик-гейта
spec: docs/plans/core-team-boundaries.md#Г3 — «Готово» 3, решение 3:
контекстные строки ship о драйвере сняты, ручной канал /ship назван,
снятые формулировки драйвера под запретом
spec: docs/decisions/ontoship-core.md#три фазы — one pass, stop points from
«Ограничения», review gives leads
spec: docs/plans/review-config.md#Г4 — ship ведёт ревью панелью
spec: docs/plans/review-config.md#Г4 — панель один прогон,
пропущенная роль названа
spec: docs/plans/ship-isolation.md#Г1 — шаг 1 безусловный изолированный
worktree, «или ветку» запрещена во всём тексте скилла
spec: docs/plans/canon-section-in-bundles.md#Г2 — шапка ship называет
методную секцию своего бандла, не путь канона
spec: docs/plans/delegation-roles.md#Г5 — «Готово» Г5: правило
делегирования в ship; подмена «маршрут выбираешь сам» краснит
invariant: docs/decisions/ontoship-core.md#три фазы — one review pass, no convergence loop
invariant: docs/plans/review-config.md#ограничения — skill texts name no harness root
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

import test_canon_sync  # reuse: the panel-run anchors, not duplicated
import test_skill_init  # reuse: the managed block and its entry rules

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "ship" / "SKILL.md"
PANEL_FILE = REPO / "skills" / "ship" / "references" / "review-panel.md"
CANON = REPO / "docs" / "decisions" / "ontoship-core.md"
METHOD_MIRROR = REPO / "skills" / "ship" / "references" / "method-phases.md"
ORCHESTRATOR_SKILL = REPO / "skills" / "orchestrator" / "SKILL.md"
NAME_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
DESCRIPTION_MAX = 500
ANCHOR_RE = re.compile(r"\b[\w-]+(?:\.[\w-]+)+:\d+")
PASS_STEPS = ("**worktree", "**реализация", "**доказательные тесты",
              "**один прогон ревью", "**проверки dev и prod",
              "**механические гейты пака",
              "**статус готовности и рубеж юнита")
REQUIRED_PHRASES = (
    "один проход",
    "worktree",
    "доказательные тесты",
    "один прогон ревью",
    "зацепки, а не цикл сходимости",
    "p1/p2 исправьте в этом проходе",
    "p3 — не долг, а триаж",
    "остановитесь",
    "точки остановки",
    "раздела «ограничения» спеки",
    "dev-окружении",
    "prod-проверки",
    "git remote -v",
    "локальный коммит",
    "названный пробел",
    "не имитируй",
    "текст оператору — по правилу из agents.md",
    "docs/plans/<slug>.md",
    "references/method-phases.md",
    "три фазы",
    "ручной канал — команда `/ship`",
    "один тикет за запуск",
    "готовность прохода — коммит в целевой ветке",
    "входит в готовность",
    "недоступны (origin нет)",
    "догон",
)
FORBIDDEN_PHRASES = (
    "повторяй прогоны ревью",
    "до нуля находок",
    "создай pull request",
    "или ветку",
    "файл проекта — первоисточник",
    "единственный источник",
    # standards-autoship 05: the retired user-only invocation and the
    # unconditional acceptance ask (decisions 10, 11).
    "disable-model-invocation",
    "модель его не вызывает",
    "скилл вызывает только пользователь",
    "не запускай самостоятельно",
    "приёмка тикета идёт отдельным ask-вопросом",
    "критик-гейт",
    # core-team-boundaries 03 («Готово» 3, decision 3): the driver context
    # lines left the core; ship names the manual channel, model invocation
    # stays open via the absent disable-model-invocation flag.
    "в автономной цепочке",
    "без маршрута в активной раскладке не запускается",
    "назови её пропуск в отчёте",
    "молчаливая подмена не делается",
    "оркестратор передаёт тикет",
    "оркестратор ведёт тикеты",
    "скилл вызывает модель",
    # review-output 01: the old artifact menu is replaced by the holistic
    # scope of the role; its return reddens.
    "что читать (дифф, тикет, спека, тесты, доки)",
    # dry-contract Г4: the old unified input (one diff plus the same
    # artifacts for every role) must not return.
    "приложенные артефакты роли (тикет, спека, лог)",
)
PANEL_PHRASES = (
    "ревью-панель",
    "параллельно в одном прогоне",
    "один отчёт",
    "дедуплицируй",
    "вердикт",
    "приоритет",
    "зацепк",
    "артефакты",
    "не ход исполнения",
    "активная раскладка",
    "`spawn_role`",
    "`roles_check`",
    "маршрут отдаёт",
    "повторная проба",
    "затем остановка",
    "базового набора",
    "без пропуска и подмены",
    "references/review-panel.md",
    "справочник `references/review-panel.md`",
    "процедура запуска ролей — в том же `references/review-panel.md`",
    "файл бандла — первоисточник",
    "проект переопределяет его документом `docs/reference/review-panel.md`",
    "написал свой, берите его",
    "берите её оттуда",
)
# review-output 01: the panel contract of input and output lives inside the
# «Ревью-панель» section — a needle moved outside it must redden, so these are
# checked sectionally, not over the whole body.
PANEL_OUTPUT_PHRASES = (
    "область роли целиком",
    "git diff --name-only <база>..head",
    # dry-contract Г4: the role's area is its own domain by review-output,
    # not one unified diff with the same artifact list for every role.
    "у каждой роли своя область",
    "раздел «область» роли",
    "унифицированного набора «дифф плюс тикет, спека, лог» нет",
    "сухие структурированные находки",
    "зацепка ≤10 слов",
    "слова считаются только в зацепке",
    "без дословного эха",
    "цитата входа — дословная подстрока",
    "без развёрнутых абзацев",
    "одна строка: `p2 <файл:строка> — зацепка",
    "<принять | принять с находками | вернуть>",
    "пустая область",
    "роль не стартует",
    # a capacity refusal of the host pool waits for a slot — not a role
    # failure; the limit is read from the live profile.
    "`activation_limit_reached` — ожидание слота, не отказ роли",
    "лимит из живого профиля",
    # the aggregate is dry; the verdict stays the role's own output, and
    # auto-acceptance decides by P1/P2.
    "названные пропуски",
    "вердикт — выход самой роли",
    "в агрегат вердикт не входит",
    "автоприёмка решает по p1/p2",
)
# standards-autoship 05: the panel assembles from core and pack roles
# («Готово» 3); a role without a config section is a named gap for both.
ASSEMBLY_PHRASES = (
    "панель собирается из ролей ядра и ролей паков",
    ".agents/packs/",
    "чек-лист роли пака берётся из файла её манифеста",
    "маршрут роли назначает раскладка, не пак",
    "без маршрута в активной раскладке — остановка прохода и вопрос оператору",
    "без пропуска и подмены",
)
# standards-autoship 05, decision 10: the green contour of auto-acceptance.
AUTOSHIP_PHRASES = (
    "автоприёмка тикета на полном зелёном контуре",
    "без ask",
    "критерии приёмки закрыты доказательствами",
    "панель после одного раунда правок без незакрытых p1/p2",
    "проверки dev/prod пройдены",
    "механические гейты пака зелёные",
    "точки остановки спеки пройдены",
    "автоприёмка идёт до слияния; синхронизация — после зелёного шага",
    "пак без гейтов назван пробелом",
    "p3 не блокируют автоприёмку",
    "у каждой зацепки исход в этом проходе",
    "незакрытое или остановка — вопрос оператору",
    "tickets/<slug>/",
)
# standards-autoship 05, «Готово» 8: the mechanical-gate step of the pass.
GATE_STEP_PHRASES = (
    "конфиги-данные исполняет ядро",
    "run_gates.py",
    "без shell-интерпретации",
    "expect_exit",
    "прочитайте вывод каждого гейта",
    "шаг называет ноль",
    "красный гейт — находка",
    "повторный прогон гейтов — механическая проверка",
    "паков нет",
    "пак без гейтов",
    "не зелёный гейт",
)
# An unavailable role route stops the pass: no model fallback.
ROUTE_STOP_PHRASES = (
    "недоступная пара — остановка прохода и вопрос оператору",
    "одна повторная проба, затем остановка прохода",
    "«ревью провёл исполнитель» законным исходом не является",
)
# delegation-roles 05: the rule has two carriers — the managed init block and
# this skill; the route comes from `spawn_role`, never from the session.
DELEGATION_PHRASES = (
    "делегируйте только ролью из активной раскладки",
    "роли нет — остановка и вопрос оператору",
    "маршрут выбирает `spawn_role`, не сессия",
)
# The model-distinctness rule is retired: a role route may match the session
# model. Any return of the old wording reddens.
RETIRED_MODEL_RULE = (
    "независимость по умолчанию",
    "отличной от сессионной",
    "модель сессии",
    "модели сессии",
    "powered by",
    "не-сессионную модель",
    "автоприёмка на таком контуре не делается",
)
# standards-autoship 05, decision 8: reviewer-code standards input.
STANDARDS_PHRASES = (
    "источники стандартов в порядке приоритета",
    "канон > стандарты проекта > пак команды > пак стека > базовый документ",
    "источник называется во входе роли",
    "неразрешимый конфликт норм — вопрос оператору",
    "docs/reference/baseline-standards.md",
)
# standards-autoship 05, decision 16: the projection gate replaces the
# critic gate; the record is the triage report in the unit's tracker folder.
PROJECTION_GATE_PHRASES = (
    "гейт проекций",
    "до первого ship юнита",
    "записи гейта проекций",
    "отчёт триажа",
    "tickets/<slug>/",
    "запись прогона",
    "тихий пропуск гейта не делается",
)
# The DSH branch (dsh-adaptation ticket 01): spawn with an explicit route and
# effort in one message; routes are checked against the live host listing,
# generated role definitions are a ZCode-only step; the operator command is
# `/ship`; the worktree is `enter_worktree` — no `git worktree` fallback, an
# absent tool is a named environment gap.
DSH_COMMON_PHRASES = (
    "`spawn_role`",
    "spawn, не `subagent_fork`",
    "`roles_check`",
    "в одном сообщении",
)
DSH_SKILL_PHRASES = DSH_COMMON_PHRASES + (
    "активная раскладка",
    "`/ship`",
    "`enter_worktree`",
    "`exit_worktree`",
    "`git worktree`",
    "подмены командой `git worktree` нет",
    # a pool checkout is fresh: the gitignored skill root must be mirrored
    # after entering, or the pass loses the project skill catalog.
    "каталог скиллов проекта пропадает",
    "`mkdir -p .agents/skills`",
    "ln -sfn",
    "диф не пачкается",
    "сгенерированные определения ролей не нужны",
)
DSH_PANEL_PHRASES = DSH_COMMON_PHRASES + (
    "активной раскладки",
    "активный профиль",
    "дедуплицируется",
    "недоступная пара — остановка прохода и вопрос оператору",
    "одна повторная проба, затем остановка прохода",
    # review-output 01: the DSH block names the capacity refusal that waits
    # for a slot; the holistic input and dry output are named by the harnesses
    # DSH row (tests/test_review_roles.py).
    "`ACTIVATION_LIMIT_REACHED`",
    "ожидание слота",
    "лимит из живого профиля",
)
DSH_PANEL_HEADING = "### dsh — рабочий способ"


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


def _normalized_lower(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower())


def _document_body(text: str) -> str:
    """Body without frontmatter; a carrier may have none (method mirror)."""
    if text.startswith("---"):
        return _parse(text)[1]
    return text


def _pass_step_one(lowered: str) -> str:
    """Slice step 1 inside the «Один проход» section; empty when absent.

    Slicing is anchored to the section header so a phrase carried out of
    step 1 into the intro (even with a ``**Worktree`` marker there) is
    still caught as a loss. The text is whitespace-normalized, so the next
    «## » header is searched as ``" ## "``.
    """
    section_start = lowered.find("## один проход")
    if section_start == -1:
        return ""
    section_end = lowered.find(" ## ", section_start + 1)
    if section_end == -1:
        section_end = len(lowered)
    section = lowered[section_start:section_end]
    step_end = section.find("**реализация")
    if step_end != -1:
        section = section[:step_end]
    return section


def _pass_gate_step(lowered: str) -> str:
    """Slice the mechanical-gate step between its marker and the merge step."""
    start = lowered.find("**механические гейты пака")
    if start == -1:
        return ""
    end = lowered.find("**статус готовности и рубеж юнита", start + 1)
    return lowered[start:end] if end != -1 else lowered[start:]


def _section(lowered: str, heading: str) -> str:
    """Slice one ``## `` section of the whitespace-normalized body."""
    start = lowered.find(f"## {heading}")
    if start == -1:
        return ""
    end = lowered.find(" ## ", start + 1)
    return lowered[start:end] if end != -1 else lowered[start:]


# The rule has two normative carriers (delegation-roles decision 5): the
# managed init block — the template and its installed copy AGENTS.md — and the
# ship skill. The rule text is taken from the block template, not retyped, so
# a reworded rule reddens here until the ship skill follows it.
DELEGATION_RULE_PREFIX = "- Делегируйте только ролью из активной раскладки"
DELEGATION_CARRIERS = ("AGENTS.md", "skills/init/SKILL.md",
                       "skills/ship/SKILL.md")


def _delegation_rule() -> str:
    """The delegation bullet of the managed block, marker stripped."""
    for line in test_skill_init.BLOCK.splitlines():
        if line.startswith(DELEGATION_RULE_PREFIX):
            return line[2:]
    return ""


def _delegation_parity_errors(ship_text: str) -> list[str]:
    """Ship must repeat the block's rule verbatim; empty means sound."""
    rule = _delegation_rule()
    if not rule:
        return ["the managed block carries no delegation rule line"]
    if rule not in re.sub(r"\s+", " ", ship_text):
        return ["ship does not repeat the managed block's rule verbatim"]
    return []


def _normative_texts() -> dict[str, str]:
    """Every normative markdown: docs/, skills/ and the project AGENTS.md."""
    paths = sorted((REPO / "docs").rglob("*.md"))
    paths += sorted((REPO / "skills").rglob("*.md"))
    paths.append(REPO / "AGENTS.md")
    return {path.relative_to(REPO).as_posix(): path.read_text("utf-8")
            for path in paths}


def _delegation_carrier_errors(texts: dict[str, str]) -> list[str]:
    """The rule must live in the two carriers and in no other normative doc."""
    rule = _delegation_rule()
    if not rule:
        return ["the managed block carries no delegation rule line"]
    needle = re.sub(r"\s+", " ", rule).lower()
    hits = sorted(name for name, text in texts.items()
                  if needle in re.sub(r"\s+", " ", text).lower())
    expected = sorted(DELEGATION_CARRIERS)
    if hits != expected:
        return [f"delegation carriers are {hits}, expected {expected}"]
    return []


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
    if "disable-model-invocation" in fields:
        errors.append("frontmatter: disable-model-invocation must be absent — "
                      "ship stays model-invocable alongside the manual "
                      "/ship channel (core-team-boundaries decision 3)")

    lowered = _normalized_lower(body)
    for phrase in REQUIRED_PHRASES:
        if phrase not in lowered:
            errors.append(f"body: missing required phrase {phrase!r}")
    if "изолированный worktree" not in _pass_step_one(lowered):
        errors.append("body: step 1 must demand «изолированный worktree»")
    for phrase in PANEL_PHRASES:
        if phrase not in lowered:
            errors.append(f"panel: missing required phrase {phrase!r}")
    delegation = _section(lowered, "делегирование")
    if not delegation:
        errors.append("delegation: missing section «Делегирование»")
    else:
        for phrase in DELEGATION_PHRASES:
            if phrase not in delegation:
                errors.append(f"delegation: the section lost {phrase!r}")
    for phrase in ASSEMBLY_PHRASES:
        if phrase not in lowered:
            errors.append(f"assembly: missing required phrase {phrase!r}")
    for phrase in DSH_SKILL_PHRASES:
        if phrase not in lowered:
            errors.append(f"dsh: missing required phrase {phrase!r}")

    gate_step = _pass_gate_step(lowered)
    if not gate_step:
        errors.append("gates: the mechanical-gate step of the pass is missing")
    else:
        for phrase in GATE_STEP_PHRASES:
            if phrase not in gate_step:
                errors.append(f"gates: the gate step lost {phrase!r}")

    autoship = _section(lowered, "автоприёмка")
    if not autoship:
        errors.append("autoship: missing section «Автоприёмка»")
    else:
        for phrase in AUTOSHIP_PHRASES:
            if phrase not in autoship:
                errors.append(f"autoship: section «Автоприёмка» lost {phrase!r}")

    panel = _section(lowered, "ревью-панель")
    if not panel:
        errors.append("panel: missing section «Ревью-панель»")
    else:
        for phrase in PANEL_OUTPUT_PHRASES:
            if phrase not in panel:
                errors.append(f"panel: the panel section lost {phrase!r}")
        for phrase in ROUTE_STOP_PHRASES:
            if phrase not in panel:
                errors.append(f"panel: the panel section lost {phrase!r}")
        for phrase in STANDARDS_PHRASES:
            if phrase not in panel:
                errors.append(f"standards: the panel section lost {phrase!r}")

    for phrase in RETIRED_MODEL_RULE:
        if phrase in lowered:
            errors.append(f"retired model rule {phrase!r} is back")

    projection = _section(lowered, "гейт проекций")
    if not projection:
        errors.append("projection: missing section «Гейт проекций»")
    else:
        for phrase in PROJECTION_GATE_PHRASES:
            if phrase not in projection:
                errors.append(f"projection: the gate section lost {phrase!r}")

    full_text = _normalized_lower(text)
    for phrase in FORBIDDEN_PHRASES:
        if phrase in full_text:
            errors.append(f"body: forbidden convergence-loop, PR-imitation or "
                          f"retired-flow phrase {phrase!r}")
    anchor = ANCHOR_RE.search(text)
    if anchor:
        errors.append(f"body: file:line anchor {anchor.group(0)!r}")
    # .zcode stays banned here: this skill names no channel roots.
    for root in (".dsh", ".zcode", ".qoder"):
        if root in text:
            errors.append(f"forbidden harness root {root!r}")
    return errors


def test_skill_is_a_discoverable_directory_bundle():
    """spec: docs/plans/workflow-skills.md#Г3 — skills/ship/SKILL.md."""
    assert SKILL.is_file(), "the ship skill is missing"
    fields, _ = _parse(SKILL.read_text("utf-8"))
    assert fields["name"] == "ship"
    assert SKILL.parent.name == fields["name"], "bundle directory must match the skill name"
    assert 3 <= len(_unquote(fields["description"])) <= DESCRIPTION_MAX
    assert _contract_errors(SKILL.read_text("utf-8")) == []


def test_manual_ship_is_the_core_channel():
    """spec: docs/plans/core-team-boundaries.md#Г3 — «Готово» 3, решение 3:
    контекстные строки о драйвере сняты — ядро называет ручной канал
    `/ship` на один тикет; frontmatter без disable-model-invocation
    (модельный вызов остаётся открытым), скилл зовёт модельные скиллы,
    но не другой пользовательский."""
    text = SKILL.read_text("utf-8")
    fields, body = _parse(text)
    assert "disable-model-invocation" not in fields
    lowered = _normalized_lower(body)
    assert "ручной канал — команда `/ship`" in lowered
    assert "один тикет за запуск" in lowered
    assert "может звать модельные скиллы" in lowered
    assert "не другой пользовательский" in lowered
    full = _normalized_lower(text)
    for phrase in ("в автономной цепочке", "оркестратор передаёт тикет",
                   "оркестратор ведёт тикеты", "скилл вызывает модель"):
        assert phrase not in full, \
            f"the retired driver phrase {phrase!r} survives in ship"


def test_skill_carries_the_single_pass():
    """spec: docs/decisions/ontoship-core.md#три фазы — one pass, steps in order.
    spec: docs/plans/standards-autoship.md#Г8 — «Готово» 8: шаг
    механических гейтов пака стоит между проверками dev/prod и merge."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = _normalized_lower(body)
    positions = [lowered.find(step) for step in PASS_STEPS]
    assert all(position >= 0 for position in positions), \
        f"a pass step is missing: {list(zip(PASS_STEPS, positions))}"
    assert positions == sorted(positions), \
        "the pass steps must appear in worktree → … → gates → merge order"


def test_step_one_demands_an_isolated_worktree():
    """spec: docs/plans/ship-isolation.md#Г1 — шаг 1: безусловный
    изолированный worktree; «или ветку» запрещена во всём файле скилла."""
    text = SKILL.read_text("utf-8")
    lowered = _normalized_lower(_parse(text)[1])
    step1 = _pass_step_one(lowered)
    assert step1, "the «Один проход» section or its step 1 is missing"
    assert "отделите изолированный worktree" in step1, \
        "step 1 lost the unconditional isolated worktree imperative"
    assert "или ветку" not in _normalized_lower(text), \
        "the permissive «или ветку» leaked back into the skill file"


def test_stop_points_come_from_the_spec():
    """spec: docs/plans/workflow-skills.md#Г3 — stop points from «Ограничения».
    spec: docs/plans/standards-autoship.md#Г8 — «Готово» 8: точки
    остановки из «Ограничений» спеки не меняются."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = _normalized_lower(body)
    assert "точки остановки" in lowered
    assert "раздела «ограничения» спеки" in lowered
    assert "docs/plans/<slug>.md" in lowered
    assert "не из вкуса исполнителя" in lowered
    assert "проход стоит" in lowered


def test_review_is_one_pass_and_yields_leads():
    """invariant: docs/decisions/ontoship-core.md#три фазы — one review pass; leads, fix the named findings, stop."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = _normalized_lower(body)
    assert "один прогон ревью" in lowered
    assert "зацепки, а не цикл сходимости" in lowered
    assert "p1/p2 исправьте в этом проходе" in lowered
    assert "p3 — не долг, а триаж" in lowered
    assert "остановитесь" in lowered
    for phrase in FORBIDDEN_PHRASES[:2]:
        assert phrase not in lowered, f"convergence-loop phrase {phrase!r} leaked"


def test_sync_without_remote_is_honest():
    """spec: docs/plans/workflow-skills.md#Г3 — готовность
    без remote: локальный коммит в целевой ветке и названный sync-пробел,
    проход не останавливается, PR не имитируется."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = _normalized_lower(body)
    assert "git remote -v" in lowered
    assert "локальный коммит" in lowered
    assert "названный пробел" in lowered
    assert "не останавливает проход" in lowered
    assert "не имитируй" in lowered
    assert "создай pull request" not in lowered


def test_remote_appearing_later_is_caught_up():
    """spec: docs/plans/workflow-skills.md#Г3 — remote
    появился позже: ближайший проход пушит неотправленные коммиты и называет
    догон; проверка remote идёт в каждом проходе, без памяти прогонов."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = _section(_normalized_lower(body), "синхронизация")
    assert section, "the «Синхронизация» section is missing"
    assert "в каждом проходе" in section
    assert "появился позже" in section
    assert "догон" in section
    assert "git push -u origin" in section
    assert "sync: догнал" in section


ISSUE_CLAUSES = (
    "issues/nn-<slug>.md",
    "issues/readme.md",
    "источник истины — локальный markdown всегда",
    "опциональная проекция",
    "не второй источник",
    "канал тот же, что у push",
    "tickets/<slug>/leads.md",
)


def test_issue_filed_locally():
    """spec: docs/plans/dry-contract.md#Г9 — ишью заводится локально:
    markdown `issues/NN-<slug>.md` плюс строка индекса `issues/README.md`;
    платформенный ишью — опциональная проекция при remote, не второй
    источник; реестр зацепок юнита носит ссылки, не дублирует."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = _section(_normalized_lower(body), "ишью")
    assert section, "the «Ишью» section is missing"
    for needle in ISSUE_CLAUSES:
        assert needle in section, f"the «Ишью» section lost {needle!r}"
    lowered = _normalized_lower(body)
    for phrase in ("gh issue create", "создай ишью на github"):
        assert phrase not in lowered, \
            f"a platform-first issue step leaked: {phrase!r}"
    # Триаж P3 ведёт в тот же раздел, а не в платформу.
    assert "раздел «ишью»" in lowered


NO_REMOTE_CLAUSES = (
    "готовность прохода от remote не зависит",
    "`origin` нет — проход оканчивается локальным коммитом",
    "sync: origin не настроен, n коммитов не отправлено",
    "недоступны (origin нет)",
    "а не «не пройдены»",
    "появился позже",
    "догон",
)


def _no_remote_errors(text: str) -> list[str]:
    """No-remote invariant errors: the sync section keeps the single rule."""
    section = _section(_normalized_lower(_parse(text)[1]), "синхронизация")
    if not section:
        return ["the «Синхронизация» section is missing"]
    return [f"no-remote clause is missing: {needle!r}"
            for needle in NO_REMOTE_CLAUSES if needle not in section]


def test_no_remote_invariant_guard():
    """invariant: docs/decisions/ontoship-core.md#три фазы — готовность не
    зависит от remote: локальный коммит, названный sync-пробел, PR/CI
    «недоступны (origin нет)», догон при появлении remote. Норма стояла на
    базе — охранник зелёный на базовом тексте; ветка «если remote иначе»
    краснит."""
    text = SKILL.read_text("utf-8")
    assert _no_remote_errors(text) == []
    dropped = text.replace(
        "Готовность прохода от remote не зависит", "Готовность зависит от remote", 1)
    assert dropped != text
    assert any("готовность прохода от remote не зависит" in error
               for error in _no_remote_errors(dropped))
    branch = text.replace(
        "`origin` нет — проход оканчивается локальным коммитом",
        "`origin` нет — проход останавливается", 1)
    assert branch != text
    assert any("проход оканчивается локальным коммитом" in error
               for error in _no_remote_errors(branch))


STATUS_TICKET_CLAUSE = ("запишите общее слияние юнита в файлы тикетов "
                        "строкой `статус: влит <дата>`")
HASH_RULE = "hash не пишется — он в `git log`"


def _status_line_errors(text: str) -> list[str]:
    """Merge-step errors: the ticket status line and the no-hash rule."""
    flat = _normalized_lower(_parse(text)[1])
    errors: list[str] = []
    if STATUS_TICKET_CLAUSE not in flat:
        errors.append("merge: no `Статус: влит <дата>` line is written to the ticket")
    if HASH_RULE not in flat:
        errors.append("merge: the no-hash rule is missing")
    return errors


def _sync_ticket_errors(text: str) -> list[str]:
    """Sync-section errors: gaps and catch-up land in the ticket file."""
    section = _section(_normalized_lower(_parse(text)[1]), "синхронизация")
    if not section:
        return ["sync: the «Синхронизация» section is missing"]
    errors: list[str] = []
    if "в файл тикета" not in section:
        errors.append("sync: the gap is not written to the ticket file")
    if "runbook" in section:
        errors.append("sync: the retired runbook carrier is back")
    return errors


CONTINUATION_NORMS = (
    "исследуйте до того, как писать",
    "чужие правки не трогайте",
    "приёмка пачкой приёмкой не считается",
)


def test_ticket_status_line_written():
    """spec: docs/plans/continue-removal.md#Г4 — Г4, критерий К3.4: шаг
    merge пишет `Статус: влит <дата>` в файл тикета, hash не пишется — он
    в `git log`; потеря клаузы краснит."""
    text = SKILL.read_text("utf-8")
    assert _status_line_errors(text) == []
    dropped = _body_mutated(
        text, "Запишите общее слияние юнита в файлы тикетов строкой",
                            "Запишите в файл")
    assert any("no `Статус: влит" in error
               for error in _status_line_errors(dropped))


def test_sync_gap_goes_to_ticket():
    """spec: docs/plans/continue-removal.md#Г4 — Г4, критерий К3.5:
    догон и sync-пробел пишутся в файл тикета, слова «runbook» в разделе
    нет; возврат runbook краснит."""
    text = SKILL.read_text("utf-8")
    assert _sync_ticket_errors(text) == []
    reverted = text.replace(
        "и пишет `sync: догнал N коммитов` в отчёт",
        "и пишет `sync: догнал N коммитов` в runbook", 1)
    assert reverted != text
    assert any("retired runbook carrier" in error
               for error in _sync_ticket_errors(reverted))


def test_continuation_norms_have_homes():
    """spec: docs/plans/continue-removal.md#Г11 — Г11, критерий К3.8:
    три нормы продолжения названы в `ship`: исследование до правки, чужие
    правки, приёмка пачкой не считается."""
    body = _normalized_lower(_parse(SKILL.read_text("utf-8"))[1])
    for norm in CONTINUATION_NORMS:
        assert norm in body, f"continuation norm missing: {norm!r}"


def test_auto_acceptance_on_the_green_contour():
    """spec: docs/plans/standards-autoship.md#Г8 — решение 10:
    автоприёмка тикета на полном зелёном контуре без ask; P3 — триаж в
    том же проходе (правка или ишью), а не долг; незакрытое или
    остановка — вопрос оператору."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = _section(_normalized_lower(body), "автоприёмка")
    assert section, "the «Автоприёмка» section is missing"
    for phrase in AUTOSHIP_PHRASES:
        assert phrase in section, f"the green contour lost {phrase!r}"


def _operator_rule() -> str:
    """The full operator-text rule lives in the managed block of AGENTS.md."""
    text = (REPO / "AGENTS.md").read_text("utf-8")
    match = re.search(r"<!-- BEGIN ontoship -->\n(.*?)<!-- END ontoship -->",
                      text, re.DOTALL)
    assert match, "the managed block is missing from AGENTS.md"
    return _normalized_lower(match.group(1))


def test_question_form_survives_for_the_operator():
    """spec: docs/plans/standards-autoship.md#Г8 — решение 10:
    незакрытое или остановка — вопрос оператору; форма вопроса и сообщения
    живёт в правиле текста оператору в управляемом блоке AGENTS.md, скилл
    несёт только строку-указатель."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = _normalized_lower(body)
    assert "текст оператору — по правилу из agents.md" in lowered
    assert "форма вопроса — по блоку «форма ask-вопроса»" not in lowered
    rule = _operator_rule()
    assert "отчёт фактами и доказательства — в чате до вызова" in rule
    assert "следствие выбора, не свидетельства" in rule
    assert "стена отчёта в поле вопроса — тот же дефект" in rule
    assert "приёмка тикета идёт отдельным ask-вопросом" not in lowered, \
        "the unconditional acceptance ask is retired (decision 10)"


def test_pass_carries_the_pack_gate_step():
    """spec: docs/plans/standards-autoship.md#Г8 — «Готово» 8: шаг
    механических гейтов пака; конфиги-данные исполняет ядро, вывод
    прочитан, красный гейт — находка, повторный прогон — не ревью."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    step = _pass_gate_step(_normalized_lower(body))
    assert step, "the mechanical-gate step is missing from the pass"
    for phrase in GATE_STEP_PHRASES:
        assert phrase in step, f"the gate step lost {phrase!r}"


def test_panel_assembles_core_and_pack_roles():
    """spec: docs/plans/standards-autoship.md#Г3 — «Готово» 3: ship
    собирает панель из ролей ядра и ролей паков; чек-лист роли пака — файл
    её манифеста, модель назначает реестр; роль без маршрута — остановка
    и вопрос оператору, без пропуска и подмены."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = _normalized_lower(body)
    for phrase in ASSEMBLY_PHRASES:
        assert phrase in lowered, f"the panel assembly lost {phrase!r}"


def test_reviewer_code_gets_standards_in_priority_order():
    """spec: docs/plans/standards-autoship.md#Г3 — решение 8:
    reviewer-code получает источники стандартов в порядке приоритета
    (канон > стандарты проекта > пак команды > пак стека > базовый
    документ); источник называется во входе роли, конфликт — оператору."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = _section(_normalized_lower(body), "ревью-панель")
    assert section, "the «Ревью-панель» section is missing"
    for phrase in STANDARDS_PHRASES:
        assert phrase in section, f"the standards input lost {phrase!r}"


def test_unavailable_route_stops_the_pass():
    """spec: docs/plans/standards-autoship.md#Г8 — решение 15:
    маршрут роли берётся из реестра; недоступная пара останавливает проход,
    фолбэка на другую модель нет."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = _section(_normalized_lower(body), "ревью-панель")
    assert section, "the «Ревью-панель» section is missing"
    for phrase in ROUTE_STOP_PHRASES:
        assert phrase in section, f"the route rule lost {phrase!r}"


def test_projection_gate_holds_before_the_units_first_ship():
    """spec: docs/plans/standards-autoship.md#Г8 — решение 16:
    критик-гейт становится гейтом проекций; юнит не идёт в первый ship без
    записи гейта проекций — отчёта триажа в папке юнита трекера."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = _section(_normalized_lower(body), "гейт проекций")
    assert section, "the «Гейт проекций» section is missing"
    for phrase in PROJECTION_GATE_PHRASES:
        assert phrase in section, f"the projection gate lost {phrase!r}"


def test_skill_anchors_to_the_bundle_section():
    """spec: docs/plans/canon-section-in-bundles.md#Г2 — the skill cites
    its own bundle section; the canon path leaves the body."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = _normalized_lower(body)
    assert "references/method-phases.md" in lowered
    assert "три фазы" in lowered
    assert "docs/decisions/ontoship-core.md" not in lowered


@pytest.mark.parametrize("root", (".dsh", ".zcode", ".qoder"))
def test_skill_names_no_harness_root(root: str):
    """invariant: docs/plans/review-config.md#ограничения — no harness-specific skill root in skill texts."""
    text = SKILL.read_text("utf-8")
    assert root not in text
    leaked = text + f"\nInstall into {root}/skills instead.\n"
    assert any(root in error for error in _contract_errors(leaked))


def test_contract_check_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества — the
    contract check rejects a restored invocation flag, a loop, a fake PR, a
    stop-point regression, an anchor, a missing name, a lost isolated-worktree
    word, the phrase carried out of step 1, the «или ветку» comeback, the
    retired user-only invocation and the retired acceptance ask."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    restored_flag = text.replace("---\n", "---\ndisable-model-invocation: true\n", 1)
    assert restored_flag != text
    assert any("disable-model-invocation" in error
               for error in _contract_errors(restored_flag))

    looped = text.replace("P3 — не долг, а триаж",
                          "повторяй прогоны ревью до нуля находок", 1)
    assert looped != text
    errors = _contract_errors(looped)
    assert any("повторяй прогоны ревью" in error for error in errors)
    assert any("до нуля находок" in error for error in errors)
    assert any("p3 — не долг, а триаж" in error for error in errors)

    fake_pr = text.replace("проход оканчивается локальным коммитом",
                           "создай pull request в удалённый репозиторий", 1)
    assert fake_pr != text
    assert any("создай pull request" in error for error in _contract_errors(fake_pr))

    relocated = text.replace("раздела «Ограничения» спеки",
                             "раздела «Готово» спеки", 1)
    assert relocated != text
    assert any("раздела «ограничения» спеки" in error
               for error in _contract_errors(relocated))

    anchored = text.replace("## Один проход",
                            "## Один проход\n\nСмотри `skills/ship/SKILL.md:42`.", 1)
    assert anchored != text
    assert any("SKILL.md:42" in error for error in _contract_errors(anchored))

    weakened = text.replace("Отделите изолированный worktree", "Отделите worktree", 1)
    assert weakened != text, "mutation must change the text"
    assert any("изолированный worktree" in error
               for error in _contract_errors(weakened))

    moved_out = weakened.replace(
        "## Синхронизация",
        "## Синхронизация\n\nИзолированный worktree обязателен.", 1)
    assert moved_out != weakened
    assert any("step 1" in error for error in _contract_errors(moved_out))

    moved_before = weakened.replace(
        "## Когда использовать",
        "## Когда использовать\n\n**Worktree.** Изолированный worktree "
        "обязателен.", 1)
    assert moved_before != weakened
    assert any("step 1" in error for error in _contract_errors(moved_before))

    reverted = text.replace(
        "Ветка `main` в worktree юнита не выгружается",
        "Ветка `main` или ветку тикета в worktree юнита выгружается", 1)
    assert reverted != text
    assert any("или ветку" in error for error in _contract_errors(reverted))

    reverted_header = text.replace('description: "Фаза 3', 'description: "Фаза 3, worktree или ветку', 1)
    assert reverted_header != text
    assert any("или ветку" in error for error in _contract_errors(reverted_header))

    stuffed = re.sub(r"Текст\s+оператору\s+—\s+по\s+правилу\s+из\s+AGENTS\.md",
                     "Текст оператору — по старому блоку", text, count=1)
    assert stuffed != text
    assert any("текст оператору — по правилу из agents.md" in error
               for error in _contract_errors(stuffed))

    missing_name = "\n".join(line for line in text.splitlines()
                             if not line.startswith("name:"))
    assert missing_name != text
    assert any("name" in error for error in _contract_errors(missing_name))

    # The carrier wraps the phrase at 80 columns; the probe tolerates the
    # wrap so a reflow does not hide the mutation.
    user_only = re.sub(r"Ручной\s+канал\s+—\s+команда\s+`/ship`",
                       "Скилл вызывает только пользователь", text, count=1)
    assert user_only != text
    errors = _contract_errors(user_only)
    assert any("скилл вызывает только пользователь" in error for error in errors)
    assert any("ручной канал — команда `/ship`" in error for error in errors)

    driver_back = text.replace(
        "- Проход один:",
        "- В автономной цепочке оркестратор передаёт тикет исполнителю.\n"
        "- Проход один:", 1)
    assert driver_back != text
    errors = _contract_errors(driver_back)
    assert any("в автономной цепочке" in error for error in errors)
    assert any("оркестратор передаёт тикет" in error for error in errors)

    ask_back = _body_mutated(text, "Незакрытое или остановка — вопрос оператору",
                             "Приёмка тикета идёт отдельным ask-вопросом")
    assert ask_back != text
    errors = _contract_errors(ask_back)
    assert any("приёмка тикета идёт отдельным ask-вопросом" in error
               for error in errors)
    assert any("незакрытое или остановка — вопрос оператору" in error
               for error in errors)


def test_gate_step_contract_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества — the
    gate-step contract rejects a lost runner, a lost no-shell rule, a lost
    expect_exit check, a lost read-the-output order, a lost zero-gates case
    and a gate step carried out of the pass."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    for old, new, needle in (
        ("run_gates.py", "исполнитель бандла", "run_gates.py"),
        ("без shell-интерпретации", "через shell", "без shell-интерпретации"),
        ("expect_exit", "ожидаемый код", "expect_exit"),
        ("Прочитайте вывод каждого гейта", "Смотрите сводку гейтов",
         "прочитайте вывод каждого гейта"),
        ("шаг называет ноль", "шаг молчит", "шаг называет ноль"),
        ("Конфиги-данные исполняет ядро", "Конфиги исполняет пак",
         "конфиги-данные исполняет ядро"),
    ):
        mutated = _body_mutated(text, old, new)
        assert any(needle in error for error in _contract_errors(mutated)), \
            (old, _contract_errors(mutated))

    no_step = _body_mutated(text, "**Механические гейты пака.**", "**Гейты.**")
    assert any("mechanical-gate step" in error
               for error in _contract_errors(no_step))


def test_auto_acceptance_contract_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества — the
    auto-acceptance contract rejects a lost green-contour condition, a lost
    P3 triage, a lost operator question, a blocking P3 and a lost section."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    for old, new, needle in (
        ("критерии приёмки закрыты доказательствами", "критерии закрыты",
         "критерии приёмки закрыты доказательствами"),
        ("панель после одного раунда правок без незакрытых P1/P2",
         "панель без находок", "панель после одного раунда правок без незакрытых p1/p2"),
        ("механические гейты пака зелёные", "гейты пройдены",
         "механические гейты пака зелёные"),
        ("P3 не блокируют автоприёмку", "P3 тоже блокирует юнита",
         "p3 не блокируют автоприёмку"),
        ("Незакрытое или остановка — вопрос оператору",
         "Незакрытое закрывает исполнитель", "незакрытое или остановка — вопрос оператору"),
    ):
        mutated = _body_mutated(text, old, new)
        assert mutated != text, f"the mutation must change the text: {old!r}"
        assert any(needle in error for error in _contract_errors(mutated)), \
            (old, _contract_errors(mutated))

    no_section = text.replace("## Автоприёмка", "## Приёмка", 1)
    assert no_section != text
    assert any("missing section «Автоприёмка»" in error
               for error in _contract_errors(no_section))


def test_route_stop_contract_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества — the
    route-stop contract rejects a lost stop on an unavailable pair, a lost
    retry rule and a lost ban on self-review; a planted model-distinctness
    rule reddens."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    for old, new in (
        ("недоступная пара — остановка прохода и вопрос оператору",
         "недоступная пара — выбор другой модели"),
        ("Одна повторная проба, затем остановка прохода",
         "Повторные пробы до сходимости"),
        ("«ревью провёл исполнитель» законным исходом не является",
         "«ревью провёл исполнитель» допустимо"),
    ):
        mutated = _body_mutated(text, old, new)
        assert any(old.lower() in error for error in _contract_errors(mutated)), \
            (old, _contract_errors(mutated))

    planted = text + "\nРевьюеры идут на модели, отличной от сессионной.\n"
    assert any("retired model rule" in error
               for error in _contract_errors(planted))


def test_delegation_rule_is_pinned_and_mutation_reddens():
    """spec: docs/plans/delegation-roles.md#Г5 — правило делегирования стоит
    в ship отдельным разделом: роль из активной раскладки, роли нет —
    остановка и вопрос оператору, маршрут выбирает `spawn_role`, не сессия;
    подмена «маршрут выбираешь сам» краснит контракт."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    section = _section(_normalized_lower(_parse(text)[1]), "делегирование")
    assert section, "the «Делегирование» section is missing"
    for phrase in DELEGATION_PHRASES:
        assert phrase in section, f"the delegation rule lost {phrase!r}"

    flipped = _body_mutated(text, "маршрут выбирает `spawn_role`, не сессия",
                            "маршрут выбираешь сам")
    assert any("маршрут выбирает `spawn_role`" in error
               for error in _contract_errors(flipped)), _contract_errors(flipped)

    dropped = _body_mutated(text, "Делегируйте только ролью из активной раскладки",
                            "Делегируйте как угодно")
    assert any("делегируйте только ролью" in error
               for error in _contract_errors(dropped)), _contract_errors(dropped)


def test_delegation_rule_parity_between_block_and_ship():
    """spec: docs/plans/delegation-roles.md#Г5 — формулировка правила в ship
    дословно повторяет строку управляемого блока init; сравнение после
    нормализации пробелов, чтобы перенос по 80 колонкам не мешал, а
    расхождение слов краснило."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    assert _delegation_rule(), \
        "test_skill_init.BLOCK carries no delegation rule line"
    errors = _delegation_parity_errors(text)
    assert errors == [], errors

    drifted = _body_mutated(text, "Делегируйте только ролью из активной раскладки",
                            "Делегируйте любой ролью из активной раскладки")
    assert _delegation_parity_errors(drifted), \
        "a reworded ship rule did not redden the parity check"


def test_delegation_rule_has_no_third_normative_carrier():
    """spec: docs/plans/delegation-roles.md#Г5 — носителей ровно два:
    правило есть только в шаблоне init, AGENTS.md и ship; третье
    нормативное вхождение (harnesses.md, review-panel.md или любой другой
    markdown docs/ и skills/) краснит."""
    rule = _delegation_rule()
    assert rule, "test_skill_init.BLOCK carries no delegation rule line"
    texts = _normative_texts()
    errors = _delegation_carrier_errors(texts)
    assert errors == [], errors
    for path in ("docs/reference/harnesses.md",
                 "skills/ship/references/review-panel.md"):
        assert rule.lower() not in re.sub(r"\s+", " ", texts[path]).lower(), \
            f"the rule leaked into {path}"

    planted = dict(texts)
    planted["skills/ship/references/review-panel.md"] += f"\n{rule}\n"
    assert _delegation_carrier_errors(planted), \
        "a third normative carrier did not redden the carrier check"


def test_projection_gate_contract_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества — the
    projection-gate contract rejects a restored critic gate, a lost record,
    a silent skip and a lost section."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    critic_back = text.replace("## Гейт проекций", "## Критик-гейт", 1)
    assert critic_back != text
    errors = _contract_errors(critic_back)
    assert any("критик-гейт" in error for error in errors)
    assert any("missing section «Гейт проекций»" in error for error in errors)

    no_record = _body_mutated(text, "без записи гейта проекций",
                              "без записи критика")
    assert any("записи гейта проекций" in error
               for error in _contract_errors(no_record))

    silent = _body_mutated(text, "Тихий пропуск гейта не делается",
                           "тихий пропуск гейта допустим")
    assert any("тихий пропуск гейта не делается" in error
               for error in _contract_errors(silent))


def test_panel_runs_roles_from_the_active_layout_in_one_pass():
    """spec: docs/plans/review-config.md#Г4 — роли активной раскладки
    параллельно в одном прогоне; маршрут отдаёт `spawn_role`, исполнитель
    дедуплицирует находки в один отчёт."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = _normalized_lower(body)
    assert "ревью-панель" in lowered
    assert "активная раскладка" in lowered
    assert "`spawn_role`" in lowered
    assert "`roles_check`" in lowered
    assert "параллельно в одном прогоне" in lowered
    assert "один отчёт" in lowered
    assert "дедуплицируй" in lowered
    assert "references/review-panel.md" in lowered


def test_panel_role_input_output_and_independence():
    """spec: docs/plans/review-output.md#Г2 — вход роли: область роли
    целиком по контракту review-output, у каждой роли своя область и
    унифицированного набора артефактов нет;
    spec: docs/plans/dry-contract.md#Г4 — та же граница входа в разделе
    панели: файлы области плюс артефакты роли, не общий дифф;
    выход: вердикт и сухие структурированные находки с приоритетом, местом
    и зацепкой ≤10 слов, без дословного эха входа и развёрнутых абзацев;
    пустая область — названный пропуск, роль не стартует; независимость —
    артефакты, не ход исполнения. Иглы проверяются в разделе панели."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    panel = _section(_normalized_lower(body), "ревью-панель")
    assert panel, "missing section «Ревью-панель»"
    for phrase in PANEL_OUTPUT_PHRASES:
        assert phrase in panel, f"the panel section lost {phrase!r}"
    for phrase in ("вердикт", "приоритет", "зацепк", "артефакты",
                   "не ход исполнения"):
        assert phrase in panel, f"the panel section lost {phrase!r}"

    text = SKILL.read_text("utf-8")
    old_input = _body_mutated(
        text, "У каждой роли своя область",
        "файлы изменения плюс приложенные артефакты роли (тикет, спека, лог)")
    assert any("у каждой роли своя область" in error
               for error in _contract_errors(old_input)), \
        _contract_errors(old_input)


def test_panel_output_contract_is_sectional():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    игла контракта вывода, перенесённая из раздела панели в другое место
    тела, красит контракт; секционная проверка не принимает иглу из тела."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    # can-fail by section: the phrase leaves the panel section and appears
    # at the end of the body — a whole-body needle would stay green.
    moved = _body_mutated(text, "зацепка ≤10 слов", "иное правило", count=-1)
    moved += " Зацепка ≤10 слов."
    assert "зацепка ≤10 слов" in _normalized_lower(moved)
    assert "зацепка ≤10 слов" not in _section(
        _normalized_lower(moved), "ревью-панель")
    assert any("panel section lost 'зацепка ≤10 слов'" in error
               for error in _contract_errors(moved)), _contract_errors(moved)

    # every sectional needle reddens the contract when it leaves the panel.
    body = _parse(text)[1]
    flat = re.sub(r"\s+", " ", body)
    for phrase in PANEL_OUTPUT_PHRASES:
        pattern = re.escape(phrase).replace(r"\ ", r"\s+")
        stripped = re.sub(pattern, "иное правило", flat, count=0,
                          flags=re.IGNORECASE)
        assert stripped != flat, phrase
        mutated = text.replace(body, stripped, 1)
        assert any("panel section lost" in error
                   for error in _contract_errors(mutated)), \
            (phrase, _contract_errors(mutated))

    menu_back = text + "\nВход роли — что читать (дифф, тикет, спека, тесты, доки).\n"
    assert any("что читать" in error for error in _contract_errors(menu_back))


def test_panel_capacity_refusal_waits_for_a_slot():
    """spec: docs/plans/review-output.md#Г4 — отказ хоста по ёмкости
    пула (`ACTIVATION_LIMIT_REACHED`) — не отказ роли: ждать слота, повтор
    не засчитывать; лимит из живого профиля. Путь профиля в скилле не
    называется (гард harness-agnostic)."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = _normalized_lower(body)
    assert "`activation_limit_reached` — ожидание слота, не отказ роли" in lowered
    assert "лимит из живого профиля" in lowered
    assert ".dsh" not in lowered

    text = SKILL.read_text("utf-8")
    mutated = _body_mutated(text, "ожидание слота, не отказ роли", "отказ роли")
    assert any("panel section lost" in error
               for error in _contract_errors(mutated)), _contract_errors(mutated)


def test_panel_aggregate_is_dry_and_verdict_stays_with_role():
    """spec: docs/plans/review-output.md#Г2 — 6: агрегат
    сухой (находки, дедуп и названные пропуски), вердикт — выход самой роли
    и в агрегат не входит; автоприёмка решает по P1/P2.
    spec: docs/plans/review-output.md#Г2 — шаг панели: вердикт —
    выход самой роли, контракт не меняется."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    panel = _section(_normalized_lower(body), "ревью-панель")
    start = panel.find("**один отчёт")
    assert start != -1, "missing the aggregate block «Один отчёт»"
    end = panel.find("**провал роли", start + 1)
    assert end != -1, "the aggregate block lost its closing boundary"
    report = panel[start:end]
    for phrase in ("сухой", "дедуплицируй", "названные пропуски",
                   "вердикт — выход самой роли", "в агрегат вердикт не входит",
                   "автоприёмка решает по p1/p2"):
        assert phrase in report, f"the aggregate contract lost {phrase!r}"

    text = SKILL.read_text("utf-8")
    pulled = _body_mutated(text, "В агрегат вердикт не входит",
                           "вердикт входит в агрегат")
    assert any("panel section lost 'в агрегат вердикт не входит'" in error
               for error in _contract_errors(pulled)), _contract_errors(pulled)


def test_verdict_is_the_role_output():
    """invariant: docs/plans/review-output.md#критерии-готовности — вердикт остаётся
    выходом роли; игла «вердикт» зелёная на базе, удаление всех вхождений
    красит контракт."""
    text = SKILL.read_text("utf-8")
    panel = _section(_normalized_lower(_parse(text)[1]), "ревью-панель")
    assert "вердикт" in panel, "the panel lost the verdict as the role output"

    removed = _body_mutated(text, "вердикт", "вывод", count=-1)
    if "Вердикт" in _parse(removed)[1]:
        removed = _body_mutated(removed, "Вердикт", "Вывод", count=-1)
    assert any("вердикт" in error for error in _contract_errors(removed)), \
        _contract_errors(removed)


def test_panel_checks_routes_and_levels_before_launch():
    """spec: docs/plans/review-config.md#Г4 — до запуска ролей сверка
    (решение 9 в DSH-виде: генератора определений нет, недоступная пара —
    остановка); процедура запуска живёт в
    references/review-panel.md бандла, скилл ведёт в неё и требует брать
    процедуру оттуда.
    spec: docs/plans/onto-doc.md#Г3 — сверка расширена с модели до
    модели и уровня (решение 4)."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = _normalized_lower(body)
    assert "`roles_check`" in lowered
    assert "активный профиль" in lowered
    assert "пробел" in lowered
    assert "references/review-panel.md" in lowered
    assert "берите её оттуда" in lowered


def test_panel_missing_role_route_stops():
    """spec: docs/plans/standards-autoship.md#Г3 — «Готово» 3: панель
    собирает роли ядра и паков; роль без маршрута в активной раскладке —
    остановка и вопрос оператору, без пропуска и подмены."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = _normalized_lower(body)
    assert "базового набора" in lowered
    assert "без маршрута в активной раскладке — остановка прохода и вопрос оператору" in lowered
    assert "без пропуска и подмены" in lowered


def test_panel_check_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества — the
    panel contract rejects a lost deduplication order, a lost fallback mark,
    a lost retry-and-stop, a silent role skip, a lost level in the route
    check, a lost pack assembly and a lost projection gate."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    no_check = text.replace("`roles_check`", "`roles`", 1)
    assert no_check != text
    assert any("`roles_check`" in error for error in _contract_errors(no_check))

    no_dedup = text.replace("Дедуплицируйте повторяющиеся находки.",
                            "Соберите находки подряд.", 1)
    assert no_dedup != text, "mutation must change the text"
    assert any("дедуплицируй" in error for error in _contract_errors(no_dedup))

    no_stop = text.replace("затем остановка прохода", "затем продолжение", 1)
    assert no_stop != text
    assert any("затем остановка" in error for error in _contract_errors(no_stop))

    silent_skip = _body_mutated(text, "без пропуска и подмены",
                                "с пропуском роли")
    assert silent_skip != text
    assert any("без пропуска и подмены" in error
               for error in _contract_errors(silent_skip))

    no_take = text.replace("берите её оттуда", "бери из описания", 1)
    assert no_take != text
    assert any("берите её оттуда" in error for error in _contract_errors(no_take))

    no_packs = text.replace("Панель собирается из ролей ядра и ролей паков",
                            "Панель собирается из ролей ядра", 1)
    assert no_packs != text
    assert any("панель собирается из ролей ядра и ролей паков" in error
               for error in _contract_errors(no_packs))

    no_gate = text.replace("Гейт проекций", "Проверка проекций", 1)
    assert no_gate != text
    assert any("missing section «Гейт проекций»" in error
               for error in _contract_errors(no_gate))


def test_panel_references_come_from_the_bundle():
    """spec: docs/plans/bundle-references.md#Г1 — контракты и процедуру
    запуска панели скилл берёт из references/review-panel.md своего бандла;
    guard-фраза в шаге: файл бандла — первоисточник, проект переопределяет
    его документом docs/reference/review-panel.md — написал свой, берите его.
    Проектные носители v0.3.0 из шага убраны."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = _normalized_lower(body)
    assert "справочник `references/review-panel.md`" in lowered
    assert "процедура запуска ролей — в том же `references/review-panel.md`" in lowered
    assert "файл бандла — первоисточник" in lowered
    assert "проект переопределяет его документом " \
           "`docs/reference/review-panel.md`" in lowered
    assert "написал свой, берите его" in lowered
    assert "docs/reference/review-roles.md" not in lowered
    assert "docs/reference/harnesses.md" not in lowered


def _body_mutated(text: str, old: str, new: str, count: int = 1) -> str:
    """Replace in a whitespace-normalized body, frontmatter intact: a probe
    that survives any reflow of the carrier. count=-1 hits every occurrence —
    a phrase the carrier repeats (the guard now lives in two blocks)."""
    body = _document_body(text)
    flat = re.sub(r"\s+", " ", body)
    mutated = flat.replace(old, new, count)
    assert mutated != flat, "the mutation must change the body"
    return text.replace(body, mutated, 1)


def test_reference_guard_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    the contract rejects a lost guard phrase, a priority inversion, an
    only-source claim and a renamed override doc (replace probes on the
    exact carrier fragments, case and wrapping included)."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    no_guard = _body_mutated(text, "Написал свой, берите его", "Берёт проект",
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

    renamed = _body_mutated(text, "docs/reference/review-panel.md",
                            "docs/reference/review-roles.md")
    assert any("проект переопределяет его документом "
               "`docs/reference/review-panel.md`" in error
               for error in _contract_errors(renamed))

    unwrapped = _body_mutated(text,
                              "справочник `references/review-panel.md` "
                              "этого бандла",
                              "справочник матрицы проекта")
    errors = _contract_errors(unwrapped)
    assert any("справочник `references/review-panel.md`" in error
               for error in errors)


def _panel_dsh_section(text: str) -> str:
    """Slice the DSH launch section; empty when its heading is absent.

    The slice is delimited by the DSH heading and the next `###` heading, so a
    phrase outside the DSH section does not satisfy the DSH contract. The text
    is whitespace-normalized, like the rest of the contract checks.
    """
    lowered = _normalized_lower(text)
    start = lowered.find(DSH_PANEL_HEADING)
    if start == -1:
        return ""
    end = lowered.find(" ### ", start + 1)
    if end == -1:
        end = len(lowered)
    return lowered[start:end]


def _panel_errors(text: str) -> list[str]:
    """Return every violated DSH panel contract; empty means the file is sound.

    spec: docs/reference/harnesses.md#ревью-панель-в-dsh — DSH-раздел
    панели: роль идёт через `spawn_role` (spawn, не `subagent_fork`) на
    маршруте активной раскладки, все роли в одном сообщении, отчёт один и
    дедуплицирован; харнесс один — DSH, старые ZCode/Qoder-разделы не
    возвращаются. DSH-фразы ищутся только в DSH-секции, якоря panel-run — по
    всему файлу.
    """
    lowered = _normalized_lower(text)
    errors: list[str] = []
    section = _panel_dsh_section(text)
    if not section:
        errors.append(f"dsh-panel: missing section {DSH_PANEL_HEADING!r}")
    else:
        for phrase in DSH_PANEL_PHRASES:
            if phrase.lower() not in section:
                errors.append(f"dsh-panel: DSH section lost {phrase!r}")
    if "dsh и qoder — вне плана" in lowered:
        errors.append("dsh-panel: the retired «DSH и Qoder — вне плана» line is back")
    if "qoder" in lowered:
        errors.append("dsh-panel: a Qoder section is back")
    for phrase in test_canon_sync.PANEL_RUN_ANCHORS:
        if phrase.lower() not in lowered:
            errors.append(f"dsh-panel: lost panel-run anchor {phrase!r}")
    if "zcode" in lowered:
        errors.append("dsh-panel: a ZCode section is back")
    return errors


def test_dsh_panel_procedure_is_named():
    """spec: docs/reference/harnesses.md#ревью-панель-в-dsh —
    DSH-раздел панели в references/review-panel.md; харнесс один — DSH,
    старые ZCode/Qoder-разделы не возвращаются."""
    assert _panel_errors(PANEL_FILE.read_text("utf-8")) == []


def test_dsh_ship_branch_is_named():
    """spec: docs/plans/dsh-adaptation.md#Г3 — «Готово» 3: сверка в ship
    идёт по `list_subagent_models`, сгенерированные определения ролей не
    нужны, ship вызывается как `/ship`, worktree — `enter_worktree` без
    подмены командой `git worktree`."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = _normalized_lower(body)
    for phrase in DSH_SKILL_PHRASES:
        assert phrase in lowered, f"DSH ship branch lost {phrase!r}"


def test_dsh_panel_contract_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    the DSH panel contract rejects a lost spawn (guarded as one relation, not
    two tokens), a lost live route check, a lost route-stop rule, a lost
    deduplication, a lost config source, a lost section heading, a returned
    ZCode/Qoder section and a lost panel-run anchor."""
    text = PANEL_FILE.read_text("utf-8")
    assert _panel_errors(text) == []

    no_spawn = re.sub(r"spawn, не\s+`subagent_fork`", "spawn и `subagent_fork`",
                      text, count=1)
    assert no_spawn != text
    assert any("spawn, не `subagent_fork`" in error
               for error in _panel_errors(no_spawn))

    no_routes = text.replace("`roles_check`", "`roles`", 1)
    assert no_routes != text
    assert any("`roles_check`" in error for error in _panel_errors(no_routes))

    no_stop = text.replace("недоступная пара — остановка прохода и вопрос оператору",
                           "недоступная пара — выбор другой модели", 1)
    assert no_stop != text
    assert any("lost panel-run anchor" in error for error in _panel_errors(no_stop))

    zcode_back = text + "\n### zcode — рабочий способ\n\nГенератор пишет определения.\n"
    assert any("ZCode section is back" in error
               for error in _panel_errors(zcode_back))

    no_dedup = text.replace("дедуплицируется", "собирается", 1)
    assert no_dedup != text
    assert any("дедуплицируется" in error for error in _panel_errors(no_dedup))

    no_profile = text.replace("активный профиль", "профиль", 1)
    assert no_profile != text
    assert any("активный профиль" in error
               for error in _panel_errors(no_profile))

    no_heading = re.sub(re.escape(DSH_PANEL_HEADING) + r"\n\n", "", text,
                        count=1, flags=re.IGNORECASE)
    assert no_heading != text
    assert any("missing section" in error for error in _panel_errors(no_heading))

    qoder_back = text + "\n### Qoder — вне плана\n\nСтарый харнесс.\n"
    assert any("Qoder section is back" in error
               for error in _panel_errors(qoder_back))

    rewritten = re.sub(re.escape(test_canon_sync.PANEL_RUN_ANCHORS[0]),
                       "Определение роли задаётся конфигом", text,
                       count=1, flags=re.IGNORECASE)
    assert rewritten != text
    assert any("panel-run anchor" in error
               for error in _panel_errors(rewritten))


def test_dsh_ship_contract_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    the ship contract rejects a lost `/ship`, a lost enter_worktree and
    exit_worktree, a restored `git worktree` fallback, a lost live route
    check, a restored generator requirement and a lost spawn."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    no_command = text.replace("`/ship`", "`ship`", 1)
    assert no_command != text
    assert any("`/ship`" in error for error in _contract_errors(no_command))

    no_enter = text.replace("`enter_worktree`", "`worktree`")
    assert no_enter != text
    assert any("`enter_worktree`" in error for error in _contract_errors(no_enter))

    no_exit = text.replace("`exit_worktree`", "`git worktree remove`")
    assert no_exit != text
    assert any("`exit_worktree`" in error for error in _contract_errors(no_exit))

    fallback = _body_mutated(text, "Подмены командой `git worktree` нет",
                             "Иначе `git worktree`")
    assert fallback != text
    assert any("подмены командой" in error
               for error in _contract_errors(fallback))

    no_mirror = _body_mutated(text, "Каталог скиллов проекта пропадает",
                              "Каталог скиллов проекта остаётся")
    assert no_mirror != text
    assert any("каталог скиллов проекта" in error
               for error in _contract_errors(no_mirror))

    no_live = text.replace("`roles_check`", "`roles`", 1)
    assert no_live != text
    assert any("`roles_check`" in error
               for error in _contract_errors(no_live))

    generator = _body_mutated(text, "Сгенерированные определения ролей не нужны",
                              "Сгенерированные определения ролей обязательны")
    assert generator != text
    assert any("сгенерированные определения ролей не нужны" in error
               for error in _contract_errors(generator))

    no_fork = text.replace("spawn, не `subagent_fork`",
                           "spawn и `subagent_fork`", 1)
    assert no_fork != text
    assert any("spawn, не `subagent_fork`" in error
               for error in _contract_errors(no_fork))


def test_gate_records_before_worktree() -> None:
    """spec: docs/plans/formal-convergence.md#Г3 — Г3: до worktree
    сверяются записи логического гейта и валидатора, вердикт назван."""
    text = SKILL.read_text("utf-8")
    start = text.index("**Worktree.**")
    step = text[start:text.index("**Реализация.**", start)]
    for needle in ("00-logic-report.md", "00-obligations.md", "вердикт"):
        assert needle in step, f"missing {needle}"


# dry-contract Г4: the executor's input is a slice of the spec, not the whole
# dossier. The anchors live in the «Вход по ролям» section of the skill; the
# retired full-spec input reddens.
EXECUTOR_INPUT_ANCHORS = (
    "контракт входа по ролям",
    "каждый работник получает свой контекст",
    "тикет с демо-путём, критериями приёмки и блокирующими рёбрами",
    "пункты «критерии готовности» спеки `docs/plans/<slug>.md` по ссылкам",
    "критериев (к→г)",
    "«рамки» и «ограничения» дословно",
    "инвариант-источник критерия",
    "всей спеки исполнитель не получает",
)
EXECUTOR_RETIRED_INPUT = "и его спека `docs/plans/<slug>.md`"
TICKETS_SKILL = REPO / "skills" / "to-tickets" / "SKILL.md"


def _executor_input_errors(text: str) -> list[str]:
    """Violated executor-slice contract of the ship skill; empty is sound."""
    try:
        body = _parse(text)[1]
    except ValueError as exc:
        return [str(exc)]
    lowered = _normalized_lower(body)
    section = _section(lowered, "вход по ролям")
    if not section:
        return ["executor: missing section «Вход по ролям»"]
    errors = [f"executor input lost {phrase!r}"
              for phrase in EXECUTOR_INPUT_ANCHORS if phrase not in section]
    if EXECUTOR_RETIRED_INPUT in lowered:
        errors.append(f"retired full-spec input {EXECUTOR_RETIRED_INPUT!r} is back")
    return errors


def test_executor_input_slice():
    """spec: docs/plans/dry-contract.md#Г4 — исполнитель ship получает
    тикет, пункты «Готово» по ссылкам критериев (К→Г), «Рамки» и
    «Ограничения» дословно и инвариант-источник критерия, а не всю спеку."""
    text = SKILL.read_text("utf-8")
    assert _executor_input_errors(text) == [], _executor_input_errors(text)
    assert "## Вход по ролям" in text

    dropped = _body_mutated(text, "Всей спеки исполнитель не получает",
                            "Исполнитель читает тикет и всю спеку")
    assert any("всей спеки исполнитель не получает" in error
               for error in _executor_input_errors(dropped)), \
        _executor_input_errors(dropped)

    lost_limits = _body_mutated(text, "«Рамки» и «Ограничения» дословно",
                                "«Рамки» и «Ограничения» пересказом")
    assert any("«рамки» и «ограничения» дословно" in error
               for error in _executor_input_errors(lost_limits)), \
        _executor_input_errors(lost_limits)

    no_section = _body_mutated(text, "## Вход по ролям", "## Вход")
    assert any("missing section" in error
               for error in _executor_input_errors(no_section)), \
        _executor_input_errors(no_section)


TICKET_CRITERIA_BLOCK = "**Критерий как запись.**"
TICKET_INVARIANT_ANCHOR = \
    "ожидание из инварианта называет инвариант-источник"


def _ticket_invariant_source_errors(text: str) -> list[str]:
    """Violated invariant-source rule inside the ticket criteria record."""
    lowered = _normalized_lower(text)
    start = lowered.find(_normalized_lower(TICKET_CRITERIA_BLOCK))
    if start < 0:
        return ["to-tickets: criteria record block is missing"]
    stop = lowered.find("- **блокирующие рёбра**", start)
    block = lowered[start:stop if stop >= 0 else len(lowered)]
    if TICKET_INVARIANT_ANCHOR not in block:
        return ["to-tickets: criteria record lost the invariant-source "
                "expectation"]
    return []


def test_invariant_source_delivered():
    """spec: docs/plans/dry-contract.md#Г4 — критерий с ожиданием из
    инварианта получает инвариант-источник: ship передаёт его исполнителю
    вместе с критерием, нарезка называет источник в поле «ожидание»
    (проверяется блок записи критерия, а не весь файл)."""
    text = SKILL.read_text("utf-8")
    section = _section(_normalized_lower(_parse(text)[1]), "вход по ролям")
    assert "инвариант-источник критерия" in section

    tickets = TICKETS_SKILL.read_text("utf-8")
    assert _ticket_invariant_source_errors(tickets) == [], \
        _ticket_invariant_source_errors(tickets)

    lost = _body_mutated(text, "инвариант-источник критерия",
                         "ожидание критерия")
    assert any("инвариант-источник критерия" in error
               for error in _executor_input_errors(lost)), \
        _executor_input_errors(lost)

    no_source = tickets.replace("инвариант-источник", "инвариант")
    assert any("invariant-source" in error
               for error in _ticket_invariant_source_errors(no_source)), \
        _ticket_invariant_source_errors(no_source)

    moved = tickets.replace(
        "  Ожидание из инварианта называет инвариант-источник — путь и раздел\n"
        "  (`invariant:`). Исполнитель получает его дословно вместе с критерием.\n"
        "  Без источника критерий не доказывает инвариант.\n", "", 1)
    assert moved != tickets
    moved += "\nОжидание из инварианта называет инвариант-источник вне блока.\n"
    assert any("lost the invariant-source" in error
               for error in _ticket_invariant_source_errors(moved)), \
        _ticket_invariant_source_errors(moved)


POST_MERGE_CARRIERS = (SKILL, CANON, METHOD_MIRROR)
REPORT_CARRIERS = (SKILL, CANON, METHOD_MIRROR, ORCHESTRATOR_SKILL)
REPORT_ANCHORS = (
    "отчёт и файл тикета называют имена шагов, код выхода, причину "
    "красного шага",
    "цикл юнита закрыт только после общего слияния, зелёного шага, "
    "записи статусов и синхронизации или названного sync-пробела",
)
CORE_BUNDLES = (
    REPO / "skills" / "ship",
    REPO / "skills" / "orchestrator",
    REPO / "skills" / "pack",
)
ONE_C_RE = re.compile(r"unica|1[cс]-", re.IGNORECASE)


def _post_merge_rule_errors(text: str) -> list[str]:
    """Missing rules of the merge/post-merge contract in one carrier."""
    flat = _normalized_lower(text)
    return [f"post-merge rule lost {anchor!r}"
            for anchor in test_canon_sync.POST_MERGE_ANCHORS
            if anchor not in flat]


def _post_merge_pass_order_errors(text: str) -> list[str]:
    """The pass must reach status readiness and unit merge, run the
    post-merge step, then write merged status."""
    lowered = _normalized_lower(_parse(text)[1])
    section = _section(lowered, "один проход")
    markers = ("**статус готовности и рубеж юнита",
               "**шаг после слияния",
               "**статус влития и синхронизация")
    positions = [section.find(marker) for marker in markers]
    if any(position < 0 for position in positions):
        return ["the pass lost status readiness/unit merge → post-merge "
                "step → merged status order"]
    if positions != sorted(positions):
        return ["the pass step order is not status readiness/unit merge → "
                "post-merge step → merged status"]
    return []


def _report_rule_errors(text: str) -> list[str]:
    """Missing report and cycle-closure rules in one carrier."""
    flat = _normalized_lower(text)
    return [f"report rule lost {anchor!r}"
            for anchor in REPORT_ANCHORS if anchor not in flat]


def test_post_merge_step_and_rollback_contract():
    """spec: docs/plans/post-merge-review.md#Г3 — скилл ship, канон и
    зеркало методов несут один порядок: автоприёмка до слияния, слияние
    без принудительного merge-коммита, шаг после слияния в основном
    checkout до статуса, синхронизации и закрытия юнита; worktree юнита
    остаётся до закрытия юнита, зелёный порядок,
    красный сброс к `base` с проверкой последнего коммита, `base` и
    чистоты, прерывание без повторного слияния и прежний порядок без
    объявления. Мутации порядка, отката, защиты от чужих коммитов и
    негативная проба без объявления краснят проверку."""
    for carrier in POST_MERGE_CARRIERS:
        text = carrier.read_text("utf-8")
        assert _post_merge_rule_errors(text) == [], carrier

    text = SKILL.read_text("utf-8")
    assert _post_merge_pass_order_errors(text) == []

    swapped = text.replace("**Статус готовности и рубеж юнита.",
                           "**TMP_STEP.", 1)
    swapped = swapped.replace("**Шаг после слияния.",
                              "**Статус готовности и рубеж юнита.", 1)
    swapped = swapped.replace("**TMP_STEP.", "**Шаг после слияния.", 1)
    assert swapped != text
    assert _post_merge_pass_order_errors(swapped) != [], \
        "a reversed pass order must redden the contract"

    for old, new, count in (
        ("Автоприёмка идёт до слияния", "Автоприёмка идёт после слияния", -1),
        ("Зелёный шаг разрешает статус и синхронизацию",
         "Зелёный шаг разрешает выход и снос, затем статус и синхронизацию", -1),
        ("Красный шаг возвращает `main` сбросом к значению `merge-base` "
         "текущей попытки",
         "Красный шаг возвращает целевую ветку обратным коммитом", -1),
        ("Коммит должен совпадать с зафиксированным результатом слияния "
         "этой попытки",
         "Перед сбросом проход не сверяет последний коммит", -1),
        ("Проход проверяет `merge-base` предком и пустой вывод "
         "`git status --porcelain`",
         "Проход не проверяет `merge-base` предком и грязь", -1),
        ("чужие коммиты не удаляются", "чужие коммиты удаляются", -1),
        ("Проход останавливается с вопросом, без повторного слияния",
         "Проход повторяет слияние без вопроса", -1),
        ("Без объявления шага после слияния фаза не исполняется",
         "Без объявления шаг после слияния исполняется", -1),
        ("Нет чистого основного checkout — остановка и вопрос оператору",
         "Нет чистого основного checkout — продолжение без вопроса", -1),
        ("Worktree и ветка юнита остаются: сброс не сносит их",
         "Worktree и ветка юнита удаляются", -1),
    ):
        mutated = _body_mutated(text, old, new, count)
        assert _post_merge_rule_errors(mutated) != [], (old, new)


def test_post_merge_report_and_cycle_contract():
    """spec: docs/plans/post-merge-review.md#Г6 — критерий К2.4: отчёт и
    файл тикета называют имена шагов, код выхода и причину красного
    шага; цикл юнита закрыт только после общего слияния, зелёного шага,
    записи статусов и синхронизации или названного sync-пробела. Диапазон
    обзора и путь
    проектного артефакта — критерий тикета 03, здесь его не требуем."""
    for carrier in REPORT_CARRIERS:
        text = carrier.read_text("utf-8")
        assert _report_rule_errors(text) == [], carrier

    text = SKILL.read_text("utf-8")
    for old, new, count in (
        ("Отчёт и файл тикета называют имена шагов, код выхода, причину "
         "красного шага",
         "Отчёт называет только тесты", -1),
        ("Цикл юнита закрыт только после общего слияния, зелёного шага, "
         "записи статусов и синхронизации или названного sync-пробела",
         "Цикл юнита закрыт после записи статусов", -1),
    ):
        mutated = _body_mutated(text, old, new, count)
        assert _report_rule_errors(mutated) != [], (old, new)

    orchestrator = ORCHESTRATOR_SKILL.read_text("utf-8")
    dropped = _body_mutated(
        orchestrator,
        "Отчёт и файл тикета называют имена шагов, код выхода, причину "
        "красного шага",
        "Отчёт называет только тесты", -1)
    assert _report_rule_errors(dropped) != []


def test_core_bundles_have_no_1c_commands():
    """spec: docs/plans/post-merge-review.md#Г6 — ядро не содержит
    1С-команд: поиск `unica` и `1c-` по бандлам ship, orchestrator и pack
    обязан дать пустой вывод при непустом списке файлов."""
    files = [
        path for root in CORE_BUNDLES
        for path in sorted(root.rglob("*"))
        if path.is_file() and "__pycache__" not in path.parts
    ]
    assert files, "the core bundle file list is empty"
    assert ONE_C_RE.search("unica --help")
    assert ONE_C_RE.search("1c-command")
    assert ONE_C_RE.search("1с-команда")
    hits = []
    for path in files:
        text = path.read_text("utf-8", errors="replace")
        for match in ONE_C_RE.finditer(text):
            hits.append((path.relative_to(REPO).as_posix(), match.group(0)))
    assert hits == [], (
        "grep 'unica|1[cс]-' по skills/ship, skills/orchestrator и "
        "skills/pack обязан дать пустой вывод на непустом списке файлов; "
        f"совпадения: {hits}")


REVIEW_CARRIERS = (SKILL, CANON, METHOD_MIRROR, ORCHESTRATOR_SKILL)
CLEANUP_ANCHORS = (
    "Закрытие юнита ведёт основная сессия",
    "После успешной записи `unit: done`",
    "удаляет все ссылки `refs/ontoship/review/<unit>/*`",
    "`git update-ref -d` по списку из `git for-each-ref`",
    "называет число удалённых в отчёте",
    "очистка идемпотентна",
)


def _review_errors(text: str, anchors: tuple[str, ...]) -> list[str]:
    flat = _normalized_lower(text)
    return [anchor for anchor in anchors
            if _normalized_lower(anchor) not in flat]


def test_review_refs_and_report_contract():
    """spec: docs/plans/post-merge-review.md#Г4 — ссылки обзора создаются
    для каждого тикета, именуются `refs/ontoship/review/<unit>/<ticket>/base`
    и `.../tip`, локальные; отчёт и файл тикета называют диапазон и путь
    артефакта из вывода шага или пробел; вопрос «вливать юнит?» задаётся
    один раз перед общим слиянием юнита при флаге пакета в любом режиме,
    ответ «нет» не входит в счётчик, прерывание оставляет следы, режим
    после отказа ревью не возвращает мерж тикета."""
    for carrier in REVIEW_CARRIERS:
        text = carrier.read_text("utf-8")
        assert _review_errors(text, test_canon_sync.REVIEW_REF_ANCHORS) == [], carrier

    text = SKILL.read_text("utf-8")
    body = _normalized_lower(_parse(text)[1])
    status_start = body.find("**статус готовности и рубеж юнита.")
    status_end = body.find("**шаг после слияния.", status_start + 1)
    assert status_start != -1 and status_end != -1
    status_step = body[status_start:status_end]
    for needle in ("вопрос «вливать юнит?»",
                   "слияние отдельного тикета в `main` снято",
                   "ручной `/ship`"):
        assert needle in status_step, (
            f"the status step must carry the unit frontier: missing {needle!r}")
    for old, new in (
        ("Ссылки обзора создаются для каждого тикета независимо от объявления проекта",
         "Ссылки обзора создаются только при объявлении проекта"),
        ("`refs/ontoship/review/<unit>/<ticket>/base`",
         "`refs/heads/review/<unit>/<ticket>/base`"),
        ("`base` — коммит ветки юнита на старте этого тикета",
         "`base` — последний коммит целевой ветки до слияния"),
        ("`tip` — коммит приёмки этого тикета",
         "`tip` — последний коммит ветки юнита"),
        ("Слияние отдельного тикета в `main` снято",
         "Слияние отдельного тикета в `main` идёт после каждого тикета"),
        ("Ссылки локальные и в удалённый репозиторий не отправляются",
         "Ссылки отправляются в удалённый репозиторий"),
        ("Отчёт и файл тикета называют диапазон `git diff <base>..<tip>`",
         "Отчёт и файл тикета не называют диапазон"),
        ("Отсутствие проектного артефакта обзора — пробел отчёта",
         "Отсутствие артефакта обзора — не пробел отчёта"),
        ("Вопрос «вливать юнит?» задаётся один раз перед общим слиянием юнита",
         "Вопрос «вливать юнит?» задаётся на каждый тикет"),
        ("Слияние идёт только после ответа «да»", "Слияние идёт без ответа"),
        ("Ответ «нет» останавливает проход без счётчика и сохраняет коммиты и "
         "строки статуса готовности",
         "Ответ «нет» входит в счётчик доработок"),
        ("Мерж тикета он не возвращает", "Мерж тикета он возвращает"),
        ("Ожидание ответа не ограничено", "Ожидание ответа ограничено"),
        ("прерывание оставляет worktree, ветку юнита и ссылки",
         "прерывание сносит worktree и ветки"),
    ):
        mutated = _body_mutated(text, old, new, count=-1)
        assert _review_errors(mutated, test_canon_sync.REVIEW_REF_ANCHORS) != [], \
            (old, new)


def test_cleanup_review_refs_contract():
    """spec: docs/plans/post-merge-review.md#Г4 — чистку ссылок обзора ведёт
    основная сессия после успешной записи `unit: done`: список из
    `git for-each-ref`, удаление `git update-ref -d`, число удалённых в
    отчёте, идемпотентность; правило есть в зеркале методов и каноне."""
    for carrier in REVIEW_CARRIERS:
        text = carrier.read_text("utf-8")
        assert _review_errors(text, CLEANUP_ANCHORS) == [], carrier

    canon = CANON.read_text("utf-8")
    for old, new in (
        ("Закрытие юнита ведёт основная сессия",
         "Закрытие юнита ведёт оператор"),
        ("`git update-ref -d` по списку из `git for-each-ref`",
         "`git push` ссылок обзора"),
        ("называет число удалённых в отчёте",
         "не называет число удалённых"),
        ("Очистка идемпотентна", "Очистка не идемпотентна"),
    ):
        mutated = _body_mutated(canon, old, new, count=-1)
        assert _review_errors(mutated, CLEANUP_ANCHORS) != [], (old, new)


# --- flow roles: architect and UI tester (specialist-roles-flow 01) ---

ARCHITECT_PHRASES = (
    "маршрут `architect`",
    "на старте прохода проверьте маршрут `architect`",
    "споре о границе",
    "сомнении ревью о смешении ответственности",
    "выходе правки за границу тикета",
    "тикет, диапазон diff, исходные границы, вопрос или находка ревью "
    "и путь worktree",
    "решение в утверждённых границах или эскалацию оператору",
    "архитектор не пишет код и не заменяет критика и ревью-панель",
    "отсутствие маршрута роли, раздела «граница» у тикета или решения "
    "архитектора по возникшему спору останавливает проход",
    "на обычном тикете без спора архитектор не вызывается",
    "`nn-evidence/architect-decision.md`",
)
UI_TESTER_PHRASES = (
    "при наличии `nn-ui-scenario.md`",
    "после базового прогона автоматических тестов",
    "до панели ревью",
    "без сценария ui-проход не создаётся",
    "маршрут `ui-tester` проверяйте только при наличии `nn-ui-scenario.md`",
    "отсутствие маршрута в этот момент останавливает ui-тикет",
    "тикет, ui-сценарий, окружение, диапазон diff и каталог evidence",
    "протокол ui-прохода `nn-evidence/ui-pass.md`",
    "фактическими действиями, наблюдениями, расхождениями, артефактами и "
    "вердиктом по каждому пункту",
    "реальный клиент",
    "координатными мышью и клавиатурой без селекторов",
    "осмотр идёт по изображению экрана",
    "`browser_run_code_unsafe` только с `page.mouse` и `page.keyboard`",
    "`browser_take_screenshot`",
    "запретом селекторов, api, сети и боевых данных",
    "автоматическое прокликивание",
    "вызовы api и чтение дерева элементов не засчитываются как ручной проход",
    "`$dsh_home/ontoship/routes.log`",
    "полем `session`",
    "`session.v*.jsonl.zstd`",
    "`docs/reference/dsh-session-probe.md`",
    "без протокола ui-прохода ui-тикет не принимается",
    "правка после панели, меняющая пункт ui-сценария, запускает перепроверку "
    "этого пункта до merge",
    "ui-тестер не заменяет автотесты",
)


def _role_section_errors(text: str, heading: str,
                         phrases: tuple[str, ...]) -> list[str]:
    """A role section must carry every contract phrase; empty means sound."""
    body = _parse(text)[1]
    lowered = _normalized_lower(body)
    section = _section(lowered, heading)
    errors = [] if section else [f"{heading}: section is missing"]
    errors.extend(f"{heading}: missing phrase {phrase!r}"
                  for phrase in phrases if phrase not in section)
    return errors


def _architect_errors(text: str) -> list[str]:
    return _role_section_errors(text, "архитектор", ARCHITECT_PHRASES)


def _ui_tester_errors(text: str) -> list[str]:
    return _role_section_errors(text, "ui-тестер", UI_TESTER_PHRASES)


def test_architect_contract():
    """spec: docs/plans/specialist-roles-flow.md#Г3 — ship проверяет
    маршрут `architect` на старте прохода, вызывает роль при споре о
    границе, сомнении ревью и выходе правки за границу, передаёт тикет,
    диапазон diff, исходные границы, вопрос или находку ревью и путь
    worktree, останавливается без маршрута, раздела «Граница» или
    решения; на обычном тикете вызова нет.
    Мутации потери условий, входа и остановок краснят контракт."""
    text = SKILL.read_text("utf-8")
    assert _architect_errors(text) == []

    for old, new in (
        ("маршрут `architect`", "маршрут роли"),
        ("тикет, диапазон diff, исходные границы, вопрос или находка "
         "ревью и путь worktree", "тикет и дифф"),
        ("споре о границе", "любом тикете"),
        ("На обычном тикете без спора архитектор не вызывается",
         "Архитектор вызывается на каждом тикете"),
        ("решение в утверждённых границах или эскалацию оператору",
         "решение на усмотрение архитектора"),
    ):
        mutated = _body_mutated(text, old, new)
        assert _architect_errors(mutated), (old, _architect_errors(mutated))


def test_ui_tester_contract():
    """spec: docs/plans/specialist-roles-flow.md#Г5 — ship запускает
    `ui-tester` при наличии UI-сценария после базового прогона тестов и
    до панели, требует протокол `NN-evidence/ui-pass.md`, проверяет
    маршрут только при сценарии, сверяет журнал вызовов по `routes.log`
    и журналу сессии, останавливает UI-тикет без протокола и
    перепроверяет затронутый пункт после панели; без сценария проход не
    создаётся. Мутации потери порядка, запрета подмены и протокола
    краснят контракт."""
    text = SKILL.read_text("utf-8")
    assert _ui_tester_errors(text) == []

    for old, new in (
        ("после базового прогона автоматических тестов",
         "после панели ревью"),
        ("Без протокола UI-прохода UI-тикет не принимается",
         "UI-тикет принимается и без протокола"),
        ("координатными мышью и клавиатурой без селекторов",
         "селекторами и деревом элементов"),
        ("`browser_run_code_unsafe` только с `page.mouse` и `page.keyboard`",
         "`browser_run_code_unsafe` с любым API"),
        ("Без сценария UI-проход не создаётся",
         "UI-проход создаётся для каждого тикета"),
        ("Правка после панели, меняющая пункт UI-сценария, запускает "
         "перепроверку этого пункта до merge",
         "Правка после панели не требует перепроверки"),
    ):
        mutated = _body_mutated(text, old, new)
        assert _ui_tester_errors(mutated), (old, _ui_tester_errors(mutated))


# --- unit-worktree 01: one unit worktree, unit status, session paths ---

UNIT_WORKTREE_CARRIERS = (SKILL, ORCHESTRATOR_SKILL, CANON, METHOD_MIRROR)
UNIT_WORKTREE_ANCHORS = (
    "один изолированный worktree юнита",
    "worktree юнита `.agents/worktrees/<slug>`",
    "ветка `slug` юнита",
    "создаётся один раз от вершины целевой ветки",
    "ветка `main` в worktree юнита не выгружается",
    "между тикетами каталог worktree и ветка юнита не удаляются и не "
    "переключаются",
    "удаление worktree и ветки юнита выполняется только при закрытии",
    "при `unit: done` уборка требует пустого вывода `git status --porcelain` "
    "и отсутствия коммитов, не содержащихся в `main`",
    "при `unit: cancelled` удаление коммитов, не содержащихся в `main`, "
    "требует явного решения оператора",
    "перед сносом каталога выполняется `git worktree unlock`",
    "удаление каталога не удаляет ссылки "
    "`refs/ontoship/review/<unit>/*`",
    "их очистка идёт после записи `unit: done`",
    "обзор строится по ним независимо от каталога",
    "существующий каталог worktree юнита при `unit: open` — штатное "
    "состояние",
)
UNIT_WORKTREE_RETIRED = (
    "новый worktree",
    "снос worktree после каждого тикета",
    "снос worktree после тикета",
)


def _unit_lifecycle_errors(text: str) -> list[str]:
    flat = _normalized_lower(_document_body(text))
    errors = [f"unit worktree rule lost {anchor!r}"
              for anchor in UNIT_WORKTREE_ANCHORS if anchor not in flat]
    errors.extend(f"retired unit worktree rule {anchor!r} is back"
                  for anchor in UNIT_WORKTREE_RETIRED if anchor in flat)
    return errors


def test_unit_worktree_lifecycle_contract() -> None:
    """spec: docs/plans/unit-worktree.md#Г1 — один worktree `.agents/worktrees/<slug>`
    и одна ветка `slug` юнита на весь юнит; `main` в worktree не
    выгружается; между тикетами каталог и ветка не удаляются; уборка только
    при `unit: done` или `unit: cancelled` с их условиями; существующий
    каталог при `unit: open` — штатное состояние.
    spec: docs/plans/unit-worktree.md#Г5 — тот же жизненный цикл в четырёх
    носителях: оба скилла, канон и зеркало методных фаз.
    """
    for carrier in UNIT_WORKTREE_CARRIERS:
        text = carrier.read_text("utf-8")
        assert _unit_lifecycle_errors(text) == [], (carrier,
                                                    _unit_lifecycle_errors(text))

        per_ticket = _body_mutated(
            text,
            "Между тикетами каталог worktree и ветка юнита не удаляются и "
            "не переключаются.",
            "На каждый тикет заводится новый worktree и ветка тикета; "
            "между тикетами их сносят.")
        assert _unit_lifecycle_errors(per_ticket) != [], carrier

        auto_remove = _body_mutated(
            text,
            "удаление коммитов, не содержащихся в `main`, требует явного "
            "решения оператора",
            "удаление коммитов, не содержащихся в `main`, не требует "
            "решения оператора", count=-1)
        assert _unit_lifecycle_errors(auto_remove) != [], carrier


SESSION_PATH_ANCHORS = (
    "рабочий каталог сессии оркестратора и ручного `/ship` — основной "
    "checkout",
    "worktree юнита создаётся один раз вызовом `enter_worktree` с `name` = "
    "`slug` и `from` = вершина `main` из основного checkout",
    "вызов сразу возвращает сессию через `exit_worktree` без удаления "
    "worktree",
    "при существующем каталоге worktree юнита `enter_worktree` повторно не "
    "вызывается",
    "проход проверяет каталог и `git worktree list` и работает по пути",
    "команды тикетов и git-операций над веткой юнита идут с явным "
    "`workdir` worktree юнита",
    "ролям `spawn_role` передаётся явный `cwd` worktree юнита",
    "общее слияние юнита, шаг `post-merge` и синхронизация идут в основном "
    "checkout",
    "гейты `pre-merge` вызываются как `run_gates.py` с `project` = путь "
    "worktree юнита и `workdir` worktree юнита",
    "гейты `post-merge` вызываются с `project` = путь основного checkout и "
    "`workdir` основного checkout",
)
HARNESSES = REPO / "docs" / "reference" / "harnesses.md"
TEXT_STYLE = REPO / "docs" / "reference" / "text-style.md"
HARNESSES_LINK_ANCHORS = (
    "обычные каталоги `.agents/skills` и `.agents/packs`",
    "ссылки на отдельные записи",
    "если в основном checkout нет `.agents/packs`, в worktree создаётся "
    "пустой обычный каталог",
    "перед каждым тикетом и гейтами восстанавливаются отсутствующие или "
    "битые ссылки записей без вложенных ссылок каталога",
    "существующие ссылки записей проверяются на битость",
)
TEXT_STYLE_RETIRED = "подняли worktree — уберите"
TEXT_STYLE_ANCHOR = (
    "создали worktree юнита — уберите его при закрытии или снятии юнита"
)


def _flat_mutated(text: str, old: str, new: str) -> str:
    pattern = re.escape(old).replace(r"\ ", r"\s+")
    mutated = re.sub(pattern, new, text, count=1, flags=re.IGNORECASE)
    assert mutated != text, f"the mutation must change the text: {old!r}"
    return mutated


def _session_path_errors(text: str) -> list[str]:
    flat = _normalized_lower(_document_body(text))
    return [f"session path rule lost {anchor!r}"
            for anchor in SESSION_PATH_ANCHORS if anchor not in flat]


def _harnesses_link_errors(text: str) -> list[str]:
    flat = _normalized_lower(text)
    errors = [f"harnesses entry link rule lost {anchor!r}"
              for anchor in HARNESSES_LINK_ANCHORS if anchor not in flat]
    if "симлинк всего каталога" in flat:
        errors.append("harnesses entry link rule names a directory symlink")
    return errors


def _text_style_errors(text: str) -> list[str]:
    flat = _normalized_lower(text)
    errors = []
    if TEXT_STYLE_RETIRED in flat:
        errors.append("text-style keeps the retired immediate worktree removal")
    if TEXT_STYLE_ANCHOR not in flat:
        errors.append("text-style lost the unit worktree cleanup rule")
    return errors


def test_unit_worktree_session_and_gate_paths() -> None:
    """spec: docs/plans/unit-worktree.md#Г5 — сессия остаётся в основном
    checkout; `enter_worktree` один раз с `from` и сразу `exit_worktree`
    без удаления; повторный вход запрещён; команды с `workdir` worktree
    юнита; роли с явным `cwd`; вызовы `pre-merge` и `post-merge` разведены
    по `project`; ссылки записей и очистка в `harnesses.md` и
    `text-style.md`.
    """
    for carrier in UNIT_WORKTREE_CARRIERS:
        assert _session_path_errors(carrier.read_text("utf-8")) == [], carrier

    harnesses = HARNESSES.read_text("utf-8")
    assert _harnesses_link_errors(harnesses) == []
    symlink = _flat_mutated(harnesses, "ссылки на отдельные записи",
                            "симлинк всего каталога")
    assert _harnesses_link_errors(symlink) != []

    style = TEXT_STYLE.read_text("utf-8")
    assert _text_style_errors(style) == []
    reverted = _flat_mutated(
        style,
        "Создали worktree юнита — уберите его при закрытии или снятии "
        "юнита.",
        "Подняли worktree — уберите.")
    assert _text_style_errors(reverted) != []


# --- unit-worktree 02: unit merge, review ask, closed specs, digest ---

UNIT_MERGE_CARRIERS = (SKILL, ORCHESTRATOR_SKILL, CANON, METHOD_MIRROR)
UNIT_MERGE_ANCHORS = (
    "вопрос «вливать юнит?» задаётся один раз перед общим слиянием юнита",
    "флаг `review_before_merge: true` действует в любом установленном паке",
    "флаг действует в любом режиме ведения тикетов",
    "порядок завершения юнита: общее слияние юнита → шаг `post-merge` → "
    "статусы влития → синхронизация",
    "статусы влития — ровно одна строка `статус: влит <дата>` без хэша",
    "затем идёт синхронизация с `origin` или запись sync-пробела",
    "ответ «нет» останавливает проход без счётчика и сохраняет коммиты "
    "и строки статуса готовности",
)
RETIRED_TICKET_QUESTION = "«вливать?»"
UNIT_CLOSED_SPECS = (
    REPO / "docs/plans/orchestrator-rework-sessions.md",
    REPO / "docs/plans/post-merge-review.md",
    REPO / "docs/plans/workflow-skills.md",
)
SHIP_DIGEST_ANCHORS = (
    "ship/SKILL.md",
    "общем worktree",
    "строка статуса готовности",
    "единое слияние юнита",
)


def _unit_merge_errors(text: str) -> list[str]:
    flat = _normalized_lower(_document_body(text))
    return [anchor for anchor in UNIT_MERGE_ANCHORS
            if _normalized_lower(anchor) not in flat]


def _ticket_question_errors(text: str) -> list[str]:
    return ([RETIRED_TICKET_QUESTION]
            if RETIRED_TICKET_QUESTION in _normalized_lower(text) else [])


def test_unit_merge_once_and_review_ask() -> None:
    """spec: docs/plans/unit-worktree.md#Г3 — общее слияние юнита один
    раз, вопрос «вливать юнит?» один раз при `review_before_merge: true`
    в любом паке и любом режиме, порядок «слияние → post-merge →
    статусы влития → синхронизация» одинаков в четырёх носителях.
    spec: docs/plans/unit-worktree.md#Г6 — вопрос «вливать?» на тикет снят
    из всех четырёх носителей, REVIEW_REF_ANCHORS синхронны."""
    for carrier in UNIT_MERGE_CARRIERS:
        text = carrier.read_text("utf-8")
        assert _unit_merge_errors(text) == [], (carrier,
                                               _unit_merge_errors(text))
        assert _review_errors(
            text, test_canon_sync.REVIEW_REF_ANCHORS) == [], carrier
        assert _ticket_question_errors(text) == [], carrier

    ship = SKILL.read_text("utf-8")
    swapped = _body_mutated(
        ship,
        "статусы влития → синхронизация",
        "синхронизация → статусы влития")
    assert swapped != ship
    assert _unit_merge_errors(swapped) != [], \
        "the synchronisation-before-status mutation must redden the order"

    returned = (ship + "\n\nПоказывает «готово к ревью» и задаёт вопрос "
                       "«вливать?» в том же проходе.\n")
    assert returned != ship
    assert _ticket_question_errors(returned) != [], \
        "the returned per-ticket question must redden the review rule"


def _decisions_section(text: str) -> str:
    match = re.search(r"^## Решения.*?(?=^## |\Z)", text,
                      re.MULTILINE | re.DOTALL)
    return match.group(0) if match else ""


def _closed_spec_errors(path: Path) -> list[str]:
    text = path.read_text("utf-8")
    flat = _normalized_lower(text)
    errors: list[str] = []
    if "updated: 2026-12-27" not in text.split("---", 2)[1]:
        errors.append(f"{path.name}: updated date is not 2026-12-27")
    if "unit-worktree.md" not in _decisions_section(text):
        errors.append(f"{path.name}: Решения misses unit-worktree.md")
    if path.name == "workflow-skills.md":
        if "**г3.**" not in flat:
            errors.append("workflow-skills: Г3 heading is missing")
        if "один проход от worktree до merge" in flat:
            errors.append("workflow-skills: the retired Г3 phrase is back")
        for anchor in (
                "точки остановки из «ограничений» спеки",
                "готовность — коммит в целевой ветке",
                "`origin` — канал синхронизации",
                "проверка `git remote -v` идёт в каждом проходе",
                "sync-пробел"):
            if _normalized_lower(anchor) not in flat:
                errors.append(f"workflow-skills: lost {anchor!r}")
    elif path.name == "orchestrator-rework-sessions.md":
        for retired in ("worktree тикета", "новый worktree",
                        "коммит старта ветки тикета"):
            if retired in flat:
                errors.append(f"rework-sessions: retired {retired!r} is back")
        for anchor in ("общем worktree юнита",
                       "коммит начала этого тикета на общей ветке юнита"):
            if anchor not in flat:
                errors.append(f"rework-sessions: lost {anchor!r}")
        g4 = re.search(r"^- \*\*Г4 —.*?(?=^- \*\*Г5 —)", text,
                       re.MULTILINE | re.DOTALL)
        if g4 is None:
            errors.append("rework-sessions: Г4 section is missing")
        elif "«вливать?»" in _normalized_lower(g4.group(0)):
            errors.append("rework-sessions: the per-ticket review question "
                          "is back")
    elif path.name == "post-merge-review.md":
        for retired in ("выход и снос", "до сноса worktree",
                        "режим «весь юнит» идёт без остановки",
                        "в режиме одного тикета"):
            if retired in flat:
                errors.append(f"post-merge-review: retired {retired!r} is back")
        for anchor in ("шаг после слияния уровня юнита",
                       "пустую строку", "merge-base", "merge-tip",
                       "закрытии юнита", "вопрос «вливать юнит?»"):
            if anchor not in flat:
                errors.append(f"post-merge-review: lost {anchor!r}")
    return errors


def test_unit_closed_specs_pack_and_digest(tmp_path: Path) -> None:
    """spec: docs/plans/unit-worktree.md#Г9 — три закрытые спеки
    переписаны с строками ревизии на unit-worktree.md, Г3 workflow-skills
    сохраняет номер и нормы remote и остановок; три носителя контракта
    пака несут пустой `ONTOSHIP_TICKET` и проходят паритет
    PACK_PHASE_ANCHORS; дайджест ship обновлён с именем бандла."""
    for path in UNIT_CLOSED_SPECS:
        assert _closed_spec_errors(path) == [], (
            path.name, _closed_spec_errors(path))

    rework = (REPO / "docs/plans/orchestrator-rework-sessions.md").read_text(
        "utf-8")
    returned = rework.replace(
        "Вопрос ревью на тикет снят.",
        "Ответ «нет» на вопрос «вливать?» в режиме одного тикета задаёт "
        "новую сессию воркера.", 1)
    assert returned != rework
    seed = tmp_path / "orchestrator-rework-sessions.md"
    seed.write_text(returned, "utf-8")
    assert any("per-ticket review question" in error
               for error in _closed_spec_errors(seed)), \
        _closed_spec_errors(seed)

    for anchor in test_canon_sync.PACK_PHASE_ANCHORS:
        missing = test_canon_sync._missing_carriers(
            anchor, test_canon_sync.PACK_PHASE_CARRIERS)
        assert not missing, (anchor, missing)

    empty_ticket = next(
        anchor for anchor in test_canon_sync.PACK_PHASE_ANCHORS
        if "ONTOSHIP_TICKET" in anchor and "пустую строку" in anchor)
    for index, carrier in enumerate(test_canon_sync.PACK_PHASE_CARRIERS):
        text = carrier.read_text("utf-8")
        mutated = text.replace(
            "`ONTOSHIP_TICKET` = пустую строку `\"\"`", "")
        assert mutated != text, carrier
        seed = tmp_path / f"pack-contract-seed-{index}.md"
        seed.write_text(mutated, "utf-8")
        assert test_canon_sync._missing_carriers(
            empty_ticket, (seed,)) == [seed.as_posix()], carrier

    readme = (REPO / "skills/README.md").read_text("utf-8")
    lines = readme.splitlines()
    start = next((index for index, line in enumerate(lines)
                  if line.startswith("- [ship/]")), None)
    assert start is not None, "skills/README.md lost the ship bundle row"
    row: list[str] = []
    for line in lines[start:]:
        if row and (line.startswith("- ") or line.startswith("#")):
            break
        row.append(line)
    ship_line = " ".join(row)
    flat_ship = _normalized_lower(ship_line)
    for anchor in SHIP_DIGEST_ANCHORS:
        assert anchor.lower() in flat_ship, (
            "ship digest lost", anchor)
    assert ("один проход: worktree, тесты, ревью-панель, merge"
            not in _normalized_lower(readme))

    tests_text = (REPO / "tests/test_skill_ship.py").read_text("utf-8")
    assert "spec: docs/plans/workflow-skills.md#Г3" in tests_text
    workflow = (REPO / "docs/plans/workflow-skills.md").read_text("utf-8")
    assert "**Г3.**" in workflow
