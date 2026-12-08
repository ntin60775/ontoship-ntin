"""Contract for the critic skill — the projection consilium.

The bundle keeps the name ``critic`` and becomes a consilium: three members
on three distinct ``[validation]`` routes read the whole spec and a full
checklist, each with a primary focus; members are isolated; the chairman on
``[agents.critic]`` merges their raw reports without adding findings or
verdicts; the main session triages and writes the gate report. One run per
unit; quorum is two of three; no model fallback. The retired slice wording
stays banned.

spec: docs/plans/critic-consilium.md#Г1 — пункты 1, 7, 9:
      контракт консилиума, отчёт гейта, тесты
invariant: docs/decisions/ontoship-core.md#одно правило качества —
      the contract check can fail
invariant: docs/plans/harness-agnostic.md#готово — skill texts name no
      harness root
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

import test_role_registry  # reuse: the config pool reader, not duplicated

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "critic" / "SKILL.md"
CONFIG = REPO / ".agents" / "config.toml"
ONTOLOGY = REPO / "docs" / "ontology.md"
NAME_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
DESCRIPTION_MAX = 500

FIRST_PASS_PHRASES = (
    "первый проход гейта проекций защищает инварианты проекта",
    "внутреннее качество спеки — второй проход",
    "первый проход читает весь спек и корпус инвариантов",
    "фокуса у него нет",
    "контракт входа по ролям",
    "к первому проходу не применяется",
    "исполнитель первого прохода — отдельный `subagent` на",
    "`[agents.critic]`, последовательно до членов",
    "члены стартуют после его отчёта",
    "`tickets/<slug>/00-consilium/first-pass.md`",
    "каталог `00-consilium/` создаёт первый проход",
    "Консилиум до первого прохода не запускается",
    "Корпус — четыре источника",
    "содержимое читается живьём и растёт без правки скилла",
    "хардкод-списка содержимого корпуса в скилле нет",
    "канон-арбитр целиком",
    "I1–I6 и I8–I10",
    "I7 вне ядра",
    "`invariant:`-маркеры тестов",
    "действующие контракты закрытых спек (`unit: done`)",
    "Открытые спеки (`unit: open`) вне корпуса",
    "Стабильность — принадлежность источнику, не давность",
    "Пометка вытеснения — знак, что контракт спеки больше не действует",
    "`status: deprecated` или `archived`",
    "`Superseded:`",
    "«Заменено.», объявляющая",
    "вытесненной саму спеку — её текст историей",
    "Полный съём снимает весь контракт",
    "`supersedes` в frontmatter спеки-замены",
    "Вытесненная спека в корпус не входит",
    "«Заменено.», называющая заменённый фрагмент и его новый дом",
    "частичный съём",
    "фрагмент контрактом не является",
    "спека остаётся в корпусе",
    "читается по действующему тексту",
    "Объявление текста спеки историей делает пометку полной",
    "Ревизия закрытой спеки — перезапись",
    "решением оператора",
    "приписки не создаются",
    "снятое удалено",
    "история — в git",
    "Критик читает текущую правду",
    "`docs/reference/critic-corpus.md`",
    "в ядре его нет, это опция потребителя",
    "написал свой, бери его",
    "читаются живьём по путям проекта",
    "названный пробел",
    "каждый пункт «Готово»",
    "«Решений», «Рамок» и «Ограничений»",
    "сверяется с корпусом",
    "Нарушение инварианта — P1 по определению",
    "общий путь «принять риск» не применяется",
    "решением оператора об изменении инварианта либо правкой спеки",
    "форма решения называется",
    "жёсткие ERR",
    "I8 — ERR в репозитории метода, WARN у",
    "WARN-гигиена",
    "находкой-гигиеной и P1 не несёт",
    "Расхождение корпуса",
    "канон — арбитр приоритета",
    "не P1 спеки",
    "Предполётная сверка `[agents.critic]`",
    "`list_subagent_models`",
    "одна повторная проба",
    "статус «первый проход выпал»",
    "вердикт не пишется",
    "«инварианты сохранены»",
    "«инварианты задеты»",
    "Вердикт вносит в отчёт гейта основная сессия",
    "отвергнутая триажем находка вердикт «задеты» не несёт",
    "по требованию оператора после правки спеки",
    "новый вердикт заменяет прежний",
)

FOCUS_PHRASES = (
    "три брифа",
    "консилиум читает весь спек и фокус",
    "каждый член получает весь спек целиком",
    "чек-лист критика и восемь проекций",
    "покрытость «Готово», связность, рёбра, демо-пути, честность критериев, "
    "цена доказательства",
    "покрытие, порядок, доказательства, власть, время, окружение, термины, риск",
    "Основная сессия назначает",
    "Фокусы — 3/3/2",
    "ровно один основной фокус",
    "объединение фокусов = восемь",
    "причину выбора маршрута и фокуса в отчёт гейта",
    "Находки вне фокуса принимаются",
)
MEMBER_PHRASES = (
    "`subagent` (spawn, не `subagent_fork`)",
    "Все живые члены стартуют в одном сообщении",
    "Маршруты различны по модели",
    "отчёты других членов и сводка председателя не передаются",
    "`tickets/<slug>/00-consilium/<member>.md`",
    "маршрут, уровень, фокус, статус, находки или «находок нет»",
    "проекция, приоритет P1/P2/P3, место, утверждение, доказательство, "
    "что править",
)
POOL_PHRASES = (
    "Пул валидации — три различных маршрута",
    "секция `[validation]`",
    "Стандартная раскладка — три различных модели по model-части",
    "конкретные маршруты в скилле не хардкодятся",
    "`list_subagent_models`",
    "слот члена выпадает",
    "подмены нет",
    "Живых различных моделей меньше двух — остановка",
    "Пул без трёх живых моделей — два члена, кворум",
)
FAILURE_PHRASES = (
    "Одна повторная проба на члена и на председателя",
    "Живой член — вернул пригодный сырой отчёт",
    "пустой или битый отчёт — выпавший для кворума",
    "Кворум — не меньше двух живых членов",
    "председатель называет выпавшего и его фокус-проекции",
    "Кворумный пробел принимает оператор до нарезки",
    "Падение или битая сводка председателя — одна повторная проба, затем стоп",
    "отчёт гейта не пишется",
    "Подмены маршрута, модели сессии или «ревью исполнителем» нет",
)
CHAIRMAN_PHRASES = (
    "отдельный `subagent` на `[agents.critic]`",
    "Вход: спека, состав",
    "и сырые отчёты",
    "`tickets/<slug>/00-consilium/chairman.md`",
    "покрытие всех восьми проекций",
    "источник (член и маршрут), поддержку, группу дублей",
    "расхождения: конкурирующие находки по одному пункту",
    "молчание члена — не dissent",
    "Новых находок и вердиктов председатель не добавляет",
    "все сырые находки учтены, потерь нет",
    "Битая или неполная сводка — отказ председателя",
    "Основная сессия сверяет сводку с сырыми отчётами",
)
TRIAGE_PHRASES = (
    "Находки сводки проходят триаж основной сессии",
    "подтверждается или отвергается с причиной",
    "оверинжиниринг",
    "Спорное — оператору ask-инструментом хоста",
    "Решения план-гейта не перепрашиваются",
    "«Выбрали не так» — не находка",
    "оператор решает — править спеку или принять риск",
)
REPORT_PHRASES = (
    "`tickets/<slug>/00-projection-report.md`",
    "прогон: дата, спека",
    # critic-canon Г2: the gate report carries the first-pass section and the
    # verdict line; the raw report stays a raw report, not a gate record.
    "первый проход: маршрут, уровень, статус, находки и ссылка на сырой",
    "строку вердикта «инварианты сохранены» или «инварианты задеты»",
    "состав: члены (маршрут, уровень, фокус, статус, идентификатор)",
    "председатель (маршрут, уровень, статус, идентификатор)",
    "ссылки на сырые отчёты и сводку",
    "причина выбора маршрута и фокуса по каждому члену",
    "триаж находок — подтверждена или отвергнута, причина",
    "расхождения и пробелы покрытия, включая кворумный",
    "решения оператора и запись гейта",
    "`to-tickets` проверяет файл и строку вердикта",
)
PROBE_PHRASES = (
    "Ручная проба — исключение",
    "тестовый фикстур в папке юнита, не `docs/plans/`",
    "`tickets/<slug>/00-probe-report.md`",
    "матрицу «засев × член»",
    "Поведенческие ветки кворума и стопа пробой не проверяются — названный пробел",
    # critic-canon Г2, Г4: the first pass is probed separately — the seeded
    # spec is caught, the clean one passes, the consilium stays out.
    "Первый проход пробуется отдельно",
    "сеяная спека с нарушением инварианта корпуса",
    "вердиктом «задеты»",
    "вердиктом «сохранены»",
    "консилиум не запускается",
    "матрицу «сеяние × исход»",
    "Проба проверяет источник 1 (канон)",
    "источники 2–4 пробой не проверяются",
)

SECTIONS = (
    ("первый проход", FIRST_PASS_PHRASES, "first-pass"),
    ("семя и фокусы", FOCUS_PHRASES, "focus"),
    ("члены", MEMBER_PHRASES, "members"),
    ("пул и маршруты", POOL_PHRASES, "pool"),
    ("отказы и кворум", FAILURE_PHRASES, "failure"),
    ("председатель", CHAIRMAN_PHRASES, "chairman"),
    ("триаж", TRIAGE_PHRASES, "triage"),
    ("отчёт и гейт проекций", REPORT_PHRASES, "report"),
    ("ручная проба", PROBE_PHRASES, "probe"),
)

REQUIRED_PHRASES = (
    "один прогон на юнит",
    "весь спек и полный чек-лист",
    "Вход — спека `docs/plans/<slug>.md`",
    "три члена консилиума",
    "председатель сводит",
    "основная сессия триажит",
    "Независимый взгляд на спеку",
    "../ship/references/method-phases.md",
)

# Механизм ревизий (dry-contract Г2): датированные приписки упразднены,
# снятое удалено, история — git; критик читает текущую правду.
CURRENT_TRUTH_PHRASES = (
    "Критик читает текущую правду",
    "Ревизия закрытой спеки — перезапись",
    "приписки не создаются",
    "история — в git",
)
RETIRED_ADDENDA_PHRASES = (
    "живая ревизия закрытой спеки — две формы",
    "датированная приписка",
    "спека читается с приписками",
    "строка, снятая ревизией, контрактом не является",
    "снимающая весь контракт",
)

# The retired plan-critic and slice wording: a return reddens.
RETIRED_PHRASES = (
    "срез",
    "Семя срезов",
    "Исполнение срезов",
    "модель под срез",
    "под срез",
    "динамические срезы",
    "сразу после приёмки последнего тикета",
    "до первого ship",
    "находки оператору до первого ship",
    "модель роли `critic` назначает",
    "рекомендация, не запрет",
    "тикеты юнита целиком",
    "критик плана",
    "powered by",
)


def _pool_models() -> tuple[str, ...]:
    """The pool routes: the config is the single source of values."""
    return tuple(test_role_registry._pool_models(CONFIG.read_text("utf-8")))


def _pool_errors(models: tuple[str, ...]) -> list[str]:
    """The pool invariant: three distinct models by model part (spec)."""
    if not models:
        return ["pool: no routes"]
    errors = []
    if len(models) != 3:
        errors.append(f"pool: {len(models)} routes, want three")
    parts = [model.split("/", 1)[-1] for model in models]
    if len(parts) != len(set(parts)):
        errors.append("pool: the same model twice")
    return errors


def _hardcoded_pool_errors(text: str, models: tuple[str, ...]) -> list[str]:
    """Pool routes a skill must not carry: the config owns the values."""
    return [f"the skill hardcodes {route!r}" for route in models if route in text]


def _corpus_invariant_statements() -> tuple[str, ...]:
    """The invariant statements of the ontology table: the corpus owns the
    content, the skill names the source, never the statements."""
    statements = []
    for line in ONTOLOGY.read_text("utf-8").splitlines():
        if not re.match(r"\|\s*I\d+\s*\|", line):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) > 1 and cells[1]:
            statements.append(cells[1])
    return tuple(statements)


def _hardcoded_corpus_errors(text: str,
                             statements: tuple[str, ...]) -> list[str]:
    """Corpus content a skill must not carry: a dead hardcoded list."""
    lowered = _normalized_lower(text)
    return [f"the skill hardcodes corpus content {statement!r}"
            for statement in statements if statement.lower() in lowered]


def _ontology_invariant_ids() -> tuple[str, ...]:
    """The invariant IDs the ontology table declares, in order."""
    return tuple(m.group(1) for m in re.finditer(
        r"^\|\s*(I\d+)\s*\|", ONTOLOGY.read_text("utf-8"),
        flags=re.MULTILINE))


def _declared_invariant_ids(text: str) -> set[str]:
    """Invariant IDs the skill names, ranges expanded (I1–I6 and I8–I10)."""
    ids = set(re.findall(r"\bI\d+\b", text))
    for start, end in re.findall(r"I(\d+)–I(\d+)", text):
        ids.update(f"I{number}" for number in range(int(start), int(end) + 1))
    return ids


def _undeclared_invariant_ids(ids: tuple[str, ...], text: str) -> list[str]:
    """Ontology invariants the skill does not name; I7 is outside the core."""
    declared = _declared_invariant_ids(text)
    return [invariant for invariant in ids
            if invariant != "I7" and invariant not in declared]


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
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _normalized_lower(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower())


def _drop_phrase(text: str, phrase: str) -> str:
    pattern = re.escape(phrase).replace("\\ ", r"\s+")
    return re.sub(pattern, "", text, flags=re.IGNORECASE)


def _section(body: str, heading: str) -> str:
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
    if "disable-model-invocation" in fields:
        errors.append("frontmatter: disable-model-invocation must be absent — "
                      "the consilium is a model-invoked skill")

    lowered = _normalized_lower(body)
    for phrase in REQUIRED_PHRASES:
        if phrase.lower() not in lowered:
            errors.append(f"body: missing required phrase {phrase!r}")
    for phrase in RETIRED_PHRASES:
        if phrase.lower() in lowered:
            errors.append(f"body: retired phrase {phrase!r} is back")
    for phrase in RETIRED_ADDENDA_PHRASES:
        if phrase.lower() in lowered:
            errors.append(f"body: addenda mechanism phrase {phrase!r} is back")

    for heading, phrases, label in SECTIONS:
        section = _normalized_lower(_section(body, heading))
        if not section:
            errors.append(f"{label}: missing section «{heading}»")
            continue
        for phrase in phrases:
            if phrase.lower() not in section:
                errors.append(f"{label}: section «{heading}» lost {phrase!r}")

    for root in (".dsh", ".zcode", ".qoder"):
        if root in text:
            errors.append(f"forbidden harness root {root!r}")
    return errors


def test_skill_is_a_discoverable_directory_bundle():
    """spec: docs/plans/critic-consilium.md#Г1 — пункт 1: имя бандла
    critic сохраняется, контракт — консилиум."""
    assert SKILL.is_file(), "the critic skill is missing"
    fields, _ = _parse(SKILL.read_text("utf-8"))
    assert fields["name"] == "critic"
    assert SKILL.parent.name == fields["name"]
    assert 3 <= len(_unquote(fields["description"])) <= DESCRIPTION_MAX
    assert _contract_errors(SKILL.read_text("utf-8")) == []


def test_skill_is_model_invoked_before_slicing():
    """spec: docs/plans/critic-consilium.md#Г1 — пункт 1: агент
    запускает консилиум после план-гейта, до нарезки; один прогон."""
    fields, body = _parse(SKILL.read_text("utf-8"))
    assert "disable-model-invocation" not in fields
    lowered = _normalized_lower(body)
    assert "агент запускает консилиум" in lowered
    assert "сразу после утверждения спеки на план-гейте" in lowered
    assert "до нарезки" in lowered
    assert "не командой оператора" in lowered
    assert "один прогон на юнит" in lowered


def test_members_read_the_whole_spec_with_three_two_three_focuses():
    """spec: docs/plans/critic-consilium.md#Г1 — пункт 1, решение 1:
    три члена, весь спек, фокусы 3/3/2, покрытие восьми, находки вне
    фокуса принимаются."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = _normalized_lower(_section(body, "семя и фокусы"))
    assert section, "section «Семя и фокусы» is missing"
    for phrase in FOCUS_PHRASES:
        assert phrase.lower() in section, f"the focus contract lost {phrase!r}"


