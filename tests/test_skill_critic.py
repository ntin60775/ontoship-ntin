"""Contract for the critic skill — the projection consilium.

The bundle keeps the name ``critic`` and becomes a consilium: every declared
projection is its own subagent with its own brief; routes are dealt round the
``[validation]`` pool — the first projection on the first route, the second on
the second, and so on, so neighbouring projections never share a model family
while the pool allows it. The pool is at least two distinct model families, not
three distinct routes: a single-route pool and a duplicate family are preflight
errors. A dead route drops the projection — no substitution. Quorum is at least
two live projections; fewer stops the run and asks the operator. Members are
isolated; the chairman on ``[agents.critic]`` merges their raw reports without
adding findings or verdicts; the main session triages and writes the gate
report. One run per unit. The retired slice wording stays banned.

spec: docs/plans/delegation-presets.md#Г2 —
      проекция = субагент, раздача маршрутов по кругу, пул из двух семейств,
      мёртвый маршрут выбивает проекцию, кворум двух живых проекций
invariant: docs/decisions/ontoship-core.md#одно правило качества —
      the contract check can fail
invariant: docs/reference/harnesses.md#что-это-значит-для-проекта — skill texts name no
      harness root
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "critic" / "SKILL.md"
# The active layout is the pool source now: routes carry the declared
# `family` field, and the pool lists route names. The critic contract is
# checked against this test-owned document, not against a shipped template.
LAYOUTS_DOCUMENT = """\
version: 1
peak_windows: []
routes:
  - name: q38
    family: qwen3.8-flash
  - name: glm-high
    family: glm-5.4
  - name: qmax
    family: qwen4-max
  - name: cash
    family: deepseek-flash
  - name: cash-plan
    family: deepseek-flash
layouts:
  - name: critic-probe
    active: true
    pool: [q38, glm-high, qmax]
    roles:
      chairman: q38
