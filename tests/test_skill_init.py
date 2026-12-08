"""Contract for the init skill and the managed block it writes.

The skill is prose: its "code" is the text an agent follows. These checks pin
the shipped artifact — the DSH frontmatter, the three files init owns
(AGENTS.md, .gitignore and the role registry .agents/config.toml), the marker
cases, the verbatim DSH block and the bootstrap contract — and prove the check
can fail (mutation probe). ZCode rails and the marketplace channel left the project by
a direct operator decision; the skill names no ZCode root and no generator.

spec: docs/plans/harness-agnostic.md#Г5 — skills/init/SKILL.md, the managed
      block, .gitignore (five lines), the project-local skill root
spec: docs/plans/continue-removal.md#Г5 — «Готово» Г5: init владеет
      тремя файлами, шаг скелета файла состояния удалён, описание и отчёт
      слов про файл не несут; блок называет пути юнита
spec: docs/plans/continue-removal.md#Г7 — «Готово» Г7: init не
      предписывает создавать файл состояния
spec: docs/plans/review-config.md#Г3 — реестр ролей .agents/config.toml,
      названный пробел без источника моделей
spec: docs/plans/dsh-adaptation.md#Г2 — стандартная раскладка шести ролей,
      запись без ask при живых маршрутах (ZCode-ветка выведена решением
      оператора; хроника — continue.md)
spec: docs/plans/standards-autoship.md#Г9 — «Готово» 9 (тикет 05): init
      пишет стандартную раскладку с пулом валидации, секция пула в существующем
      конфиге — названный пропуск
spec: docs/plans/core-team-boundaries.md#Г3 — «Готово» 3, решение 3:
      блок init несёт команды ядра, словарь ведения (цепочка, орк-промт)
      снят и под запретом; паритет блока сохранён (шаблон скилла, этот
      литерал, AGENTS.md)
spec: docs/plans/deliver.md#Г2 — «Готово» 2: строка «Команды» блока
      несёт команду поставки/обновления со ссылкой на скилл deliver;
      пины блока и ENTRY_RULES обновлены тем же срезом
invariant: docs/plans/workflow-skills.md#ограничения — no registry, provenance,
      Reel or acceptance chord
invariant: docs/plans/harness-agnostic.md#готово — no harness root named
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "init" / "SKILL.md"
BEGIN = "<!-- BEGIN ontoship -->"
END = "<!-- END ontoship -->"
# One rail (DSH): the five-line .gitignore set with the literal skill root
# and the pack root (operator decision 2026-11-11, ticket 02 hook).
GITIGNORE = (".gitmark/", "*-map.html", ".scratch/", ".agents/skills/",
             ".agents/packs/")
CORE_ROLES = ("reviewer-spec", "reviewer-tests", "reviewer-code", "reviewer-kb", "critic",
              "curator")
# The ownership contract (continue-removal «Готово» Г5): the three files and
# the count phrase. Single source: the needles, the list check and the
# mutations all read these constants (panel dwfrun-dee2378e).
OWNED_FILES = ("AGENTS.md", ".gitignore", ".agents/config.toml",
               "issues/README.md")
OWNERSHIP_COUNT = "Четыре файла, ничего больше"
# norm-fixes/01 (проба deliver/03, инцидент 6): новые файлы кончаются
# переводом строки по шаблону; правило сохранения байтов — только для
# существующих. Клауза запинена и мутации краснят.
NEW_FILE_NEWLINE_RULE = (
    "Новые файлы — байт-в-байт по шаблону, включая завершающий перевод строки",
    "относится только к существующим файлам",
)
# logika K10: the description and the ownership section must agree with case 2
# of the marker table — insertion puts one separator blank line before the
# block, outside the markers.
SEPARATOR_CLAUSE = "при вставке — одна пустая строка-разделитель перед блоком"
SEPARATOR_EXCEPTION = ("одна пустая строка-разделитель перед блоком "
                       "при его вставке")
BOOTSTRAP_NEEDLES = (
    OWNERSHIP_COUNT,
    ".agents/config.toml",
    "назови пробел и остановись",
    "назови его в отчёте",
    "пропуск",
    "не дописывай",
    "не трогай",
    "Сверь роли ядра",
    "`critic`, `curator` — с секциями конфига",
) + CORE_ROLES

# One rail: the harness is DSH, picked by the host tool the session carries,
# not by a path. A session without the tools stops with a named gap — there
# is no second branch to fall back to.
HARNESS_NEEDLES = (
    "Харнесс — DSH",
    "определяется доступным инструментом хоста",
    "`list_subagent_models`",
    "`subagent`",
    "Нет — назови пробел и остановись",
    "на чужом харнессе он не работает",
)

# The model-distinctness rule is retired: a role route may match the session
# model. Any return of the old wording reddens.
RETIRED_MODEL_RULE = (
    "независимость по умолчанию",
    "отличной от сессионной",
    "модель сессии",
    "модели сессии",
    "powered by",
)

# The bootstrap section carries the standard layout (operator decision
# 2026-11-16, critic model replaced by operator decision 2026-11-22,
# reviewers spread across four providers by operator decision 2026-11-27;
# supersedes dsh-adaptation decision 5): six routes and levels
# shipped one table, written without an ask when every route is live,
# deviation named in the report.
LAYOUT_NEEDLES = (
    "**Стандартная раскладка.**",
    "`qwen-token-plan-max/qwen4-max`",
    "`qwen-token-plan-glm/glm-5.4`",
    "`deepseek-account/deepseek-flash`",
    "`qwen-token-plan/qwen3.8-flash`",
    "| `reviewer-spec` | `qwen-token-plan-max/qwen4-max` | `medium` |",
    "| `reviewer-tests` | `qwen-token-plan-glm/glm-5.4` | `max` |",
    "| `reviewer-code` | `deepseek-account/deepseek-flash` | `max` |",
    "| `reviewer-kb` | `qwen-token-plan/qwen3.8-flash` | `xhigh` |",
    "| `critic` | `qwen-token-plan-glm/glm-5.4` | `max` |",
    "| `curator` | `deepseek-account/deepseek-flash` | `low` |",
    "запиши её без ask",
    "назови отклонение от стандарта",
    "спроси оператора",
    "`<provider>/<model>`",
    "штатный дефолт модели",
)

# registry-source («Готово»): the pool is a structural invariant — three
# distinct models by model part — and its pairs are part of the delivery
# matrix (operator rule 2026-11-27): the canon carries them, the bootstrap only
# verifies they are live and asks when a route is dead. The consumer's registry
# is reconciled with the same matrix by the init bundle's sync_config.py.
POOL_NEEDLES = (
    "**Пул валидации.**",
    "`[validation]`",
    "три различных модели по model-части",
    "`POOL_ROUTES`",
    "с живым `list_subagent_models`",
    "ask оператора",
    "Пул — источник маршрутов членов консилиума",
)
RETIRED_POOL_PHRASES = ("модель под срез", "причина по срезу",
                        "срезов валидации", "пиши без ask")

# Issue #16, the adjacent gap: the bootstrap branch verified the layout
# against the live catalog, the existing-config branch (every consumer
# update, deliver step 6) only ran sync_config.py — a dead matrix route
# surfaced by a failed role call. The branch now verifies the matrix
# itself, before sync: a sync would write the dead pair into the
# consumer's registry and wipe an operator's deviation.
LIVE_MATRIX_NEEDLES = (
    "**Живой каталог.**",
    "Сверь матрицу с живым каталогом до sync",
    "`ROLE_ROUTES` и `POOL_ROUTES`",
    "`list_subagent_models`",
    "Мёртвая пара — не синхронизируй",
    "останови шаг и спроси оператора",
    "ближайшая к матрице первой",
    "снёс бы отклонение",
)
SYNC_LEAD = "Прогони `python3 skills/init/sync_config.py"

FORBIDDEN = ("registry", "provenance", "reel", "acceptance chord", "inventory",
             "serve", ".dsh", ".qoder", "commands.md",
             # the ZCode purge (operator decision): the skill names no ZCode
             # root, tool or generator, anywhere, in any case.
             "zcode", ".zcode", "ListModels", "gen_agents", "план-мод",
             "навыковый корень канала")
# review-loose-ends: the registry wording must stay neutral to role growth, so
# the two old wordings are forbidden anywhere in the skill, in any case.
# hooks: the counted bootstrap question is forbidden the same way.
FORBIDDEN_WORDINGS = ("реестр ролей ревью", "бутстрап ролей ревью", "шестой вопрос")

# hooks: a digit or a Russian numeral — nominative or the oblique case forms —
# right before «рол…» (optionally «ревью-рол…») is a stale role-count snapshot.
# The left lookbehind keeps a numeral hidden inside a word («внутри роли»,
# «смотри роли», «опять роль») from firing. Declared blind spots: a count
# after the noun («Ролей ядра — шесть») and ordinal numerals before the noun
# itself («шестая роль»); ordinals before «вопрос» carry their own guard below.
COUNTED_ROLE = re.compile(
    r"(?<![а-яёa-z\d])"
    r"(?:\d+"
    r"|один|одна|одно|одни|одной|одному"
    r"|дв[ае]|двух|двум|двумя"
    r"|три|тр[ие]|трём|трем|тр[её]х|тремя"
    r"|четыре|четыр[её]х|четырём|четырем|четырьмя"
    r"|пять|пяти|пятью"
    r"|шесть|шести|шестью"
    r"|семь|семи|семью"
    r"|восемь|восьми|восемью"
    r"|девять|девяти|девятью"
    r"|десять|десяти|десятью)"
    r"\s+(?:ревью-)?рол",
    re.IGNORECASE,
)

# A counted bootstrap question — an ordinal right before «вопрос» — is the
# same stale snapshot; the neutral skill wording is «Отдельный вопрос».
ORDINAL_QUESTION = re.compile(
    r"(?<![а-яёa-z\d])"
    r"(?:перв|втор|трет|четв[её]рт|пят|шест|седьм|восьм|девят|десят)[а-яё]*"
    r"\s+вопрос",
    re.IGNORECASE,
)

# The managed block, pinned independently of the skill text: the expected
# value is this literal, not a re-extraction. The root is literal:
# `.agents/skills` — the single installer channel; there is no placeholder
# to substitute.
BLOCK = """\
<!-- BEGIN ontoship -->
## База знаний (OntoShip)