def test_members_are_isolated_and_write_raw_reports():
    """spec: docs/plans/critic-consilium.md#Г1 — пункты 1, 7, решение 8:
    spawn в одном сообщении, изоляция, сырой отчёт члена."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = _normalized_lower(_section(body, "члены"))
    assert section, "section «Члены» is missing"
    for phrase in MEMBER_PHRASES:
        assert phrase.lower() in section, f"the member contract lost {phrase!r}"


def test_pool_routes_are_distinct_and_dead_routes_do_not_substitute():
    """spec: docs/plans/critic-consilium.md#Г2 — пункт 2, решения 2,
    6, 9: три различных маршрута, мёртвый слот выпадает."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = _normalized_lower(_section(body, "пул и маршруты"))
    assert section, "section «Пул и маршруты» is missing"
    for phrase in POOL_PHRASES:
        assert phrase.lower() in section, f"the pool contract lost {phrase!r}"


def test_quorum_and_chairman_failure_stop_the_pass():
    """spec: docs/plans/critic-consilium.md#Г1 — решения 3, 9, 10:
    кворум 2 из 3, выпавший и его фокус, стоп председателя."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = _normalized_lower(_section(body, "отказы и кворум"))
    assert section, "section «Отказы и кворум» is missing"
    for phrase in FAILURE_PHRASES:
        assert phrase.lower() in section, f"the failure contract lost {phrase!r}"


def test_chairman_merges_without_findings_or_verdicts():
    """spec: docs/plans/critic-consilium.md#Г1 — решение 5: вход
    председателя, сводка с атрибуцией, без новых находок и вердиктов."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = _normalized_lower(_section(body, "председатель"))
    assert section, "section «Председатель» is missing"
    for phrase in CHAIRMAN_PHRASES:
        assert phrase.lower() in section, f"the chairman contract lost {phrase!r}"