"""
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
    "исполнитель первого прохода — отдельный `spawn_role` роли",
    "`critic` из активной раскладки, последовательно до членов",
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
    "Пометка вытеснения снимает контракт спеки целиком или её названный",
    "фрагмент",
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
    "действующего текста решением оператора",
    "приписки не создаются",
    "снятое удалено",
    "история — в git",
    "Критик читает текущую правду",
    "`docs/reference/critic-corpus.md`",
    "в ядре его нет, это опция потребителя",
    "написал свой — берите его",
    "читаются живьём по путям проекта",
    "названный пробел",
    "каждый пункт «Критерии готовности»",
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
    "Предполётная сверка",
    "`roles_check`",
    "маршрут роли `critic` отдаёт `spawn_role`",
    "одна повторная проба",
    "статус «первый проход выпал»",
    "вердикт не пишется",
    "«инварианты сохранены»",
    "«инварианты задеты»",
    "Вердикт вносит в отчёт гейта основная сессия",
    "отвергнутая триажем находка вердикт «задеты» не несёт",
    "каждый повторный первый проход",
    "после правки спеки и отдельного явного подтверждения оператора на эту ревизию",
    "прежнее подтверждение на следующий повтор не переносится",
    "подтверждение — ask-вопрос оператору либо явный ответ оператора в сессии",
    "один вопрос на повтор",
    "номер повтора и ответ оператора записываются в отчёт гейта",
    "без свежего подтверждения повтор не запускается",
    "вердикт не переписывается",
    "новый вердикт заменяет прежний",
    "один прогон на юнит и запрет повторного консилиума не меняются",
)

# Ticket 01 («Готово» Г1): the eight projections and their one-sentence
# definitions. Names and wording are pinned; a dropped definition, a retired
# name or a returned «all eight are mandatory» rule reddens the contract.
LENSES = (
    ("покрытие",
     "у каждого обещания цели и рамок есть пункт «Критерии готовности» с критерием"),
    ("зависимости",
     "ни один пункт не требует результата более позднего; блокирующие "
     "рёбра нарезки выразимы"),
    ("доказательства",
     "у каждого пункта «Критерии готовности» назван носитель доказательства и его цена"),
    ("полномочия",
     "спека не принимает решений, принадлежащих оператору: канон, "
     "публичный API, данные, безопасность, деньги"),
    ("сроки",
     "длительности, окна, ожидания и параллельность названы; план "
     "влезает в бюджет времени"),
    ("окружение",
     "предположения о хосте, версиях, провайдерах, плагинах и путях "
     "названы"),
    ("термины",
     "одно слово — одно значение, совпадающее с каноном"),
    ("отказы",
     "что ломается, что с данными и текущими прогонами, как откатить"),
)
LENS_PHRASES = tuple(f"{name} — {definition}" for name, definition in LENSES)

FOCUS_PHRASES = (
    "Семя консилиума — чек-лист критика и проекции валидации плана",
    "Основная сессия объявляет проекции под спеку",
    "минимум четыре",
    "каждый пропуск — с причиной в отчёт гейта",
    "генерирует по брифу на каждую объявленную проекцию",
    "чек-лист: покрытость раздела «Критерии готовности», связность, рёбра, "
    "демо-пути, честность "
    "критериев, цена доказательства",
    *LENS_PHRASES,
    "Каждый бриф — весь спек целиком и одна проекция",
    "не часть спеки и не группа проекций",
    "число брифов равно числу объявленных проекций",
    "консилиум читает весь спек и фокус",
    "каждый член получает весь спек целиком и свою проекцию",
    "Группировать проекции на одного члена запрещено",
    "Находки вне проекции принимаются",
)
MEMBER_PHRASES = (
    "Член консилиума — `spawn_role` (spawn, не `subagent_fork`) одной "
    "объявленной проекции",
    "своя проекция — свой бриф и сырой отчёт",
    "Двух проекций на одного члена не бывает",
    "Маршрут члена отдаёт `spawn_role` со слотом `pool`",
    "провайдер, модель и уровень приходят из активной",
    "Все живые члены стартуют в одном сообщении",
    "Вход члена — только спека, названные документы, чек-лист и его проекция",
    "отчёты других членов и сводка председателя не передаются",
    "`tickets/<slug>/00-consilium/<member>.md`",
    "маршрут, уровень, проекция, статус, находки или «находок нет»",
    "проекция, приоритет P1/P2/P3, место, утверждение, доказательство, "
    "что править",
)
POOL_PHRASES = (
    "Пул валидации — минимум два различных семейства моделей",
    "Пул и его маршруты несёт активная раскладка хоста",
    "Семейство — объявленное поле маршрута",
    "`family`, а не идентификатор модели",
    "несут одно семейство",
    "отвергает схема",
    "Конкретные маршруты в скилле не хардкодятся",
    "Раздача маршрутов — по кругу на стороне плагина",
    "`spawn_role` со слотом",
    "первой объявленной проекции первый маршрут пула, второй —",
    "после последнего маршрута счёт идёт сначала",
    "Соседние проекции не должны оказаться на одном семействе моделей, "
    "пока пул это позволяет",
    "Порядок объявленных проекций фиксируется до спавна",
    "раздача, активная раскладка, профиль и причина выбора маршрута",
    "Сверьте покрытие до спавна",
    "Пробел, пул без двух семейств",
    "маршруты не угадываются",
    "Мёртвый маршрут: `spawn_role` отказывает на предполётной проверке",
    "подмены нет",
)
FAILURE_PHRASES = (
    "Одна повторная проба на проекцию и на председателя",
    "Живая проекция — субагент вернул пригодный сырой отчёт",
    "пустой или битый отчёт — выпавшая для кворума проекция",
    "Кворум — не меньше двух живых проекций",
    "председатель называет выпавшие проекции",
    "Меньше двух — стоп и вопрос оператору",
    "Кворумный пробел принимает оператор до нарезки",
    "Выпавшая проекция не подменяется: ни другим маршрутом, ни другой "
    "проекцией",
    "Падение или битая сводка председателя — одна повторная проба, затем стоп",
    "отчёт гейта не пишется",
    "Подмены маршрута, модели сессии или «ревью исполнителем» нет",
)
CHAIRMAN_PHRASES = (
    "отдельный `spawn_role` роли `chairman`",
    "Вход: спека, состав",
    "и сырые отчёты",
    "`tickets/<slug>/00-consilium/chairman.md`",
    "покрытие объявленного набора проекций",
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
    "состав: члены (маршрут, уровень, проекция, статус, идентификатор)",
    "председатель (маршрут, уровень, статус, идентификатор)",
    "ссылки на сырые отчёты и сводку",
    "причина выбора маршрута и проекции по каждому члену",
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
    "каждая объявленная проекция — отдельный субагент",
    "минимум четыре",
    "каждый пропуск — с причиной в отчёт гейта",
    "покрытие объявленного набора проекций",
    *LENS_PHRASES,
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
    "назови пропуск и остановись",
    "находки оператору до первого ship",
    "модель роли `critic` назначает",
    "рекомендация, не запрет",
    "тикеты юнита целиком",
    "критик плана",
    "powered by",
)


# The retired consilium shape: projection groups per member (3/3/2), a fixed
# three-member pool and the «all eight are mandatory» rule. A return reddens;
# the skill carries none of these.
RETIRED_CONSILIUM_PHRASES = (
    "3/3/2",
    "три члена консилиума",
    "три брифа",
    "Пул валидации — три различных маршрута",
    "Стандартная раскладка — три различных модели",
    "Пул без трёх живых моделей",
    "покрытие всех восьми проекций",
    "все восемь обязательны",
    "проекции: покрытие, порядок, доказательства, власть",
)

# Ticket 01: the retired projection names. They survive only as ordinary words
# («порядок объявленных проекций», «принять риск»); a bullet that opens a
# projection with one of them is the retired name coming back.
OLD_LENS_NAMES = ("порядок", "власть", "время", "риск")


def _active_pool() -> tuple[str, ...]:
    """The pool route names of the active test layout."""
    text = LAYOUTS_DOCUMENT
    block = "\n" + text.split("\nlayouts:\n", 1)[1]
    for chunk in re.split(r"\n  - name: ", block)[1:]:
        if "active: true" not in chunk:
            continue
        match = re.search(r"pool:\s*\[([^\]]*)\]", chunk)
        assert match, "the active layout carries no pool"
        return tuple(part.strip() for part in match.group(1).split(",")
                     if part.strip())
    raise AssertionError("the test layout has no active layout")


def _route_families() -> dict[str, str]:
    """route name -> declared `family` of the test layout."""
    text = LAYOUTS_DOCUMENT
    block = text.split("\nroutes:\n", 1)[1].split("\nlayouts:\n", 1)[0]
    families: dict[str, str] = {}
    current: str | None = None
    for line in block.splitlines():
        name = re.match(r"\s*-\s+name:\s*(\S+)", line)
        if name:
            current = name.group(1)
            continue
        family = re.match(r"\s+family:\s*(\S+)", line)
        if family and current:
            families[current] = family.group(1)
    assert families, "the test layout carries no route families"
    return families


def _pool_models() -> tuple[str, ...]:
    """The pool routes: the active layout is the single source of values."""
    return _active_pool()


def _family(route: str, families: dict[str, str] | None = None) -> str:
    """The declared `family` field of a route, never the model id."""
    table = _route_families() if families is None else families
    return table[route]


def _pool_errors(models: tuple[str, ...],
                 families: dict[str, str] | None = None) -> list[str]:
    """The pool invariant: at least two distinct families, no family twice.

    The spec counts families, not routes: two wallets of one model are one
    family, so a duplicate reddens even when two families remain. The family
    is the declared field; two model ids with one family are one family.
    """
    if not models:
        return ["pool: no routes"]
    errors = []
    if len(models) < 2:
        errors.append(f"pool: {len(models)} route, want at least two")
    table = _route_families() if families is None else families
    declared = [_family(model, table) for model in models]
    if len(declared) != len(set(declared)):
        errors.append("pool: the same model family twice")
    if len(set(declared)) < 2:
        errors.append("pool: fewer than two distinct families")
    return errors


def _route_assignment(projections: int, models: tuple[str, ...]) -> tuple[str, ...]:
    """Routes go round the pool: projection i takes route i modulo the pool."""
    return tuple(models[index % len(models)] for index in range(projections))


def _neighbour_family_errors(routes: tuple[str, ...],
                             families: dict[str, str] | None = None) -> list[str]:
    """Neighbouring projections must not sit on one declared family."""
    table = _route_families() if families is None else families
    return [f"routes {index} and {index + 1} share family "
            f"{_family(routes[index], table)!r}"
            for index in range(len(routes) - 1)
            if _family(routes[index], table) == _family(routes[index + 1], table)]


def _live_quorum_errors(projections: int, dead: int) -> list[str]:
    """Quorum: at least two live projections; a dead route drops its slot."""
    live = projections - dead
    if live >= 2:
        return []
    return [f"quorum: {live} live projections, want at least two"]


def _mutate(text: str, old: str, new: str) -> str:
    """Replace one wrapped phrase; the mutation target must be present."""
    pattern = re.escape(old).replace(r"\ ", r"\s+")
    mutated, hits = re.subn(pattern, new, text, count=1)
    assert hits == 1, f"the mutation target is not in the skill: {old!r}"
    return mutated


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
        raise ValueError("document must start with YAML frontmatter")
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
    for phrase in RETIRED_CONSILIUM_PHRASES:
        if phrase.lower() in lowered:
            errors.append(f"body: retired consilium phrase {phrase!r} is back")
    for old in OLD_LENS_NAMES:
        if re.search(rf"(?m)^\s*-\s*{old}\s+—", body, flags=re.IGNORECASE):
            errors.append(f"body: retired projection name {old!r} is back")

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


def test_each_projection_has_its_own_member():
    """spec: docs/plans/delegation-presets.md#Г2 — К001.1: каждая
    объявленная проекция — отдельный субагент со своим брифом; число брифов
    равно числу проекций; группировки проекций по членам нет. Проба
    «проекции делятся по членам» краснит."""
    text = SKILL.read_text("utf-8")
    body = _parse(text)[1]
    section = _normalized_lower(_section(body, "семя и фокусы"))
    assert section, "section «Семя и фокусы» is missing"
    for phrase in FOCUS_PHRASES:
        assert phrase.lower() in section, f"the focus contract lost {phrase!r}"

    grouped = _mutate(text, "Группировать проекции на одного члена запрещено",
                      "Проекции делятся по членам")
    assert any("Группировать проекции на одного члена запрещено" in error
               for error in _contract_errors(grouped)), \
        "grouping projections per member must redden the contract"

    planted = text + "\nФокусы — 3/3/2, каждая проекция ровно у одного.\n"
    assert any("retired consilium phrase" in error
               for error in _contract_errors(planted)), \
        "a returned 3/3/2 layout must redden the contract"


def test_lenses_have_definitions():
    """spec: docs/plans/delegation-presets.md#Г1 — К1.1: восемь проекций
    ровно с этими именами и определением по одному предложению, без
    примеров; удаление определения любой проекции краснит контракт."""
    text = SKILL.read_text("utf-8")
    body = _parse(text)[1]
    raw = _section(body, "семя и фокусы")
    section = _normalized_lower(raw)
    assert section, "section «Семя и фокусы» is missing"

    entries = re.findall(r"(?m)^\s*-\s+([а-яё]+)\s+—\s+", raw.lower())
    assert entries == [name for name, _definition in LENSES], (
        f"the projection names changed: {entries}")

    for name, definition in LENSES:
        phrase = f"{name} — {definition}"
        assert phrase.lower() in section, (
            f"the projection lost its definition: {name!r}")
        mutated = _drop_phrase(text, phrase)
        assert mutated != text, f"the mutation must remove {name!r}"
        assert any(phrase in error for error in _contract_errors(mutated)), (
            f"a dropped definition of {name!r} must redden the contract")


def test_declared_lens_set_rule():
    """spec: docs/plans/delegation-presets.md#Г1 — К1.2: основная сессия
    объявляет проекции под спеку, минимум четыре; каждый пропуск — с
    причиной в отчёт гейта; председатель проверяет покрытие объявленного
    набора, а не всех восьми. Возврат «все восемь обязательны», старого
    списка имён и старого имени проекции краснит."""
    text = SKILL.read_text("utf-8")
    body = _parse(text)[1]
    focus = _normalized_lower(_section(body, "семя и фокусы"))
    chairman = _normalized_lower(_section(body, "председатель"))
    assert focus, "section «Семя и фокусы» is missing"
    assert chairman, "section «Председатель» is missing"

    for phrase in ("минимум четыре",
                   "каждый пропуск — с причиной в отчёт гейта"):
        assert phrase in focus, f"the declared-set rule lost {phrase!r}"
        mutated = _drop_phrase(text, phrase)
        assert mutated != text, f"the mutation must remove {phrase!r}"
        assert any(phrase in error for error in _contract_errors(mutated)), (
            f"a dropped rule phrase {phrase!r} must redden the contract")

    assert "покрытие объявленного набора проекций" in chairman
    assert "покрытие всех восьми проекций" not in chairman

    for phrase in ("покрытие всех восьми проекций", "все восемь обязательны",
                   "проекции: покрытие, порядок, доказательства, власть"):
        planted = text + f"\n{phrase.capitalize()}.\n"
        assert any("retired consilium phrase" in error
                   for error in _contract_errors(planted)), phrase

    for old in OLD_LENS_NAMES:
        planted = text + f"\n- {old} — угол проверки плана.\n"
        assert any(f"retired projection name {old!r}" in error
                   for error in _contract_errors(planted)), old


def test_members_are_isolated_and_write_raw_reports():
    """spec: docs/plans/critic-consilium.md#Г1 — пункты 1, 7, решение 8:
    spawn в одном сообщении, изоляция, сырой отчёт члена."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = _normalized_lower(_section(body, "члены"))
    assert section, "section «Члены» is missing"
    for phrase in MEMBER_PHRASES:
        assert phrase.lower() in section, f"the member contract lost {phrase!r}"