- Точка входа: [`docs/README.md`](docs/README.md) — главный индекс KB; у каждой папки есть индекс `README.md`.
- Ищи до ответа или записи: загрузи скилл `kb-search`. Движок лежит в `.agents/skills/kb-search/gitmark.py`; корень — `.agents/skills`.
- Новые или обновлённые документы: загрузи скилл `kb-curate` — сначала поиск, никогда не дублируй.
- Сопровождение после правки документов:

  ```sh
  python3 .agents/skills/kb-search/gitmark.py index
  python3 .agents/skills/kb-search/gitmark.py lint --strict
  python3 .agents/skills/kb-search/gitmark.py map -o docs-map.html
  ```

- KB — это markdown + git: `.gitmark/`, `*-map.html` и `.scratch/` производные или эфемерные — никогда не коммитятся.

## Вход в работу (OntoShip)

- Изменения этого проекта идут через ship-флоу: скилл `ship` исполняет один тикет за запуск — вручную командой `/ship`; свободные правки в обход тикета не делаются — прямые решения оператора выше этого правила.
- Запрос плана открывает draft-спеку через скилл `grilling`; режим плана харнесса не используется.
- Состояние и порядок работы — поле `unit:` в спеке `docs/plans/<slug>.md` и тикеты `tickets/<slug>/`: следующий тикет выводится из папки юнита.
- Команды: «стартуй юнит» — открыть draft-спеку; `ship` — командой `/ship` или «исполняй тикет N»; «деплой и обновление [имя_проекта]» — скилл `deliver`.
<!-- END ontoship -->
"""

# Rule clauses of the entry section (docs/plans/entry-and-continuity.md,
# «Готово» 1, 3; dsh-adaptation consequence 2; core-team-boundaries 03,
# «Готово» 3, decision 3; deliver 01, «Готово» 2): one anchor per clause,
# so a dropped clause reddens with its own name. The ship clause names
# the manual `/ship` channel; the command bullet names the core commands
# only — the chain launch and the entry-prompt regeneration left for the
# team bundle; the deliver clause names the delivery/update command.
ENTRY_RULES = (
    "свободные правки в обход тикета не",
    "Запрос плана открывает draft-спеку через скилл `grilling`",
    "харнесса не используется",
    "Состояние и порядок работы — поле `unit:` в спеке",
    "`docs/plans/<slug>.md` и тикеты `tickets/<slug>/`",
    "скилл `ship` исполняет",
    "один тикет за запуск — вручную",
    "командой `/ship`",
    "`/ship` или «исполняй тикет N»",
    "«деплой и обновление [имя_проекта]» —",
    "скилл `deliver`",
)

# core-team-boundaries 03 («Готово» 3, decision 3): the retired chain
# vocabulary must not return into the managed block — the chain mechanism
# and the entry-prompt rule live in the team bundle, the block carries the
# core commands.
BLOCK_RETIRED = (
    "в автономной цепочке",
    "«цепочка»",
    "скилл `chain`",
    "«орк-промт»",
    "инициирующий промпт",
)

BLOCK_FENCE = re.compile(
    r"^````[^\n]*\n(<!-- BEGIN ontoship -->\n.*?^<!-- END ontoship -->\n)^````$",
    re.MULTILINE | re.DOTALL,
)

GITIGNORE_FENCE = re.compile(
    r"^```text\n((?:\.gitmark/\n).*?)^```$",
    re.MULTILINE | re.DOTALL,
)


def _parse_skill(text: str) -> tuple[dict[str, str], str]:
    """Parse the single-line YAML frontmatter the skill uses."""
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


def _blocks(text: str) -> list[str]:
    """The four-backtick fenced ontoship blocks, in file order."""
    return BLOCK_FENCE.findall(text)


def _gitignore_sets(text: str) -> list[tuple[str, ...]]:
    """The ```text gitignore sets, in file order, one line per rule."""
    return [tuple(match.splitlines()) for match in GITIGNORE_FENCE.findall(text)]


def _branch(text: str, heading: str, next_heading: str) -> str:
    """Text between two section headings; empty when the pair is missing."""
    match = re.search(
        rf"^{re.escape(heading)}\n(.*?)(?=^{re.escape(next_heading)}\n|\Z)",
        text, re.MULTILINE | re.DOTALL)
    return match.group(1) if match else ""


def _existing_config_branch(text: str) -> str:
    """From the existing-config lead to the bootstrap lead; empty when absent."""
    match = re.search(r"\*\*Конфиг существует\.\*\*(.*?)\*\*Конфига нет — бутстрап\.\*\*",
                      text, re.DOTALL)
    return match.group(0) if match else ""


def _mentions(text: str, term: str) -> bool:
    """Word-boundary match for words; plain substring for paths such as `.zcode`.
    Both sides are case-folded, so a CamelCase tool name fires like `ListModels`."""
    lowered = text.lower()
    term_lower = term.lower()
    if term[0].isalnum() and term[-1].isalnum():
        return re.search(rf"\b{re.escape(term_lower)}\b", lowered) is not None
    return term_lower in lowered


def _declared_core_roles(text: str) -> tuple[list[str], bool]:
    """Role names of the check list, parsed from the skill's own enumeration.

    The list line is «Сверь роли ядра — `a`, `b`, … — с секциями конфига»;
    whitespace is flattened first because the prose wraps at 80 columns.
    Returns the names and whether the anchor phrase was found at all; every
    backticked token of the span must be a role-shaped name.
    """
    flattened = re.sub(r"\s+", " ", text)
    match = re.search(r"Сверь роли ядра — (.*?) — с секциями конфига", flattened)
    if not match:
        return [], False
    tokens = re.findall(r"`([^`]+)`", match.group(1))
    roles = [token for token in tokens if re.fullmatch(r"[a-z0-9][a-z0-9-]*", token)]
    return roles, len(roles) == len(tokens)


def _continuation_lines(text: str) -> list[int]:
    """Numbers of lines continuing a paragraph: DSH `verify-md-wrap` reads such
    a paragraph as a hard-wrapped one and goes red. Machine layers are never
    continuations: frontmatter, HTML comments, fenced code (``` or ~~~),
    headings and table rows. A list item or a blockquote line opens a
    paragraph, so a quoted or indented tail after it continues that paragraph.
    Blind zone: an indented code block without a fence — templates fence code.
    """
    lines = text.splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        for index in range(1, len(lines)):
            if lines[index].strip() == "---":
                start = index + 1
                break
    out: list[int] = []
    fence = comment = prev_body = False
    for number, line in enumerate(lines[start:], start + 1):
        stripped = line.strip()
        while stripped.startswith(">"):
            stripped = stripped[1:].lstrip()
        if comment:
            comment = "-->" not in stripped
            prev_body = False
            continue
        if stripped.startswith("<!--"):
            comment = "-->" not in stripped
            prev_body = False
            continue
        if stripped.startswith(("```", "~~~")):
            fence = not fence
            prev_body = False
            continue
        if fence or not stripped:
            prev_body = False
            continue
        if re.fullmatch(r"={2,}|-{3,}", stripped) or stripped.startswith(("#", "|")):
            prev_body = False
            continue
        opens = re.match(r"(?:[-*+]|\d+[.)])\s", stripped) is not None
        if not opens and prev_body:
            out.append(number)
        prev_body = True
    return out


def _contract_errors(text: str) -> list[str]:
    """Every violated init contract; empty means the skill is sound."""
    try:
        fields, body = _parse_skill(text)
    except ValueError as exc:
        return [str(exc)]

    errors: list[str] = []
    if fields.get("name") != "init":
        errors.append("frontmatter: name must be init")
    raw_description = fields.get("description", "")
    description = _unquote(raw_description)
    if not description:
        errors.append("frontmatter: missing description")
    elif len(description) > 500:
        errors.append(f"frontmatter: description is {len(description)} chars "
                      "(catalog cap 500)")
    if ": " in description and not (raw_description.startswith('"')
                                    and raw_description.endswith('"')):
        errors.append("frontmatter: description contains ': ' and must be quoted")
    for owned in OWNED_FILES:
        if owned not in description:
            errors.append(f"frontmatter: description misses {owned!r}")
    if SEPARATOR_CLAUSE not in re.sub(r"\s+", " ", description):
        errors.append("frontmatter: description misses the insertion-separator "
                      "clause")

    for needle in ("AGENTS.md", ".gitignore", BEGIN, END, "docs/README.md",
                   "kb-search", "kb-curate", "gitmark.py index",
                   "gitmark.py lint --strict", "gitmark.py map -o docs-map.html",
                   ".agents/skills/", "идемпотент", "вне маркеров", "одну пустую строку",
                   "уже актуален", "замени только внутренний текст",
                   "создай его, содержащим ровно блок ниже",
                   "[WARN]", "[FAIL]"):
        if needle not in body:
            errors.append(f"body: missing {needle!r}")

    flat_body = re.sub(r"\s+", " ", body)
    for needle in NEW_FILE_NEWLINE_RULE:
        if needle not in flat_body:
            errors.append(f"new-file newline rule missing: {needle!r}")
    for needle in HARNESS_NEEDLES:
        if needle not in flat_body:
            errors.append(f"harness: missing {needle!r}")

    for needle in BOOTSTRAP_NEEDLES:
        if needle not in flat_body:
            errors.append(f"bootstrap: missing {needle!r}")

    layout = _branch(body, "## 4. Бутстрап ролей", "## 5. Заведи индекс трекера ишью")
    if not layout:
        errors.append("layout: the bootstrap section is missing")
    else:
        for needle in LAYOUT_NEEDLES:
            if needle not in layout:
                errors.append(f"layout: missing {needle!r}")
        # The pool clauses wrap at 80 columns: check the flattened section.
        flat_layout = re.sub(r"\s+", " ", layout)
        for needle in POOL_NEEDLES:
            if needle not in flat_layout:
                errors.append(f"pool: missing {needle!r}")
        for phrase in RETIRED_POOL_PHRASES:
            if phrase in flat_layout.lower():
                errors.append(f"pool: retired phrase {phrase!r} is back")

    existing = _existing_config_branch(body)
    if not existing:
        errors.append("live catalog: the existing-config branch is missing")
    else:
        flat_existing = re.sub(r"\s+", " ", existing)
        for needle in LIVE_MATRIX_NEEDLES:
            if needle not in flat_existing:
                errors.append(f"live catalog: missing {needle!r}")
        # The check guards the registry only when it precedes the sync.
        if ("**Живой каталог.**" in flat_existing and SYNC_LEAD in flat_existing
                and flat_existing.index("**Живой каталог.**")
                > flat_existing.index(SYNC_LEAD)):
            errors.append("live catalog: the check runs after the sync")

    for phrase in RETIRED_MODEL_RULE:
        if phrase in re.sub(r"\s+", " ", text.lower()):
            errors.append(f"retired model rule {phrase!r} is back")

    for term in FORBIDDEN:
        if _mentions(text, term):
            errors.append(f"forbidden entity {term!r}")

    # Whitespace is flattened first: the skill prose wraps at 80 columns, so a
    # wording returned across a line break must still redden (panel probe).
    lowered = re.sub(r"\s+", " ", text.lower())
    for phrase in FORBIDDEN_WORDINGS:
        if phrase in lowered:
            errors.append(f"forbidden wording {phrase!r}")

    counted_role = COUNTED_ROLE.search(text)
    if counted_role:
        errors.append(f"bootstrap: a counted role snapshot {counted_role.group(0)!r}")

    counted_question = ORDINAL_QUESTION.search(text)
    if counted_question:
        errors.append(f"bootstrap: a counted question {counted_question.group(0)!r}")

    declared, well_formed = _declared_core_roles(text)
    if not well_formed:
        errors.append("bootstrap: the check list carries a non-role token")
    if not declared:
        errors.append("bootstrap: the core-role check list anchor is missing")
    else:
        for role in CORE_ROLES:
            if role not in declared:
                errors.append(f"bootstrap: the check list misses the {role} role")
        for role in declared:
            if role not in CORE_ROLES:
                errors.append(f"bootstrap: the check list names a phantom {role} role")
        if sorted(declared) != sorted(CORE_ROLES):
            errors.append("bootstrap: the check list is not a permutation of "
                          "the core roles (duplicate entry?)")

    blocks = _blocks(text)
    if len(blocks) != 1:
        errors.append(f"block: expected one fenced ontoship block, got {len(blocks)}")
    else:
        got = blocks[0]
        if got != BLOCK:
            errors.append("block: the fenced ontoship block is not its verbatim "
                          "DSH template")
        for marker in (BEGIN, END):
            if got.count(marker) != 1:
                errors.append(f"block: expected exactly one {marker!r}")
        # Entry-section clauses: one named error per lost clause, so a
        # dropped core command or ship wording reddens with its own name.
        flat_got = re.sub(r"\s+", " ", got)
        for rule in ENTRY_RULES:
            if rule not in flat_got:
                errors.append(f"block: entry rule missing {rule!r}")
        for phrase in BLOCK_RETIRED:
            if phrase in flat_got:
                errors.append(f"block: retired chain vocabulary {phrase!r}")

    gitignore_sets = _gitignore_sets(text)
    if gitignore_sets != [GITIGNORE]:
        errors.append("gitignore: the fenced set is not the verbatim five-line set")

    # The single channel root is literal, not a placeholder: both the block
    # line and the .gitignore set name `.agents/skills`.
    if ".agents/skills/kb-search/gitmark.py" not in text:
        errors.append("body: the literal skill root is missing")

    # continue-removal Г5/Г7: init knows no state file — a returned skeleton
    # step or any docs/ops mention reddens.
    for retired in ("docs/ops/", "continue.md"):
        if retired in text:
            errors.append(f"continue: the state file is back ({retired!r})")

    # The ownership contract, whitespace-flattened (case kept — the clause
    # anchors name sentence openings): the prose wraps at 80 columns.
    flat_text = re.sub(r"\s+", " ", text)
    if OWNERSHIP_COUNT not in flat_text:
        errors.append("ownership: missing the four-file count")
    if SEPARATOR_EXCEPTION not in flat_text:
        errors.append("ownership: the insertion-separator exception is missing")

    # The ownership list itself: all four files as bullets between the section
    # anchor and the prohibition paragraph (panel dwfrun-dee2378e: dropping
    # a bullet must redden, not just the count phrase).
    own_start = body.find("**Чем владеет init.**")
    own_end = body.find("Init пишет эти четыре файла")
    if own_start == -1 or own_end == -1 or own_start >= own_end:
        errors.append("ownership: the ownership section anchors are missing")
    else:
        list_part = body[own_start:own_end]
        for owned in OWNED_FILES:
            if f"- `{owned}`" not in list_part:
                errors.append(f"ownership: the list misses the {owned} file bullet")

    return errors


def test_skill_is_a_discoverable_directory_bundle():
    """spec: docs/plans/core-kb.md#Г5 — skills/init/SKILL.md."""
    assert SKILL.is_file(), "the init skill is missing"
    assert SKILL.parent.name == "init", "bundle directory must match the skill name"
    text = SKILL.read_text("utf-8")
    fields, _ = _parse_skill(text)
    assert fields["name"] == "init"
    assert 3 <= len(_unquote(fields["description"])) <= 500
    assert _contract_errors(text) == []


def test_block_is_verbatim_and_has_one_marker_pair():
    """spec: docs/plans/harness-agnostic.md#Г5 — один управляемый блок (DSH
    с `/ship`), дословный, с одной парой маркеров.
    spec: docs/plans/dsh-adaptation.md#Г2 — тот же блок init на DSH: `/ship`
    в блоке, одна пара маркеров."""
    text = SKILL.read_text("utf-8")
    assert _blocks(text) == [BLOCK]
    # The prose marker, the template and the verification grep each name the pair.
    assert text.count(BEGIN) == text.count(END) == 3


def test_templates_keep_one_paragraph_per_line():
    """target: issue 14 — шаблон `init` краснил DSH `verify-md-wrap`: обёрнутый
    пункт блока читается как абзац из нескольких строк. Шаблон обязан
    держать один абзац на одну физическую строку."""
    wrapped = _continuation_lines(BLOCK)
    assert wrapped == [], f"блок: абзац перенесён на строки {wrapped}"


def test_paragraph_guard_sees_every_continuation_kind():
    """target: issue 14 — guard обязан видеть перенос в каждой форме шаблона:
    пункт списка, абзац, цитата, упорядоченный список; и не краснеть на
    машинных слоях и структурных строках, иначе он врёт в обе стороны."""
    wrapped = {
        "пункт списка": ("- пункт\n  хвост\n", [2]),
        "абзац": ("строка\nхвост\n", [2]),
        "цитата": ("> цитата\n> хвост\n", [2]),
        "упорядоченный список": ("1. пункт\n   хвост\n", [2]),
    }
    for name, (sample, expected) in wrapped.items():
        assert _continuation_lines(sample) == expected, name
    structural = {
        "заголовок": "## Раздел\nтекст\n",
        "таблица": "| a | b |\n| c | d |\n",
        "фенс": "```\nкод\n  код\n```\n",
        "html-комментарий": "<!--\nтекст\n-->\nабзац\n",
    }
    for name, sample in structural.items():
        assert _continuation_lines(sample) == [], name


def test_entry_section_rules_are_pinned_and_mutation_reddens():
    """spec: docs/plans/entry-and-continuity.md#Г1 — секция
    «Вход в работу»: ship-правило с `/ship`, запрет план-режима без
    харнесс-ветки, состояние и команды."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == [], "the unmutated carrier must be clean"
    assert _blocks(text) == [BLOCK]
    flat_block = re.sub(r"\s+", " ", BLOCK)
    for rule in ENTRY_RULES:
        assert rule in flat_block, f"entry rule missing: {rule!r}"

    for rule in ENTRY_RULES:
        # The unwrapped block keeps every clause on one line, so each rule is a
        # literal substring; a re-wrap reddens here by name instead of skipping.
        assert rule in BLOCK, f"entry rule wrapped in BLOCK: {rule!r}"
        mutated_block = BLOCK.replace(rule, "", 1)
        mutated = text.replace(BLOCK, mutated_block, 1)
        assert _contract_errors(mutated), f"removal of {rule!r} did not redden"

    # The plan-mode clause stays a negation: flipping it reddens.
    flipped = text.replace("харнесса не используется", "харнесса используется", 1)
    assert flipped != text
    assert _contract_errors(flipped), "negation flip did not redden"

    # Step order: the state rule and the command bullet swap.
    state = ("- Состояние и порядок работы — поле `unit:` в спеке "
             "`docs/plans/<slug>.md` и тикеты `tickets/<slug>/`: следующий тикет "
             "выводится из папки юнита.\n")
    commands = ("- Команды: «стартуй юнит» — открыть draft-спеку; `ship` — командой "
                "`/ship` или «исполняй тикет N»; «деплой и обновление [имя_проекта]» — "
                "скилл `deliver`.\n")
    assert state in text and commands in text
    swapped = text.replace(state + commands, commands + state)
    assert swapped != text
    assert _contract_errors(swapped), "step-order swap did not redden"


def test_block_carries_no_chain_vocabulary():
    """spec: docs/plans/core-team-boundaries.md#Г3 — «Готово» 3, решение 3:
    блок init несёт команды ядра; словарь ведения снят — «цепочка»,
    «орк-промт», модельный вызов в автономной цепочке живут в team-бандле.
    Мутации: возврат команды цепочки, команды «орк-промт» и снятой
    user-only формулировки краснят контракт; паритет блока держит
    test_repo_managed_block_matches_the_init_block."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == [], "the unmutated carrier must be clean"
    flat_block = re.sub(r"\s+", " ", BLOCK)
    for phrase in BLOCK_RETIRED:
        assert phrase not in flat_block, \
            f"the retired phrase {phrase!r} survives in the block"
    assert "один тикет за запуск — вручную" in flat_block

    chain_back = text.replace(
        "скилл `deliver`.",
        "скилл `deliver`; «цепочка» — автономная цепочка\n"
        "  в чистой сессии, скилл `chain`.", 1)
    assert chain_back != text
    errors = _contract_errors(chain_back)
    assert any("retired chain vocabulary '«цепочка»'" in error
               for error in errors), errors
    assert any("retired chain vocabulary 'скилл `chain`'" in error
               for error in errors), errors

    orc_back = text.replace(
        "скилл `deliver`.",
        "скилл `deliver`; «орк-промт» — инициирующий\n"
        "  промпт оркестратора в continue.md, скилл `to-tickets`.", 1)
    assert orc_back != text
    errors = _contract_errors(orc_back)
    assert any("retired chain vocabulary '«орк-промт»'" in error
               for error in errors), errors
    assert any("retired chain vocabulary 'инициирующий промпт'" in error
               for error in errors), errors

    reverted = text.replace(
        "скилл `ship` исполняет один тикет за запуск — вручную командой `/ship`;",
        "скилл `ship` вызывается\n"
        "  командой `/ship`, один тикет за запуск;", 1)
    assert reverted != text
    errors = _contract_errors(reverted)
    assert any("скилл `ship` исполняет" in error for error in errors)
    assert any("один тикет за запуск — вручную" in error for error in errors)


def test_gitignore_set_is_five_lines():
    """spec: docs/plans/harness-agnostic.md#Г5 — пять строк `.gitignore` и
    проект-local корень скиллов; раскладка init на DSH
    (`docs/plans/dsh-adaptation.md`, Г2) — следствие 2; DSH пишет строки
    `.gitmark/`, `*-map.html`, `.scratch/`, literal корень `.agents/skills/`;
    пятая строка `.agents/packs/` — решение оператора при приёмке тикета 02
    standards-autoship (зацепка закрыта после приёмки тикета 03)."""
    text = SKILL.read_text("utf-8")
    assert _gitignore_sets(text) == [GITIGNORE]
    assert len(GITIGNORE) == 5


def test_harness_is_dsh_only():
    """spec: docs/plans/dsh-adaptation.md#Г2 — харнесс
    определяется доступным инструментом хоста, не путём; без `subagent` и
    `list_subagent_models` init останавливается с названным пробелом: второй
    ветки нет."""
    text = SKILL.read_text("utf-8")
    flat = re.sub(r"\s+", " ", text)
    for phrase in HARNESS_NEEDLES:
        assert phrase in flat, f"harness rule missing: {phrase!r}"

    no_subagent = text.replace("`list_subagent_models` и `subagent`",
                               "`list_subagent_models`", 1)
    assert no_subagent != text
    assert any("harness: missing" in error for error in _contract_errors(no_subagent))

    by_path = re.sub(r"Нет — назови пробел и остановись", "Нет — определи по пути",
                     text, count=1)
    assert by_path != text
    assert any("harness: missing" in error for error in _contract_errors(by_path))


def test_bootstrap_carries_the_standard_layout():
    """spec: docs/plans/dsh-adaptation.md#Г2 — стандартная раскладка
    шести ролей: таблица с маршрутами и уровнями, запись без ask, когда
    маршруты живы, и названное отклонение в остальных случаях."""
    text = SKILL.read_text("utf-8")
    layout = _branch(text, "## 4. Бутстрап ролей", "## 5. Заведи индекс трекера ишью")
    assert layout, "the bootstrap section is missing"
    for needle in LAYOUT_NEEDLES:
        assert needle in layout, f"bootstrap section lost {needle!r}"


def test_standard_layout_contract_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    the bootstrap contract rejects a lost standard table, a drifted route, a
    drifted level, a lost without-ask rule, a lost deviation report and a
    lost level-default clause."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    no_table = text.replace("**Стандартная раскладка.**", "Раскладка ролей:", 1)
    assert no_table != text
    assert any("**Стандартная раскладка.**" in error
               for error in _contract_errors(no_table))

    drifted = text.replace(
        "| `reviewer-code` | `deepseek-account/deepseek-flash` | `max` |",
        "| `reviewer-code` | `deepseek-account/deepseek-flash` | `high` |", 1)
    assert drifted != text
    assert any("| `reviewer-code`" in error
               for error in _contract_errors(drifted))

    drifted_level = text.replace(
        "| `critic` | `qwen-token-plan-glm/glm-5.4` | `max` |",
        "| `critic` | `qwen-token-plan-glm/glm-5.4` | `high` |", 1)
    assert drifted_level != text
    assert any("| `critic` |" in error
               for error in _contract_errors(drifted_level))

    drifted_curator = text.replace(
        "| `curator` | `deepseek-account/deepseek-flash` | `low` |",
        "| `curator` | `deepseek-account/deepseek-flash` | `max` |",
        1)
    assert drifted_curator != text
    assert any("| `curator` |" in error
               for error in _contract_errors(drifted_curator))

    no_askless = text.replace("запиши её без ask",
                              "спроси модель каждой роли", 1)
    assert no_askless != text
    assert any("запиши её без ask" in error
               for error in _contract_errors(no_askless))

    no_deviation = text.replace("назови отклонение от стандарта",
                                "назови выбор", 1)
    assert no_deviation != text
    assert any("назови отклонение от стандарта" in error
               for error in _contract_errors(no_deviation))

    no_level_default = text.replace("штатный дефолт модели", "дефолт харнесса", 1)
    assert no_level_default != text
    assert any("штатный дефолт модели" in error
               for error in _contract_errors(no_level_default))


def test_existing_config_verifies_the_matrix_against_the_live_catalog():
    """target: issue #16, the adjacent gap — the existing-config branch
    verifies every matrix pair against the live catalog and stops on a
    dead one."""
    text = SKILL.read_text("utf-8")
    existing = _existing_config_branch(text)
    assert existing, "the existing-config branch is missing"
    flat_existing = re.sub(r"\s+", " ", existing)
    for needle in LIVE_MATRIX_NEEDLES:
        assert needle in flat_existing, f"existing-config branch lost {needle!r}"


def test_live_catalog_contract_can_fail():
    """target: issue #16, the adjacent gap — the contract rejects a dropped
    live-catalog clause, a clause moved into the bootstrap branch, a
    clause moved after the sync and a lost stop-and-ask rule."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    clause = re.search(r"\*\*Живой каталог\.\*\*.*?(?=" + re.escape(SYNC_LEAD) + ")",
                       text, re.DOTALL).group(0)
    dropped = text.replace(clause, "", 1)
    assert dropped != text
    assert any("live catalog: missing '**Живой каталог.**'" in error
               for error in _contract_errors(dropped))

    moved = dropped.replace("**Конфига нет — бутстрап.**",
                            "**Конфига нет — бутстрап.**\n" + clause, 1)
    assert moved != text
    assert any("live catalog: missing" in error
               for error in _contract_errors(moved))

    no_stop = re.sub(r"Мёртвая пара —\s+не синхронизируй",
                     "Мёртвая пара — назови в отчёте", text, count=1)
    assert no_stop != text
    assert any("'Мёртвая пара — не синхронизируй'" in error
               for error in _contract_errors(no_stop))

    after = dropped.replace("**Конфига нет — бутстрап.**",
                            clause + "\n**Конфига нет — бутстрап.**", 1)
    assert after != text
    assert any("the check runs after the sync" in error
               for error in _contract_errors(after))


def test_bootstrap_writes_the_validation_pool():
    """spec: docs/plans/registry-source.md#Г4 — init несёт структуру
    пула (три различных модели по model-части), ask из живого каталога и
    запись после ответа; пар пула в скилле нет."""
    text = SKILL.read_text("utf-8")
    layout = _branch(text, "## 4. Бутстрап ролей", "## 5. Заведи индекс трекера ишью")
    assert layout, "the bootstrap section is missing"
    flat_layout = re.sub(r"\s+", " ", layout)
    for needle in POOL_NEEDLES:
        assert needle in flat_layout, f"bootstrap section lost {needle!r}"
    assert "Для паков назови итог" in text


def test_pool_contract_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    the pool contract rejects a lost pool marker, a lost structural clause, a
    lost matrix carrier, a lost live-catalog check, a lost operator ask and a
    returned slice wording."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    for old, new, needle in (
        ("**Пул валидации.**", "Пул:", "**Пул валидации.**"),
        ("три различных модели по model-части", "три маршрута пула",
         "три различных модели по model-части"),
        ("с живым `list_subagent_models`", "из конфига",
         "с живым `list_subagent_models`"),
        ("`POOL_ROUTES`", "POOL", "`POOL_ROUTES`"),  # all occurrences: table + step
        ("ask оператора", "молча", "ask оператора"),
        ("ask оператора",
         "ask оператора, пиши без ask",
         "pool: retired phrase 'пиши без ask' is back"),
        ("Пул — источник маршрутов членов консилиума",
         "Модель под срез. Пул — источник маршрутов членов консилиума",
         "pool: retired phrase 'модель под срез' is back"),
        ("причина выбора — в отчёте гейта",
         "причина по срезу — в отчёте гейта",
         "pool: retired phrase 'причина по срезу' is back"),
    ):
        # Whitespace-flexible replace: the clause may wrap at 80 columns,
        # the line structure of the rest of the skill stays intact.
        pattern = re.escape(old).replace("\\ ", r"\s+")
        # The matrix carrier is named twice (the reconcile step and the pool
        # clause): the probe drops both so the pool check must redden.
        mutated = re.sub(pattern, new, text, count=0 if old == "`POOL_ROUTES`" else 1)
        assert mutated != text, f"the mutation must change the text: {old!r}"
        assert any(needle in error for error in _contract_errors(mutated)), \
            (old, _contract_errors(mutated))


def test_init_owns_exactly_four_files():
    """spec: docs/plans/continue-removal.md#Г5 — «Готово» Г5: владение
    сжато до четырёх файлов (AGENTS.md, .gitignore, .agents/config.toml,
    issues/README.md) и счётной фразы «Четыре файла, ничего больше»;
    скелет файла состояния снят и не возвращается.
    spec: docs/plans/dry-contract.md#Г9 — индекс трекера ишью — четвёртый
    файл init; сами ишью init не создаёт."""
    assert len(OWNED_FILES) == 4
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    assert OWNERSHIP_COUNT in text
    for owned in OWNED_FILES:
        assert f"- `{owned}`" in text, f"the ownership list misses {owned}"
    three = text.replace(OWNERSHIP_COUNT, "Три файла, ничего больше", 1)
    assert three != text
    assert any("four-file count" in error for error in _contract_errors(three))


def _issue_template(text: str) -> str:
    """The issues/README.md template fence; empty when absent."""
    opening = "````markdown\n# Ишью — локальный трекер\n"
    start = text.find(opening)
    if start == -1:
        return ""
    start += len("````markdown\n")
    end = text.find("\n````\n", start)
    return text[start:end + 1] if end != -1 else ""


def _template_errors(skill_text: str, live: str) -> list[str]:
    """Tracker-contract errors: the template is present and leads the index."""
    template = _issue_template(skill_text)
    if not template:
        return ["the issues/README.md template fence is missing"]
    if not live.startswith(template):
        return ["the live issue tracker index drifted from the init template"]
    return []


def test_issue_tracker_template_matches_the_live_index():
    """spec: docs/plans/dry-contract.md#Г9 — контракт трекера — один текст:
    шаблон init и живой issues/README.md начинаются одинаково, разница —
    только строки индекса. Дрейф шаблона или его пропажа краснят."""
    text = SKILL.read_text("utf-8")
    live = (REPO / "issues" / "README.md").read_text("utf-8")
    assert _template_errors(text, live) == []
    drifted = text.replace("## Индекс\n", "## Порядок\n", 1)
    assert drifted != text
    assert any("drifted" in error for error in _template_errors(drifted, live))
    assert any("missing" in error for error in _template_errors("", live))


def test_init_has_no_skeleton():
    """spec: docs/plans/continue-removal.md#Г5 — «Готово» Г5: шаг скелета
    `docs/ops/continue.md` удалён из навыка; возврат шага, скелета или
    упоминания пути краснит контракт."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    for retired in ("docs/ops", "continue.md"):
        assert retired not in text, f"init still carries {retired!r}"
    assert re.search(r"^```markdown$", text, re.MULTILINE) is None, \
        "the skeleton fence is back"
    planted = text + (
        "\n## 4. Создай скелет continue.md\n\n"
        "`docs/ops/continue.md` — состояние работы проекта.\n")
    assert any("state file is back" in error
               for error in _contract_errors(planted))


def test_insertion_separator_is_named_not_contradicted():
    """spec: docs/plans/entry-and-continuity.md#Г1 — case 2 of the marker
    table inserts one separator blank line before the block; the description
    and the ownership section carry that, so «only between the markers» does
    not contradict the insertion (logika K10)."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    dropped = text.replace(f" ({SEPARATOR_CLAUSE})", "", 1)
    assert dropped != text
    assert any("insertion-separator clause" in error
               for error in _contract_errors(dropped))

    no_body = re.sub(
        r"одна пустая\s+строка-разделитель перед блоком\s+при его вставке",
        "граница блока", text, count=1)
    assert no_body != text
    assert any("insertion-separator exception" in error
               for error in _contract_errors(no_body))


def test_bootstrap_names_core_roles_and_their_routes():
    """spec: docs/plans/review-config.md#Г3 — перечень ролей ядра и их
    маршруты: реестр .agents/config.toml, проверка секций по ролям ядра."""
    text = SKILL.read_text("utf-8")
    for role in CORE_ROLES:
        assert role in text, f"core role {role} is not named"
    assert "активных" in text or "живым каталогом" in text
    assert ".agents/config.toml" in text


def test_model_distinctness_is_not_required():
    """spec: docs/plans/review-config.md#Г3 — модель роли назначает
    реестр; обязательного отличия от сессионной нет, старое требование
    не возвращается."""
    text = SKILL.read_text("utf-8")
    flat = re.sub(r"\s+", " ", text.lower())
    assert _contract_errors(text) == []
    for phrase in RETIRED_MODEL_RULE:
        assert phrase not in flat, f"retired model rule {phrase!r} is back"

    planted = text + "\nМодель роли `critic` рекомендуется отличной от модели сессии.\n"
    assert any("retired model rule" in error
               for error in _contract_errors(planted))


def test_existing_config_is_untouched_and_a_new_role_is_a_named_gap():
    """spec: docs/plans/review-config.md#Г3 — новая роль ядра при
    существующем конфиге: названный пропуск, без молчаливой дописки."""
    text = SKILL.read_text("utf-8")
    assert "не трогай" in text
    assert "пропуск" in text
    assert "не дописывай" in text


def test_no_model_source_stops_with_a_named_gap():
    """spec: docs/plans/review-config.md#Г3 — деградация без источника
    моделей — названный пробел."""
    text = SKILL.read_text("utf-8")
    assert "назови пробел и остановись" in text


def test_bootstrap_contract_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества — the
    bootstrap contract rejects a lost registry, a lost core role, a lost
    warning and a lost gap rule."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    no_registry = text.replace(".agents/config.toml", ".agents/roles.toml")
    assert no_registry != text
    assert any(".agents/config.toml" in error for error in _contract_errors(no_registry))

    # "kritic" does not contain the needle, so the replacement really removes it.
    no_critic = text.replace("critic", "kritic")
    assert no_critic != text
    assert any("critic" in error for error in _contract_errors(no_critic))

    no_warning = text.replace("назови его в отчёте", "перевыбор")
    assert no_warning != text
    assert any("назови его в отчёте" in error
               for error in _contract_errors(no_warning))

    no_gap = text.replace("назови пробел и остановись", "остановись")
    assert no_gap != text
    assert any("назови пробел и остановись" in error for error in _contract_errors(no_gap))


def test_zcode_purge_contract_can_fail():
    """invariant: docs/reference/harnesses.md#dsh — the contract rejects a
    returned ZCode root, host tool, generator, plan-mode parenthetical or a
    placeholder channel root, each named once, in any case."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    for leaked in ("\nUse `.zcode/skills` as the second root.\n",
                   "\nListModels marks the session model.\n",
                   "\nRun gen_agents.py from the init bundle.\n",
                   "\nВ ZCode — план-мод не используется.\n"):
        mutated = text + leaked
        assert _contract_errors(mutated), f"a returned rail {leaked!r} did not redden"


def test_registry_wording_contract_can_fail():
    """invariant: docs/plans/review-loose-ends.md#готово — the wording contract
    rejects the old registry phrase and the old bootstrap heading brought back,
    each once and in any case."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    reverted_body = text.replace("реестр ролей:", "реестр ролей ревью:", 1)
    assert reverted_body != text
    assert any("реестр ролей ревью" in error
               for error in _contract_errors(reverted_body))

    reverted_heading = text.replace("## 4. Бутстрап ролей\n",
                                    "## 4. Бутстрап ролей ревью\n")
    assert reverted_heading != text
    assert any("бутстрап ролей ревью" in error
               for error in _contract_errors(reverted_heading))

    # Case-insensitive: a capitalised return in the description is caught too.
    reverted_description = text.replace("реестр ролей .agents/config.toml",
                                        "Реестр ролей ревью .agents/config.toml")
    assert reverted_description != text
    assert any("реестр ролей ревью" in error
               for error in _contract_errors(reverted_description))

    # A wording wrapped across a line break is caught too.
    wrapped_return = text.replace("реестр ролей:", "реестр ролей\n  ревью:", 1)
    assert wrapped_return != text
    assert any("реестр ролей ревью" in error
               for error in _contract_errors(wrapped_return))


def test_role_count_contract_can_fail():
    """invariant: docs/plans/review-loose-ends.md#цель — формулировки ролей
    нейтральны к росту их числа: the contract rejects a counted check list,
    a counted bootstrap question, a returned review-role count, a phantom
    role and a dropped role in the check list."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    counted_list = text.replace("Сверь роли ядра —", "Сверь шесть ролей ядра —", 1)
    assert counted_list != text
    assert any("counted role snapshot" in error
               for error in _contract_errors(counted_list))

    counted_review = text.replace("Роли ядра поставляются одной раскладкой",
                                  "Четыре роли ядра поставляются одной раскладкой", 1)
    assert counted_review != text
    assert any("counted role snapshot" in error
               for error in _contract_errors(counted_review))

    # The counted-question guard stays armed even though the old curator
    # question wording left the skill with the per-role ask: any ordinal
    # before «вопрос» reddens on injection.
    injected = text + "\nШестой вопрос — модель роли `curator`.\n"
    assert any("counted question" in error
               for error in _contract_errors(injected))

    phantom = text.replace("`reviewer-spec`, `reviewer-tests`,",
                           "`reviewer-spec`, `reviewer-tests`, `extra-role`,", 1)
    assert phantom != text
    assert any("phantom extra-role role" in error
               for error in _contract_errors(phantom))

    dropped = text.replace("`reviewer-code`, `reviewer-kb`, `critic`, `curator`",
                           "`reviewer-code`, `critic`, `curator`", 1)
    assert dropped != text
    assert any("reviewer-kb" in error for error in _contract_errors(dropped))

    # Panel probes (dwfrun-71b03204): a duplicate entry, a non-role token,
    # the instrumental case, the next ordinal question, a rephrased anchor
    # and the numeral hidden inside a word.
    duplicated = re.sub(r"`reviewer-kb`,\s*`critic`,\s*`curator`",
                        "`reviewer-kb`, `critic`, `curator`, `reviewer-kb`", text, count=1)
    assert duplicated != text
    assert any("not a permutation" in error
               for error in _contract_errors(duplicated))

    alien_token = text.replace("`critic`, `curator` — с секциями",
                               "`critic`, `Extra` — с секциями", 1)
    assert alien_token != text
    assert any("non-role token" in error
               for error in _contract_errors(alien_token))

    instrumental = text.replace("Сверь роли ядра —",
                                 "Сверь шестью ролями ядра —", 1)
    assert instrumental != text
    assert any("counted role snapshot" in error
               for error in _contract_errors(instrumental))

    next_ordinal = text + "\nСедьмой вопрос — модель роли `curator`.\n"
    assert any("counted question" in error
               for error in _contract_errors(next_ordinal))

    rephrased_anchor = text.replace("Сверь роли ядра —", "Проверь роли ядра —", 1)
    assert rephrased_anchor != text
    assert any("check list anchor is missing" in error
               for error in _contract_errors(rephrased_anchor))

    # A numeral hidden inside a word must not fire (panel probe: «смотри
    # роли», «опять роль» had redden a word-boundary-less regex).
    for innocent in ("смотри роли", "опять роль", "внутри роли"):
        assert COUNTED_ROLE.search(innocent) is None, innocent


def test_repo_managed_block_matches_the_init_block():
    """invariant: docs/plans/harness-agnostic.md#готово (п. 6),
    docs/plans/dsh-adaptation.md#готово (2) — собственный блок репозитория
    равен DSH-шаблону init: корень в блоке literal, подстановки нет;
    прогон init из другой копии бандла перепишет блок — ожидаемое поведение,
    не дефект."""
    import re as _re

    agents = (REPO / "AGENTS.md").read_text("utf-8")
    match = _re.search(
        rf"{_re.escape(BEGIN)}\n(.*?){_re.escape(END)}", agents, _re.DOTALL)
    assert match, "the managed block is missing from AGENTS.md"
    inner = match.group(1)
    expected = BLOCK.replace(f"{BEGIN}\n", "").replace(f"\n{END}", "")
    assert inner.strip("\n") == expected.strip("\n")


PACK_DISCOVERY_NEEDLES = (
    ".agents/packs/",
    "validate_pack.py",
    "reviewer-<kontur>-<aspect>",
    "невалидный манифест",
    "бутстрап-вопросом",
    "останови шаг",
    "ask поднимает оркестратор",
    "Конфиг существует",
    "Конфига нет",
    "канон > стандарты проекта > пак команды > пак стека > базовый документ",
)


def _pack_discovery_missing(text: str) -> list[str]:
    layout = _branch(text, "## 4. Бутстрап ролей", "## 5. Заведи индекс трекера ишью")
    if not layout:
        return ["bootstrap section missing"]
    marker = "**Паки стандартов.**"
    if marker not in layout:
        return ["pack block missing"]
    block = layout.split(marker, 1)[1]
    flat = re.sub(r"\s+", " ", block)
    return [needle for needle in PACK_DISCOVERY_NEEDLES if needle not in flat]


def test_bootstrap_discovers_and_registers_packs():
    """spec: docs/plans/standards-autoship.md#Г3 — init обнаруживает
    .agents/packs/, валидирует манифесты валидатором бандла pack, называет
    пропуски; роли паков регистрируются бутстрап-вопросом, существующий
    конфиг не трогается; приоритет норм назван."""
    text = SKILL.read_text("utf-8")
    assert _pack_discovery_missing(text) == []
    assert "Для паков назови итог" in text


def test_missing_registry_section_is_reconciled_not_stopped():
    """spec: docs/reference/review-roles.md#матрица-поставки — отсутствующие
    секции ролей ядра и пул приводит sync_config.py (поставка = матрица), это
    не остановка и не «предложи добавить»; остановка остаётся для роли пака
    без значения: её модель — знание проекта, а не матрица."""
    text = SKILL.read_text("utf-8")
    assert "предложи добавить" not in text
    flat = re.sub(r"\s+", " ", text)
    assert "sync_config.py" in flat
    assert "Роль пака без секции — останови шаг" in flat
    assert text.count("останови шаг") >= 1


def test_pack_discovery_contract_can_fail():
    """spec: docs/plans/standards-autoship.md#Г3 — контракт обнаружения
    паков умеет падать: потеря каждого носителя краснит проверку. Мутация
    живёт внутри блока паков: «Конфиг существует»/«Конфига нет» есть и в
    бутстрапе ядра, их удаление там не снимает блок паков."""
    text = SKILL.read_text("utf-8")
    assert _pack_discovery_missing(text) == []
    marker = "**Паки стандартов.**"
    head, block = text.split(marker, 1)
    for needle in PACK_DISCOVERY_NEEDLES:
        pattern = re.escape(needle).replace("\\ ", r"\s+")
        mutated_block = re.sub(pattern, "", block, count=1, flags=re.IGNORECASE)
        assert mutated_block != block, \
            f"the mutation must change the text: {needle!r}"
        mutated = head + marker + mutated_block
        assert needle in _pack_discovery_missing(mutated), needle


# team-profiles 04 («Готово» 6, решение 15; спека перенесена в
# ontoship-team, носитель нормы — core-team-boundaries «Готово» 3):
# init называет team-бандл ссылкой в §5/отчёте — роли команды поставляет
# DSH-бандл пресетов уровня профиля, не пак стандартов. Имени личного
# репозитория и литералов маршрутов в навыке нет: init остаётся реестром
# панели и куратора, а канал поставки бандла — профиль, не проект.
TEAM_REFERENCE_NEEDLES = (
    "**Роли команды.**",
    "DSH-бандл пресетов уровня профиля, не пак стандартов",
    "init бандл не устанавливает",
    "Установку сверь перечнем бандлов профиля (`plugin_manager`)",
    "назови его в отчёте ссылкой на установленный бандл профиля",
    "без имени личного репозитория и без литералов маршрутов",
    "инструмента нет — назови пробел",
)
TEAM_REPORT_NEEDLE = (
    "Для ролей команды назови team-бандл ссылкой на установленный бандл"
)
PERSONAL_REPO_NAME = "ontoship-team"
ROUTE_TOKENS = ("qwen", "deepseek", "xhigh", "/max", "/high")


def _team_paragraph(text: str) -> str:
    """Блок «Роли команды» в §5: до блока конфига или до конца шага."""
    layout = _branch(text, "## 4. Бутстрап ролей", "## 5. Заведи индекс трекера ишью")
    marker = "**Роли команды.**"
    if marker not in layout:
        return ""
    block = layout.split(marker, 1)[1]
    return marker + block.split("**Конфиг существует.**", 1)[0]


def _team_reference_missing(text: str) -> list[str]:
    """Нарушения ссылки init на team-бандл; пусто — навык звучит верно."""
    paragraph = _team_paragraph(text)
    if not paragraph:
        return ["team-bundle reference block missing"]
    flat = re.sub(r"\s+", " ", paragraph)
    missing = [needle for needle in TEAM_REFERENCE_NEEDLES if needle not in flat]
    if PERSONAL_REPO_NAME in text.lower():
        missing.append("personal repo name is named")
    missing.extend(f"route literal {token!r}" for token in ROUTE_TOKENS
                   if token in flat.lower())
    report = re.sub(r"\s+", " ", text.split("## 7. Отчёт", 1)[-1])
    if TEAM_REPORT_NEEDLE not in report:
        missing.append("report line names the bundle by reference")
    return missing


def test_team_bundle_is_named_by_reference():
    """spec: docs/plans/core-team-boundaries.md#Г3 — «Готово» 3 (перенос
    team-profiles 05; бывш. «Готово» 6 team-profiles, решение 15):
    init называет team-бандл ссылкой в §5 и отчёте; роли команды — DSH-бандл
    пресетов уровня профиля, не пак; имени личного репозитория и литералов
    маршрутов нет. Красная проба — на базе team-profiles 04 (секции не было)."""
    text = SKILL.read_text("utf-8")
    assert _team_reference_missing(text) == []


def test_team_reference_contract_can_fail():
    """spec: docs/plans/core-team-boundaries.md#Г3 — «Готово» 3 (перенос
    team-profiles 05; бывш. «Готово» 6 team-profiles, решение 15):
    проверка ссылки init умеет падать — потеря каждого якоря, возврат имени
    личного репозитория, литерала маршрута и потеря строки отчёта краснят
    её. Ожидаемые значения — из «Готово» 3 и решения 3 спеки границ
    (решение 15 team-profiles инкорпорировано решением 3; носитель после
    переноса — ontoship-team/docs/plans/team-profiles.md), не из текста
    навыка."""
    text = SKILL.read_text("utf-8")
    assert _team_reference_missing(text) == []

    for needle in TEAM_REFERENCE_NEEDLES:
        pattern = re.escape(needle).replace("\\ ", r"\s+")
        mutated = re.sub(pattern, "", text, count=1, flags=re.IGNORECASE)
        assert mutated != text, f"the mutation must change the text: {needle!r}"
        assert _team_reference_missing(mutated), needle

    assert _team_reference_missing(
        text.replace("**Роли команды.**", f"**Роли команды** `{PERSONAL_REPO_NAME}`.", 1))
    assert _team_reference_missing(
        text.replace("пакет и версия", "пакет, версия и маршрут "
                     "`qwen-token-plan-deepseek/deepseek-v4.1-flash-1017`/`max`", 1))
    assert _team_reference_missing(
        text.replace(TEAM_REPORT_NEEDLE, "Для ролей команды назови бандл пакетом.", 1))


def test_new_file_newline_rule_is_pinned_and_mutation_reddens():
    """spec: docs/plans/entry-and-continuity.md#Г2 — уточнение
    случая «файл отсутствует»: новый файл байт-в-байт по шаблону, включая
    завершающий перевод строки; граница правила сохранения байтов (только
    существующие файлы) запинена; удаление клаузы и снятие границы краснят
    (рецидив исполнения S4/S5/S4b пробы deliver/03, ишью norm-fixes/01)."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == [], "the unmutated carrier must be clean"
    flat = re.sub(r"\s+", " ", text)
    for rule in NEW_FILE_NEWLINE_RULE:
        assert rule in flat, f"new-file newline rule missing: {rule!r}"

    for rule in NEW_FILE_NEWLINE_RULE:
        pattern = re.escape(rule).replace("\\ ", r"\s+")
        mutated = re.sub(pattern, "", text, count=1)
        assert mutated != text, f"the mutation must change the text: {rule!r}"
        assert _contract_errors(mutated), f"removal of {rule!r} did not redden"

    widened = text.replace("относится только к существующим файлам",
                           "относится ко всем файлам", 1)
    assert widened != text
    assert _contract_errors(widened), "scope widening did not redden"