def test_triage_keeps_operator_decisions_and_plan_gate():
    """spec: docs/plans/critic-consilium.md#Г1 — triage: подтверждение
    с причиной, спорное оператору, решения план-гейта не перепрашиваются."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = _normalized_lower(_section(body, "триаж"))
    assert section, "section «Триаж» is missing"
    for phrase in TRIAGE_PHRASES:
        assert phrase.lower() in section, f"the triage contract lost {phrase!r}"


def test_gate_report_is_the_file_to_tickets_reads():
    """spec: docs/plans/critic-consilium.md#Г7 — пункт 7, решение 8:
    файл гейта, состав, ссылки, триаж, решения, запись."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = _normalized_lower(_section(body, "отчёт и гейт проекций"))
    assert section, "section «Отчёт и гейт проекций» is missing"
    for phrase in REPORT_PHRASES:
        assert phrase.lower() in section, f"the report contract lost {phrase!r}"


def test_manual_probe_is_an_exception_not_a_gate():
    """spec: docs/plans/critic-consilium.md#Г10 — пункт 10, решение 11:
    ручная проба, фикстур в папке юнита, матрица, названный пробел."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = _normalized_lower(_section(body, "ручная проба"))
    assert section, "section «Ручная проба» is missing"
    for phrase in PROBE_PHRASES:
        assert phrase.lower() in section, f"the probe contract lost {phrase!r}"


def test_skill_hardcodes_no_pool_route():
    """spec: docs/plans/registry-source.md#Г3 — маршруты членов берутся
    из [validation], в скилле не хардкодятся; всаженный маршрут из конфига
    краснит проверку."""
    text = SKILL.read_text("utf-8")
    models = _pool_models()
    assert _hardcoded_pool_errors(text, models) == []
    planted = text + f"\nМаршрут члена: `{models[0]}`.\n"
    assert _hardcoded_pool_errors(planted, models)


def test_skill_hardcodes_no_corpus_content():
    """spec: docs/plans/critic-canon.md#Г2 — Г2: корпус читается живьём
    из четырёх источников и растёт без правки скилла; хардкод-списка
    содержимого корпуса в скилле нет. Проба сажает утверждение инварианта из
    онтологии — проверка краснит. Ревью-панель P3-7: объявленный диапазон
    инвариантов — якорь: новый I11 в онтологии без правки скилла краснит, а
    сужение диапазона в скилле теряет I10."""
    text = SKILL.read_text("utf-8")
    statements = _corpus_invariant_statements()
    assert len(statements) >= 8, "the ontology invariant table is not readable"
    assert _hardcoded_corpus_errors(text, statements) == []
    planted = text + f"\nКорпус: {statements[0]}.\n"
    assert _hardcoded_corpus_errors(planted, statements)

    ids = _ontology_invariant_ids()
    assert len(ids) >= 9, "the ontology invariant table is not readable"
    assert _undeclared_invariant_ids(ids, text) == []
    assert _undeclared_invariant_ids(ids + ("I11",), text) == ["I11"]
    narrowed = _drop_phrase(text, "I10")
    assert narrowed != text
    assert _undeclared_invariant_ids(ids, narrowed) == ["I10"]


def test_catalog_names_the_first_pass():
    """spec: docs/plans/critic-canon.md#Г2 — Г2: обязательный первый
    проход — носитель гейта, поэтому description, whenToUse и индекс бандлов
    зовут его, а не только консилиум (ревью-панель P3-9)."""
    fields, _ = _parse(SKILL.read_text("utf-8"))
    assert "первый проход" in _unquote(fields["description"]).lower()
    assert "первый проход" in fields["whenToUse"].lower()
    index = (REPO / "skills" / "README.md").read_text("utf-8").lower()
    assert "первый проход" in index


def test_first_pass_norm():
    """spec: docs/plans/critic-canon.md#Г2 — Г2: первый проход — отдельный
    ребёнок `[agents.critic]` последовательно до членов; корпус из четырёх
    живых источников с локатором через документ-переопределение; diff
    утверждений (единица — пункты «Готово», «Решений», «Рамок»,
    «Ограничений»); нарушение инварианта — P1 по определению и «принять риск»
    не применяется; форма снятия; единый литерал вердикта; правило отказа
    (одна повторная проба → стоп, статус «первый проход выпал»); повторный
    проход по требованию оператора; приписки закрытых спек. Якоря красны на
    базовом коммите по отсутствию первого прохода."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    body = _parse(text)[1]
    section = _normalized_lower(_section(body, "первый проход"))
    assert section, "section «Первый проход» is missing"
    for phrase in FIRST_PASS_PHRASES:
        assert phrase.lower() in section, (
            f"the first-pass contract lost {phrase!r}")