def test_routes_cycle_through_pool():
    """spec: docs/plans/delegation-presets.md#Г2 — К001.2: маршрут
    берётся из пула по кругу — первая проекция на первом маршруте, вторая на
    втором, после последнего счёт идёт сначала; соседние проекции не на одном
    семействе, пока пул это позволяет."""
    body = _parse(SKILL.read_text("utf-8"))[1]
    section = _normalized_lower(_section(body, "пул и маршруты"))
    assert section, "section «Пул и маршруты» is missing"
    for phrase in POOL_PHRASES:
        assert phrase.lower() in section, f"the pool contract lost {phrase!r}"

    models = _pool_models()
    for pool in (models[:2], models):
        for declared in (4, 8):
            routes = _route_assignment(declared, pool)
            assert routes[0] == pool[0]
            assert routes[1] == pool[1]
            assert routes[len(pool)] == pool[0], "the deal must wrap around"
            assert _neighbour_family_errors(routes) == [], routes

    # Two route names of one declared family (`cash` and `cash-plan`) are one
    # family, whatever their model ids.
    duplicate = ("cash", "cash-plan", models[0])
    assert _neighbour_family_errors(_route_assignment(4, duplicate)), \
        "a duplicate family must break the neighbour rule"


def test_quorum_counts_live_projections():
    """spec: docs/plans/delegation-presets.md#Г2 — К001.4: кворум —
    не меньше двух живых проекций; мёртвый маршрут выбивает проекцию без
    подмены; меньше двух — остановка и вопрос оператору."""
    text = SKILL.read_text("utf-8")
    body = _parse(text)[1]
    section = _normalized_lower(_section(body, "отказы и кворум"))
    assert section, "section «Отказы и кворум» is missing"
    for phrase in FAILURE_PHRASES:
        assert phrase.lower() in section, f"the failure contract lost {phrase!r}"

    assert _live_quorum_errors(4, 2) == []
    assert _live_quorum_errors(2, 0) == []
    assert _live_quorum_errors(4, 3), "one live projection is below quorum"
    assert _live_quorum_errors(2, 1), "one live projection is below quorum"

    no_quorum = _mutate(text, "Кворум — не меньше двух живых проекций",
                        "Кворум — не меньше одной живой проекции")
    assert any("Кворум — не меньше двух живых проекций" in error
               for error in _contract_errors(no_quorum)), \
        "a lowered quorum must redden the contract"

    substituted = _mutate(
        text,
        "Мёртвый маршрут: `spawn_role` отказывает на предполётной проверке — "
        "проекция этого слота выпадает, подмены нет",
        "Мёртвый маршрут: `spawn_role` отказывает на предполётной проверке — "
        "проекция этого слота заменяется следующей")
    assert any("Мёртвый маршрут" in error or "подмены нет" in error
               for error in _contract_errors(substituted)), \
        "a substituted dead projection must redden the contract"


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
    проход — только после правки спеки и отдельного явного подтверждения
    оператора на эту ревизию; чтение текущей правды и различение
    полного/частичного съёма. Якоря красны на базовом коммите по отсутствию
    первого прохода."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    body = _parse(text)[1]
    section = _normalized_lower(_section(body, "первый проход"))
    assert section, "section «Первый проход» is missing"
    for phrase in FIRST_PASS_PHRASES:
        assert phrase.lower() in section, (
            f"the first-pass contract lost {phrase!r}")