def test_pool_routes_come_from_config_and_are_distinct():
    """spec: docs/plans/registry-source.md#Г3 — значения пула читаются
    из конфига, инвариант — три различных модели по model-части; пустой пул
    и дубль красные, одна модель на двух провайдерах не различна."""
    models = _pool_models()
    _provider, _separator, model_part = models[0].partition("/")
    assert _pool_errors(models) == []
    assert _pool_errors(())
    assert _pool_errors((models[0], models[0], models[1]))
    assert _pool_errors((models[0], f"other-provider/{model_part}", models[2]))


def test_retired_slice_and_plan_critic_wording_is_banned():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    planting any retired slice or plan-critic phrase reddens the contract."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    for phrase in RETIRED_PHRASES:
        planted = text + f"\n{phrase.capitalize()}.\n"
        errors = _contract_errors(planted)
        assert any(f"retired phrase {phrase!r}" in error for error in errors), \
            (phrase, errors)


def test_contract_check_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    the contract rejects a model-invocation flag, a lost gate file, a lost
    quorum, a lost chairman ban and a leaked harness root."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    model_locked = text.replace("---\n", "---\ndisable-model-invocation: true\n", 1)
    assert any("disable-model-invocation" in error
               for error in _contract_errors(model_locked))

    no_gate = text.replace("`tickets/<slug>/00-projection-report.md`",
                           "`tickets/<slug>/`", 1)
    assert any("00-projection-report.md" in error
               for error in _contract_errors(no_gate))

    no_quorum = text.replace("Кворум — не меньше двух живых членов",
                             "Кворум — не меньше одного", 1)
    assert any("Кворум — не меньше двух" in error
               for error in _contract_errors(no_quorum))

    no_ban = text.replace("Новых находок и вердиктов председатель не добавляет",
                          "Председатель добавляет находки", 1)
    assert any("Новых находок и вердиктов" in error
               for error in _contract_errors(no_ban))

    leaked = text + "\nЗапусти проекции из .zcode/skills.\n"
    assert any(".zcode" in error for error in _contract_errors(leaked))