def test_repeat_first_pass_needs_fresh_operator_confirmation():
    """spec: docs/plans/critic-canon.md#Г2 — каждый повтор первого прохода
    требует отдельного явного подтверждения оператора на ревизию; прежнее
    подтверждение не переносится, без него повтор не запускается."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    section = _normalized_lower(_parse(text)[1])
    assert "по требованию оператора после правки спеки" not in section

    no_confirm = _mutate(
        text,
        "отдельного явного подтверждения оператора на эту ревизию",
        "старого разрешения оператора")
    assert _contract_errors(no_confirm), \
        "a repeat on an old permission must redden the contract"

    no_carry = _mutate(
        text,
        "Прежнее подтверждение на следующий повтор не переносится",
        "Прежнее подтверждение на следующий повтор переносится")
    assert _contract_errors(no_carry), \
        "carrying an old confirmation forward must redden the contract"


def test_pool_needs_two_families():
    """spec: docs/plans/delegation-presets.md#Г2 — К001.3, К4.6: пул —
    минимум два различных семейства; семейство — объявленное поле маршрута
    `family`, не идентификатор модели. Два разных id одной модели — одно
    семейство; `glm-5.3` и `glm-5.4` — разные."""
    models = _pool_models()
    assert _pool_errors(models) == []
    # two distinct families are enough: the pool is not pinned to three
    assert _pool_errors((models[0], models[1])) == []
    assert _pool_errors((models[0], models[2])) == []

    assert _pool_errors(()) == ["pool: no routes"]
    assert _pool_errors((models[0],)), "a single-route pool must redden"
    assert _pool_errors((models[0], models[0])), "the same route twice"

    # K4.6: two model ids of one model carry one family; the declared field
    # decides, not the id.
    families = _route_families()
    assert families["cash"] == families["cash-plan"] == "deepseek-flash"
    duplicate = ("cash", "cash-plan")
    assert _pool_errors(duplicate), "two ids of one model are one family"
    assert _pool_errors((*duplicate, models[0])), \
        "a duplicate family reddens even when two families remain"

    # K4.6: two ids of different models are different families.
    distinct = {"glm-5.3-probe": "glm-5.3", "glm-5.4-probe": "glm-5.4"}
    assert _pool_errors(("glm-5.3-probe", "glm-5.4-probe"), distinct) == []


def test_scope_phrase_probes_go_red():
    """spec: docs/plans/delegation-presets.md#Г2 — К001.5: пробы
    краснят группировку проекций, пул из одного маршрута, дубль семейства и
    подмену мёртвой проекции."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    grouping = _mutate(text, "Число брифов равно числу объявленных проекций",
                       "Число брифов равно числу маршрутов в пуле")
    assert _contract_errors(grouping), "grouping projections must redden"

    models = _pool_models()
    assert _pool_errors((models[0],)), "a pool of one route must redden"
    assert _pool_errors(("cash", "cash-plan")), \
        "a duplicate family must redden"

    substitution = _mutate(text, "Выпавшая проекция не подменяется",
                           "Выпавшая проекция подменяется")
    assert _contract_errors(substitution), \
        "substituting a dead projection must redden"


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