@pytest.mark.parametrize("phrase", REQUIRED_PHRASES)
def test_every_required_phrase_has_a_failing_probe(phrase: str):
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    removing any required phrase reddens the contract."""
    text = SKILL.read_text("utf-8")
    mutated = _drop_phrase(text, phrase)
    assert mutated != text, f"the mutation must remove {phrase!r}"
    errors = _contract_errors(mutated)
    assert any(f"missing required phrase {phrase!r}" in error
               for error in errors), errors


SCOPED_PROBE_CASES = tuple(
    (label, heading, phrase)
    for heading, phrases, label in SECTIONS
    for phrase in phrases
)


@pytest.mark.parametrize(
    ("label", "heading", "phrase"), SCOPED_PROBE_CASES,
    ids=[f"{label}:{phrase[:24]}" for label, _heading, phrase in SCOPED_PROBE_CASES])
def test_every_scoped_phrase_has_a_failing_probe(label: str, heading: str,
                                                 phrase: str):
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    removing any scoped phrase reddens its section check."""
    text = SKILL.read_text("utf-8")
    mutated = _drop_phrase(text, phrase)
    assert mutated != text, f"the mutation must remove {phrase!r}"
    errors = _contract_errors(mutated)
    assert any(f"{label}: section «{heading}» lost {phrase!r}" in error
               for error in errors), errors


def test_no_forbidden_harness_root():
    """invariant: docs/plans/harness-agnostic.md#готово — no harness-specific
    skill root in skill texts."""
    text = SKILL.read_text("utf-8")
    for root in (".dsh", ".zcode", ".qoder"):
        assert root not in text
        leaked = text + f"\nInstall into {root}/skills instead.\n"
        assert any(root in error for error in _contract_errors(leaked))


def test_critic_anchors_to_the_bundle_section():
    """spec: docs/plans/canon-section-in-bundles.md#Г2 — шапка критика
    называет методную секцию бандла; путь канона уходит из тела."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    lowered = _normalized_lower(body)
    assert "../ship/references/method-phases.md" in lowered
    assert "docs/decisions/ontoship-core.md" not in lowered

    text = SKILL.read_text("utf-8")
    relinked = text.replace("../ship/references/method-phases.md",
                            "docs/decisions/ontoship-core.md")
    assert any("../ship/references/method-phases.md" in error
               for error in _contract_errors(relinked))


def test_first_pass_reads_whole_spec():
    """spec: docs/plans/dry-contract.md#Г4 — критик первый проход читает
    весь спек и корпус инвариантов, фокуса у него нет; консилиум читает
    весь спек и фокус. Вход исполнителя (тикет и пункты «Готово») к
    первому проходу не применяется."""
    text = SKILL.read_text("utf-8")
    body = _parse(text)[1]
    first = _normalized_lower(_section(body, "первый проход"))
    assert "первый проход читает весь спек и корпус инвариантов" in first
    for phrase in ("фокуса у него нет", "контракт входа по ролям",
                   "к первому проходу не применяется"):
        assert phrase in first, f"first pass input lost {phrase!r}"

    focus = _normalized_lower(_section(body, "семя и фокусы"))
    for phrase in ("консилиум читает весь спек и фокус",
                   "каждый член получает весь спек целиком"):
        assert phrase in focus, f"consilium input lost {phrase!r}"

    narrowed, hits = re.subn(
        re.escape("первый проход читает весь спек и корпус инвариантов")
        .replace(r"\ ", r"\s+"),
        "первый проход читает пункты «Готово» и корпус инвариантов",
        text, count=1)
    assert hits == 1
    assert any("первый проход читает весь спек" in error
               for error in _contract_errors(narrowed)), _contract_errors(narrowed)

    sliced, hits = re.subn(
        re.escape("консилиум читает весь спек и фокус").replace(r"\ ", r"\s+"),
        "консилиум читает фокус", text, count=1, flags=re.IGNORECASE)
    assert hits == 1
    assert any("консилиум читает весь спек и фокус" in error
               for error in _contract_errors(sliced)), _contract_errors(sliced)


def test_critic_reads_current_truth_no_addenda():
    """spec: docs/plans/dry-contract.md#Г2 — ревизия закрытой спеки —
    перезапись действующего текста решением оператора; приписки не
    создаются, снятое удалено, история — git; критик читает текущую
    правду. К7.1: на базе красный."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == [], _contract_errors(text)

    first = _normalized_lower(_section(_parse(text)[1], "первый проход"))
    for phrase in CURRENT_TRUTH_PHRASES:
        assert phrase.lower() in first, \
            f"first pass lost current-truth phrase {phrase!r}"

    for phrase in RETIRED_ADDENDA_PHRASES:
        planted = text + f"\n{phrase.capitalize()}.\n"
        assert any(f"addenda mechanism phrase {phrase!r}" in error
                   for error in _contract_errors(planted)), \
            f"returning {phrase!r} must redden the revision contract"

    for phrase in CURRENT_TRUTH_PHRASES:
        dropped = _drop_phrase(text, phrase)
        assert dropped != text, f"the mutation must remove {phrase!r}"
        assert any(f"lost {phrase!r}" in error
                   for error in _contract_errors(dropped)), \
            f"dropping {phrase!r} must redden the revision contract"