def test_retired_consilium_shape_is_banned():
    """spec: docs/plans/delegation-presets.md#Г2 — возврат старой
    формы консилиума — фокусов 3/3/2, трёх членов и пула из трёх маршрутов —
    краснит контракт."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    for phrase in RETIRED_CONSILIUM_PHRASES:
        planted = text + f"\n{phrase.capitalize()}.\n"
        assert any(f"retired consilium phrase {phrase!r}" in error
                   for error in _contract_errors(planted)), \
            f"returning {phrase!r} must redden the consilium contract"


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

    no_quorum = _mutate(text, "Кворум — не меньше двух живых проекций",
                        "Кворум — не меньше одной живой проекции")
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
    """invariant: docs/reference/harnesses.md#что-это-значит-для-проекта — no harness-specific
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
    правду. К7.1: на базе красный: контракт краснит по отсутствию
    формулировок текущей правды, а возврат старой приписки — находка."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == [], _contract_errors(text)

    for phrase in RETIRED_ADDENDA_PHRASES:
        planted = text + f"\n{phrase.capitalize()}.\n"
        assert any(f"addenda mechanism phrase {phrase!r}" in error
                   for error in _contract_errors(planted)), \
            f"returning {phrase!r} must redden the revision contract"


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
    («Заменено.», называющая фрагмент и его новый дом) оставляет спеку в
    корпусе. Решение оператора Р5-A. К7.2: на базе красный."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == [], _contract_errors(text)

    plans = REPO / "docs" / "plans"
    full = {name: _mark(plans / f"{name}.md")
            for name in ("review-slices", "entry-and-continuity")}
    assert full["review-slices"][0] == "archived"
    assert "> superseded:" in _normalized_lower(full["review-slices"][1])
    assert "остаётся историей" in _normalized_lower(
        full["entry-and-continuity"][1])

    partial = {name: _mark(plans / f"{name}.md")
               for name in ("evidence-verification", "formal-convergence")}
    for name, (status, body) in partial.items():
        lowered = _normalized_lower(body)
        assert status == "active", name
        assert "> **заменено.**" in lowered, name
        assert "бандл ship" in lowered, name

    for phrase in ("Объявление текста спеки историей делает пометку полной",
                   "частичный съём"):
        weakened = _drop_phrase(text, phrase)
        assert weakened != text, f"the mutation must remove {phrase!r}"
        assert any(f"lost {phrase!r}" in error
                   for error in _contract_errors(weakened)), \
            f"dropping {phrase!r} must redden the distinction"

    no_superseded = text.replace("`Superseded:`", "", 1)
    assert no_superseded != text
    assert any("lost '`Superseded:`'" in error
               for error in _contract_errors(no_superseded)), \
        _contract_errors(no_superseded)