def _mark(path: Path) -> tuple[str, str]:
    """Frontmatter status and body live from the corpus file; the test pins
    only that the mark's declared scope is what the corpus carries."""
    fields, body = _parse(path.read_text("utf-8"))
    return fields.get("status", ""), body


def test_supersession_marks_preserved_and_distinguished():
    """spec: docs/plans/dry-contract.md#Г2 — пометки вытеснения
    сохраняются; полный съём (status archived/deprecated, Superseded:,
    supersedes in frontmatter, «Заменено.», объявляющая текст историей)
    снимает весь контракт и выводит спеку из корпуса, частичный
    («Заменено.», называющая фрагмент) оставляет спеку в корпусе.
    Решение оператора Р5-A. К7.2: на базе красный."""
    text = SKILL.read_text("utf-8")
    first = _normalized_lower(_section(_parse(text)[1], "первый проход"))
    for phrase in ("`superseded:`", "«заменено.», объявляющая",
                   "вытесненной саму спеку — её текст историей",
                   "объявление текста спеки историей делает пометку полной",
                   "полный съём снимает весь контракт",
                   "«заменено.», называющая заменённый фрагмент",
                   "частичный съём",
                   "фрагмент контрактом не является",
                   "спека остаётся в корпусе",
                   "читается по действующему тексту"):
        assert phrase in first, f"distinction lost {phrase!r}"

    plans = REPO / "docs" / "plans"
    full = {}
    for name in ("review-slices", "entry-and-continuity"):
        status, body = _mark(plans / f"{name}.md")
        full[name] = (status, body)
    assert full["review-slices"][0] == "archived"
    assert "> superseded:" in _normalized_lower(full["review-slices"][1])
    assert "остаётся историей" in _normalized_lower(
        full["entry-and-continuity"][1])

    partial = {}
    for name in ("evidence-verification", "formal-convergence"):
        partial[name] = _mark(plans / f"{name}.md")
        assert partial[name][0] == "active"
        assert "> **заменено.**" in _normalized_lower(partial[name][1])

    for phrase in ("Объявление текста спеки историей делает пометку полной",
                   "частичный съём"):
        weakened = _drop_phrase(text, phrase)
        assert weakened != text, f"the mutation must remove {phrase!r}"
        assert _contract_errors(weakened), \
            f"dropping {phrase!r} must redden the distinction"

    no_superseded, hits = re.subn(re.escape("`Superseded:`"), "", text, count=1)
    assert hits == 1
    assert any("Superseded" in error
               for error in _contract_errors(no_superseded)), \
        _contract_errors(no_superseded)
