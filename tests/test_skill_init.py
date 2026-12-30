"""Contract for the init skill and the managed block it writes.

The skill is prose: its "code" is the text an agent follows. These checks pin
the shipped artifact — the DSH frontmatter, the three files init owns
(AGENTS.md, .gitignore and the issue tracker index issues/README.md), the
marker cases, the verbatim DSH block, the plugin gate, the active-layout role
coverage and the delivery table. The project no longer ships a role registry:
`.agents/config.toml`, `sync_config.py`, `ROLE_ROUTES` and `POOL_ROUTES` left
the bundle, and `init` checks the plugin and the coverage instead of writing
routes.

spec: docs/plans/delegation-presets.md#Г7 — «Готово» Г7: реестр снят,
      `init` проверяет плагин и покрытие ролей активной раскладкой
spec: docs/plans/delegation-presets.md#Г8 — «Готово» Г8: таблица init —
      таблица поставки, маршрут отдаёт `spawn_role`, нет `config.toml` и
      `sync_config.py`
spec: docs/plans/harness-agnostic.md#Г5 — skills/init/SKILL.md, the managed
      block, .gitignore (five lines), the project-local skill root
spec: docs/plans/continue-removal.md#Г5 — «Готово» Г5: init владеет
      тремя файлами, шаг скелета файла состояния удалён
spec: docs/plans/dry-contract.md#Г9 — индекс трекера ишью — третий файл init
spec: docs/plans/core-team-boundaries.md#Г3 — блок init несёт команды ядра
spec: docs/plans/deliver.md#Г2 — строка «Команды» блока несёт команду
      поставки/обновления со ссылкой на скилл deliver
spec: docs/plans/delegation-roles.md#Г5 — «Готово» Г5: блок «Вход в работу»
      несёт правило делегирования, мутация «маршрут выбираешь сам» краснит
spec: docs/plans/layouts-panel-creation.md#Г4 — отказ «раскладка не настроена»
      останавливает init на шаге покрытия и не создаёт индекс ишью
invariant: docs/plans/workflow-skills.md#ограничения — no registry, provenance,
      Reel or acceptance chord
invariant: docs/plans/review-config.md#ограничения — no harness root named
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
              "chairman", "curator", "worker", "mechanic", "scout")
# The ownership contract (ticket 04 of delegation-presets): the registry left
# init, so three files remain. Single source: the needles, the list check and
# the mutations all read these constants.
OWNED_FILES = ("AGENTS.md", ".gitignore", "issues/README.md")
OWNERSHIP_COUNT = "Три файла, ничего больше"
# norm-fixes/01: новые файлы кончаются переводом строки по шаблону; правило
# сохранения байтов — только для существующих.
NEW_FILE_NEWLINE_RULE = (
    "Новые файлы — байт-в-байт по шаблону, включая завершающий перевод строки",
    "относится только к существующим файлам",
)
# logika K10: the description and the ownership section must agree with case 2
# of the marker table — insertion puts one separator blank line before the block.
SEPARATOR_CLAUSE = "при вставке — одна пустая строка-разделитель перед блоком"
SEPARATOR_EXCEPTION = ("одна пустая строка-разделитель перед блоком "
                       "при его вставке")
BOOTSTRAP_NEEDLES = (
    OWNERSHIP_COUNT,
    "активный профиль",
    "назовите пробел и остановитесь",
    "пропуск",
    "не дописывайте",
    "не трогайте",
    "Сверьте роли ядра",
    "`curator`, `worker`, `mechanic`, `scout` — с покрытием отчёта",
) + CORE_ROLES

# One rail: the harness is DSH, picked by the host tool the session carries,
# not by a path. A session without the tools stops with a named gap — there is
# no second branch to fall back to.
HARNESS_NEEDLES = (
    "Харнесс — DSH",
    "определяется доступным инструментом хоста",
    "`list_subagent_models`",
    "`subagent`",
    "Нет — назовите пробел и остановитесь",
    "на чужом харнессе он не работает",
)

# The plugin gate (spawn-fresh-layout Г5): the session holds exactly the two
# plugin tools `spawn_role` and `roles_check`; another set stops before any
# write with the named reason, installs the bundle and reloads the plugin
# before `roles_check`. Removed tool literals stay out of the skill.
PLUGIN_NEEDLES = (
    "плагин раскладок `dsh-ontoship`",
    "он ровно из двух",
    "`spawn_role` и `roles_check`",
    "Других инструментов этого плагина в сессии",
    "плагин старой версии, не перезагружен или не установлен в профиль",
    "до любых записей",
    "`dsh plugin --profile <профиль> add <каталог бандла>`",
    "`node --import tsx/esm <чекаут DSH>/apps/cli/src/bin.ts plugin --profile <профиль> add <каталог бандла>`",
    "перезагрузите плагин в профиле хоста или перезапустите процесс DSH",
    "только после перезагрузки",
    "`web` и `headless`",
)

# The coverage gate (ticket 04, K4.2): init calls `roles_check` and refuses on
# a gap; a pack role the layout does not cover is a named stop, not silence.
COVERAGE_NEEDLES = (
    "активный профиль",
    "активную раскладку",
    "покрыта маршрутом",
    "`ROLES_GAPS`",
    "непокрытые роли",
    "Роль ядра без покрытия — отказ, не пропуск",
    "Непокрытая роль пака —",
    "остановка шага и вопрос оператору",
    "роль, активный профиль и раскладку",
    "`LAYOUTS_NOT_CONFIGURED`",
    "раскладка не настроена",
    "панель «Раскладки Онтошип»",
    "`issues/README.md` не создавай",
)

# Г8: the shipped table is the delivery table, not a layout; routes come from
# `spawn_role`, and the table is a recommendation, never a project registry.
DELIVERY_TABLE_NEEDLES = (
    "**Таблица поставки.**",
    "`qwen-token-plan-max/qwen4-max`",
    "`qwen-token-plan-glm/glm-5.4`",
    "`deepseek-account/deepseek-flash`",
    "`qwen-token-plan/qwen3.8-flash`",
    "| `reviewer-spec` | `qwen-token-plan-max/qwen4-max` | `medium` |",
    "| `reviewer-tests` | `qwen-token-plan-glm/glm-5.4` | `max` |",
    "| `reviewer-code` | `deepseek-account/deepseek-flash` | `max` |",
    "| `reviewer-kb` | `qwen-token-plan/qwen3.8-flash` | `xhigh` |",
    "| `critic` | `qwen-token-plan-glm/glm-5.4` | `max` |",
    "| `chairman` | `deepseek-account/deepseek-flash` | `max` |",
    "| `curator` | `deepseek-account/deepseek-flash` | `low` |",
    "| `worker` | `deepseek-account/deepseek-flash` | `high` |",
    "| `mechanic` | `deepseek-account/deepseek-flash` | `max` |",
    "| `scout` | `qwen-token-plan/qwen3.8-flash` | `xhigh` |",
    "рекомендуемый первый выбор",
    "маршрут роли отдаёт `spawn_role`",
    "не реестр проекта",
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

# The removed registry and its code must not return into init (K4.1, K4.4).
FORBIDDEN_REGISTRY = (
    ".agents/config.toml",
    "config.toml",
    "sync_config",
    "ROLE_ROUTES",
    "POOL_ROUTES",
    "[validation]",
    "Стандартная раскладка",
    "реестр ролей проекта",
)

FORBIDDEN = ("registry", "provenance", "reel", "acceptance chord", "inventory",
             "serve", ".dsh", ".qoder", "commands.md",
             # the ZCode purge (operator decision): the skill names no ZCode
             # root, tool or generator, anywhere, in any case.
             "zcode", ".zcode", "ListModels", "gen_agents", "план-мод",
             "навыковый корень канала")
# review-loose-ends: the registry wording must stay neutral to role growth, so
# the two old wordings are forbidden anywhere in the skill, in any case.
FORBIDDEN_WORDINGS = ("реестр ролей ревью", "бутстрап ролей ревью", "шестой вопрос")

# hooks: a digit or a Russian numeral — nominative or the oblique case forms —
# right before «рол…» (optionally «ревью-рол…») is a stale role-count snapshot.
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
- Ищите до ответа или записи: загрузите скилл `kb-search`. Движок лежит в `.agents/skills/kb-search/gitmark.py`; корень — `.agents/skills`.
- Новые или обновлённые документы: загрузите скилл `kb-curate` — сначала поиск, никогда не дублируйте.
- Сопровождение после правки документов:

  ```sh
  python3 .agents/skills/kb-search/gitmark.py index
  python3 .agents/skills/kb-search/gitmark.py lint --strict
  python3 .agents/skills/kb-search/gitmark.py map -o docs-map.html
  ```

- KB — это markdown + git: `.gitmark/`, `*-map.html` и `.scratch/` производные или эфемерные — никогда не коммитятся.

## Вход в работу (OntoShip)

- Изменения этого проекта идут через ship-флоу: скилл `ship` исполняет один тикет за запуск — вручную командой `/ship`. При этом свободные правки в обход тикета не делаются — прямые решения оператора выше этого правила.
- Делегируйте только ролью из активной раскладки: роли нет — остановка и вопрос оператору; маршрут выбирает `spawn_role`, не сессия.
- Запрос плана открывает draft-спеку через скилл `grilling`; режим плана харнесса не используется.
- Состояние и порядок работы — поле `unit:` в спеке `docs/plans/<slug>.md` и тикеты `tickets/<slug>/`: следующий тикет выводится из папки юнита.
- Команды: «стартуй юнит» — открыть draft-спеку; «онтошип оркестр, юнит <slug>» — скилл `orchestrator`; `ship` — командой `/ship` или «исполняй тикет N»; «деплой и обновление [имя_проекта]» — скилл `deliver`.

## Упрощённый технический русский (УТР)

- Весь русский текст, который агент создаёт или правит, идёт по УТР — упрощённому техническому русскому. Стандарт — ГОСТ Р 58049—2017, раздел 8.2. Правило охватывает чат, ответы, вопросы, статусы, документы, комментарии, README и инструкции. Правила применяйте только к русскому тексту.
- Исключения: не применяйте к художественному тексту, маркетингу и публичным постам: УТР намеренно сухой. Не применяйте к коду — правила касаются только естественного языка. Цитаты, юридический текст и текст стандарта не переписывают. Идентификаторы, имена файлов, ключи конфигурации, команды и вывод программы оставляйте как есть. Их не переводят и не склоняют.
- Форма: одна мысль — одно предложение. 8.2.5.1 — не длиннее 20 слов по правилам подсчёта ниже. 8.2.3.4 — прямой порядок слов: подлежащее не в конце, дополнение не перед сказуемым. 8.2.3.3 — действительный залог, неопределённо-личные и безличные конструкции. 8.2.3.13 — страдательный залог в инструкциях не применяют. Глагол первым, повелительное наклонение множественного числа. Единственное число запрещено (8.2.3.9). Императив множественного числа. Одно предложение — одна команда. Две допустимы только для одновременных действий (8.2.5.2).
- Термины: 8.2.3.7 — один термин на одно понятие во всём тексте. Синонимы запрещены. 8.2.3.5 — метафоры, сравнения, сленг и жаргон запрещены. 8.2.3.6 — иностранное слово не применяют при наличии равнозначного русского.
- Точность и безопасность: условие, ограничение, число и предупреждение не теряют ради краткости (8.2.3.15, 8.2.4.1). Предупреждение сохраняет полноту, даже если превышает 20 слов (8.2.7).
- Приоритет правил при конфликте: точность смысла; безопасность; единство терминологии; целостность кода; краткость и простота.
- Приоритет УТР: правила проекта, скиллов и канона уступают УТР в языке и форме. Проектный `AGENTS.md` не отменяет УТР. Остальная цепочка приоритетов норм сохраняется.
- УТР — основной текстовый скилл для русского текста. Модель сама не вызывает другие текстовые скиллы: их применяют только по явному запросу оператора на конкретный текст или файл. Оператор вызывает такой скилл командой `/имя` в сообщении.
- Полные правила, примеры и линтер — в установленном скилле `simplified-technical-russian` (`SKILL.md`, `scripts/utr_lint.py`). Термины метода — в `glossary.json` этого скилла.

## Правило текста оператору

- Первая строка — ответ или статус словами: что сделано, что решено, что идёт или что нужно от оператора. Отчёт фактами, без хроники прохода.
- Детали — списком, каждый пункт с новой строки; плотное перечисление в скобках через запятую — дефект.
- Внутренние коды (короткие обозначения из документов проекта), сокращения, имена ролей и юнитов не употребляются. Смысл называйте словами: «проверка тестов», «проверка документации», «обязательная правка», «необязательное замечание». Номер тикета и путь к файлу допустимы.
- Находка — что не так и что делать; приоритет словами, не кодом. Сухие строки находок с приоритетом и местом остаются для файла тикета и исполнителя; оператору они идут по этому правилу.
- Промежуточный статус называет, что уже проверено, что ещё идёт и что дальше.
- Заголовок — 2–4 слова: объект и действие.
- Поле вопроса несёт само решение. Перечисление — списком из 2–3 пунктов, каждый пункт с новой строки. Строка через запятую — дефект.
- Название варианта — 1–4 слова; описание — одна строка, только если добавляет новый смысл, а не пересказывает название; рекомендованный — первым.
- Один ask-вызов несёт один вопрос; несколько вопросов — отдельные вызовы.
- Рекомендованный вариант — первым; к его названию дописан ровно машинный литерал `(Recommended)`; UI скрывает литерал и показывает значок «Рекомендуется» с предвыбором.
- Агент сам исследует варианты, отбрасывает негодные и приносит одну рекомендацию с обоснованием. Вопрос оператору — только для содержательного решения оператора: цена, риск, необратимость, явное требование.
- Перекладывать анализ на оператора — дефект. Тривиальные технические развилки агент решает сам до вопроса.
- Вопрос и варианты самодостаточны без истории чата; в описании варианта — следствие выбора; рекомендация обоснована.
- Отчёт фактами и доказательства — в чате до вызова. В описаниях вариантов пишут следствие выбора, не свидетельства. Таблица и полотно в поле вопроса — дефект. При этом стена отчёта в поле вопроса — тот же дефект, что полотно вопросов.
<!-- END ontoship -->
"""

# Rule clauses of the entry section.
ENTRY_RULES = (
    "свободные правки в обход тикета не",
    "Делегируйте только ролью из активной раскладки",
    "роли нет — остановка и вопрос оператору",
    "маршрут выбирает `spawn_role`, не сессия",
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


def _drop(text: str, phrase: str) -> str:
    """Remove one wrapped phrase; the prose wraps at 80 columns."""
    pattern = re.escape(phrase).replace("\\ ", r"\s+")
    return re.sub(pattern, "", text, flags=re.IGNORECASE)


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

    The list line is «Сверьте роли ядра — `a`, `b`, … — с покрытием отчёта»;
    whitespace is flattened first because the prose wraps at 80 columns.
    Returns the names and whether the anchor phrase was found at all; every
    backticked token of the span must be a role-shaped name.
    """
    flattened = re.sub(r"\s+", " ", text)
    match = re.search(r"Сверьте роли ядра — (.*?) — с покрытием отчёта", flattened)
    if not match:
        return [], False
    tokens = re.findall(r"`([^`]+)`", match.group(1))
    roles = [token for token in tokens if re.fullmatch(r"[a-z0-9][a-z0-9-]*", token)]
    return roles, len(roles) == len(tokens)


def _continuation_lines(text: str) -> list[int]:
    """Numbers of lines continuing a paragraph; DSH `verify-md-wrap` reddens."""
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
                   "уже актуален", "замените только внутренний текст",
                   "создайте его, содержащим ровно блок ниже",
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
    for needle in PLUGIN_NEEDLES:
        if needle not in flat_body:
            errors.append(f"plugin: missing {needle!r}")
    for needle in COVERAGE_NEEDLES:
        if needle not in flat_body:
            errors.append(f"coverage: missing {needle!r}")
    for needle in BOOTSTRAP_NEEDLES:
        if needle not in flat_body:
            errors.append(f"bootstrap: missing {needle!r}")
    for needle in DELIVERY_TABLE_NEEDLES:
        if needle not in flat_body:
            errors.append(f"delivery table: missing {needle!r}")

    # The registry left the project: any return reddens by name.
    for needle in FORBIDDEN_REGISTRY:
        if needle.lower() in re.sub(r"\s+", " ", text.lower()):
            errors.append(f"retired registry entity {needle!r} is back")

    for phrase in RETIRED_MODEL_RULE:
        if phrase in re.sub(r"\s+", " ", text.lower()):
            errors.append(f"retired model rule {phrase!r} is back")

    for term in FORBIDDEN:
        if _mentions(text, term):
            errors.append(f"forbidden entity {term!r}")

    # Whitespace is flattened first: the skill prose wraps at 80 columns, so a
    # wording returned across a line break must still redden.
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

    if ".agents/skills/kb-search/gitmark.py" not in text:
        errors.append("body: the literal skill root is missing")

    for retired in ("docs/ops/", "continue.md"):
        if retired in text:
            errors.append(f"continue: the state file is back ({retired!r})")

    flat_text = re.sub(r"\s+", " ", text)
    if OWNERSHIP_COUNT not in flat_text:
        errors.append("ownership: missing the three-file count")
    if SEPARATOR_EXCEPTION not in flat_text:
        errors.append("ownership: the insertion-separator exception is missing")

    own_start = body.find("**Чем владеет init.**")
    own_end = body.find("Init пишет эти три файла")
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
    с `/ship`), дословный, с одной парой маркеров."""
    text = SKILL.read_text("utf-8")
    assert _blocks(text) == [BLOCK]
    assert text.count(BEGIN) == text.count(END) == 3


def test_templates_keep_one_paragraph_per_line():
    """target: issue 14 — шаблон `init` краснил DSH `verify-md-wrap`."""
    wrapped = _continuation_lines(BLOCK)
    assert wrapped == [], f"блок: абзац перенесён на строки {wrapped}"


def test_paragraph_guard_sees_every_continuation_kind():
    """target: issue 14 — guard обязан видеть перенос в каждой форме шаблона."""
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
    """spec: docs/plans/entry-and-continuity.md#Г1 — секция «Вход в работу».
    spec: docs/plans/delegation-roles.md#Г5 — правило делегирования в блоке,
    подмена «маршрут выбираешь сам» краснит контракт."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    assert _blocks(text) == [BLOCK]
    flat_block = re.sub(r"\s+", " ", BLOCK)
    for rule in ENTRY_RULES:
        assert rule in flat_block, f"entry rule missing: {rule!r}"

    for rule in ENTRY_RULES:
        assert rule in BLOCK, f"entry rule wrapped in BLOCK: {rule!r}"
        mutated = text.replace(BLOCK, BLOCK.replace(rule, "", 1), 1)
        assert _contract_errors(mutated), f"removal of {rule!r} did not redden"

    flipped = text.replace("харнесса не используется", "харнесса используется", 1)
    assert flipped != text
    assert _contract_errors(flipped), "negation flip did not redden"

    route_flip = text.replace("маршрут выбирает `spawn_role`",
                              "маршрут выбираешь сам", 1)
    assert route_flip != text, "the route mutation must change the text"
    assert any("маршрут выбирает `spawn_role`" in error
               for error in _contract_errors(route_flip)), \
        "the «маршрут выбираешь сам» mutation did not redden"


def test_block_carries_no_chain_vocabulary():
    """spec: docs/plans/core-team-boundaries.md#Г3 — словарь ведения снят."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    flat_block = re.sub(r"\s+", " ", BLOCK)
    for phrase in BLOCK_RETIRED:
        assert phrase not in flat_block
    chain_back = text.replace(
        "скилл `deliver`.",
        "скилл `deliver`; «цепочка» — автономная цепочка\n"
        "  в чистой сессии, скилл `chain`.", 1)
    assert _contract_errors(chain_back)
    orc_back = text.replace(
        "скилл `deliver`.",
        "скилл `deliver`; «орк-промт» — инициирующий\n"
        "  промпт оркестратора.", 1)
    assert _contract_errors(orc_back)


def test_gitignore_set_is_five_lines():
    """spec: docs/plans/harness-agnostic.md#Г5 — пять строк `.gitignore`."""
    text = SKILL.read_text("utf-8")
    assert _gitignore_sets(text) == [GITIGNORE]
    assert len(GITIGNORE) == 5


def test_harness_is_dsh_only():
    """spec: docs/plans/dsh-adaptation.md#Г2 — харнесс определяется
    инструментом хоста, не путём; без инструментов — названный пробел."""
    text = SKILL.read_text("utf-8")
    flat = re.sub(r"\s+", " ", text)
    for phrase in HARNESS_NEEDLES:
        assert phrase in flat, f"harness rule missing: {phrase!r}"

    no_subagent = text.replace("`list_subagent_models` и `subagent`",
                               "`list_subagent_models`", 1)
    assert no_subagent != text
    assert any("harness: missing" in error for error in _contract_errors(no_subagent))

    by_path = re.sub(r"Нет — назовите пробел и остановитесь", "Нет — определи по пути",
                     text, count=1)
    assert by_path != text
    assert any("harness: missing" in error for error in _contract_errors(by_path))


def test_init_refuses_without_the_plugin():
    """spec: docs/plans/delegation-presets.md#Г7 — K4.2: init без
    установленного плагина или с другим набором инструментов отказывает
    громко, до любых записей; реестр не пишется, подмены нет. Мутация:
    снятие отказа краснит контракт."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    flat = re.sub(r"\s+", " ", text)
    for needle in PLUGIN_NEEDLES:
        assert needle in flat, f"plugin gate lost {needle!r}"
    assert "Набор другой — стоп до любых записей" in flat
    assert "до любых записей" in flat

    for needle in PLUGIN_NEEDLES:
        mutated = _drop(text, needle)
        assert mutated != text, f"the mutation must remove {needle!r}"
        assert any("plugin: missing" in error
                   for error in _contract_errors(mutated)), needle


def test_init_requires_exact_plugin_tools_and_reload():
    """spec: docs/plans/spawn-fresh-layout.md#Г5 — K2.1: init требует ровно
    два инструмента плагина `spawn_role` и `roles_check` до вызова
    `roles_check`, называет причину старого или неперезагруженного плагина,
    доставку через `dsh plugin` и `node --import tsx/esm` без `dsh` в `PATH`
    и перезагрузку плагина или процесса DSH до `roles_check`; снятых имён
    инструментов в тексте нет."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    assert "spawn_batch_begin" not in text
    assert "spawn_batch_end" not in text
    step = _branch(text, "## 0. Проверьте харнесс и плагин",
                   "## 1. Найдите корень проекта")
    assert step, "the harness and plugin section is missing"
    flat = re.sub(r"\s+", " ", step)
    for needle in (
        "он ровно из двух",
        "`spawn_role` и `roles_check`",
        "Других инструментов этого плагина в сессии быть не должно",
        "Набор другой — стоп до любых записей и до `roles_check`",
        "Причина — «плагин старой версии, не перезагружен или не установлен в профиль»",
        "`dsh plugin --profile <профиль> add <каталог бандла>`",
        "`node --import tsx/esm <чекаут DSH>/apps/cli/src/bin.ts plugin --profile <профиль> add <каталог бандла>`",
        "перезагрузите плагин в профиле хоста или перезапустите процесс DSH",
        "только после перезагрузки",
    ):
        assert needle in flat, f"plugin reload contract lost {needle!r}"
    assert "Нет хотя бы одного — громкий отказ" not in flat
    assert "До вызова `roles_check`" in flat
    assert flat.index("До вызова `roles_check`") < flat.index("вызовите `roles_check`")
    assert flat.index("перезагрузите плагин") < flat.index("вызовите `roles_check`")
    for condition in ("Если CLI `dsh` есть в `PATH`",
                      "Если CLI `dsh` нет в `PATH`"):
        assert condition in flat, f"install condition lost {condition!r}"
    assert flat.index("Если CLI `dsh` есть в `PATH`") < flat.index(
        "`dsh plugin --profile <профиль> add <каталог бандла>`")
    assert flat.index("Если CLI `dsh` нет в `PATH`") < flat.index(
        "`node --import tsx/esm <чекаут DSH>/apps/cli/src/bin.ts plugin --profile <профиль> add <каталог бандла>`")
    assert flat.index("он ровно из двух") < flat.index("вызовите `roles_check`")
    for command in (
        "`dsh plugin --profile <профиль> add <каталог бандла>`",
        "`node --import tsx/esm <чекаут DSH>/apps/cli/src/bin.ts plugin --profile <профиль> add <каталог бандла>`",
    ):
        assert flat.index(command) < flat.index("перезагрузите плагин"), command
    assert "Других способов поставки и молчаливого пропуска нет" in flat


def test_init_checks_the_active_layout_coverage():
    """spec: docs/plans/delegation-presets.md#Г7 — K4.2: init вызывает
    `roles_check` и отказывает на непокрытой роли ядра или пака; молчания и
    дописывания нет.
    spec: docs/reference/review-roles.md#матрица-поставки — каждая роль
    покрыта маршрутом активной раскладки, непокрытая — отказ.
    invariant: docs/reference/review-roles.md#матрица-поставки — непокрытая
    роль — отказ, не молчание."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    layout = _branch(text, "## 4. Проверьте покрытие ролей",
                     "## 5. Заведите индекс трекера ишью")
    assert layout, "the coverage section is missing"
    flat = re.sub(r"\s+", " ", layout)
    for needle in COVERAGE_NEEDLES:
        assert needle in flat, f"coverage contract lost {needle!r}"

    for needle in COVERAGE_NEEDLES:
        mutated = _drop(text, needle)
        assert mutated != text, f"the mutation must remove {needle!r}"
        assert any("coverage: missing" in error
                   for error in _contract_errors(mutated)), needle


def test_init_writes_no_registry():
    """spec: docs/plans/delegation-presets.md#Г7 — K4.1, K4.4: `.agents/config.toml`,
    `sync_config.py`, `ROLE_ROUTES` и `POOL_ROUTES` сняты; init реестр не
    пишет, а покрытие называет «реестр ролей init не пишет»."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    flat = re.sub(r"\s+", " ", text)
    assert "реестр ролей init не пишет" in flat
    for needle in FORBIDDEN_REGISTRY:
        assert needle.lower() not in flat.lower(), \
            f"the retired registry entity {needle!r} is back"

    for needle in (".agents/config.toml", "sync_config.py", "ROLE_ROUTES",
                   "POOL_ROUTES"):
        assert needle not in text
        planted = text + f"\nЗапиши {needle} в проект.\n"
        assert any("retired registry entity" in error
                   for error in _contract_errors(planted)), needle


def test_delivery_table_is_named_and_routes_come_from_spawn_role():
    """spec: docs/plans/delegation-presets.md#Г8 — K4.4: таблица init —
    таблица поставки, а не раскладка; маршрут отдаёт `spawn_role`, таблица —
    рекомендация первого выбора, не реестр проекта."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    section = _branch(text, "## 4. Проверьте покрытие ролей",
                      "## 5. Заведите индекс трекера ишью")
    assert section, "the coverage section is missing"
    for needle in DELIVERY_TABLE_NEEDLES:
        assert needle in section, f"delivery table lost {needle!r}"

    for old, new in (
        ("**Таблица поставки.**", "**Стандартная раскладка.**"),
        ("маршрут роли отдаёт `spawn_role`", "маршрут роли берётся из таблицы"),
        ("не реестр проекта", "реестр проекта"),
    ):
        mutated = text.replace(old, new)
        assert mutated != text, old
        errors = _contract_errors(mutated)
        assert any("delivery table" in error or "retired registry entity" in error
                   for error in errors), (old, errors)


def test_delivery_table_contract_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    the delivery table rejects a lost table, a drifted route, a drifted level
    and a lost recommendation clause."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    no_table = text.replace("**Таблица поставки.**", "Раскладка ролей:", 1)
    assert no_table != text
    assert any("**Таблица поставки.**" in error
               for error in _contract_errors(no_table))

    drifted = text.replace(
        "| `critic` | `qwen-token-plan-glm/glm-5.4` | `max` |",
        "| `critic` | `qwen-token-plan-glm/glm-5.4` | `high` |", 1)
    assert drifted != text
    assert any("| `critic` |" in error for error in _contract_errors(drifted))

    no_recommendation = text.replace("рекомендуемый первый выбор",
                                     "обязательный маршрут", 1)
    assert no_recommendation != text
    assert any("рекомендуемый первый выбор" in error
               for error in _contract_errors(no_recommendation))


def test_init_owns_exactly_three_files():
    """spec: docs/plans/continue-removal.md#Г5 — владение сжато до трёх
    файлов; реестр ролей — не файл init."""
    assert len(OWNED_FILES) == 3
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    assert OWNERSHIP_COUNT in text
    for owned in OWNED_FILES:
        assert f"- `{owned}`" in text, f"the ownership list misses {owned}"
    four = text.replace(OWNERSHIP_COUNT, "Четыре файла, ничего больше", 1)
    assert four != text
    assert any("three-file count" in error for error in _contract_errors(four))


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
    """spec: docs/plans/dry-contract.md#Г9 — контракт трекера — один текст."""
    text = SKILL.read_text("utf-8")
    live = (REPO / "issues" / "README.md").read_text("utf-8")
    assert _template_errors(text, live) == []
    drifted = text.replace("## Индекс\n", "## Порядок\n", 1)
    assert drifted != text
    assert any("drifted" in error for error in _template_errors(drifted, live))
    assert any("missing" in error for error in _template_errors("", live))


def test_init_has_no_skeleton():
    """spec: docs/plans/continue-removal.md#Г5 — шаг скелета снят."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    for retired in ("docs/ops", "continue.md"):
        assert retired not in text, f"init still carries {retired!r}"
    planted = text + (
        "\n## 4. Создай скелет continue.md\n\n"
        "`docs/ops/continue.md` — состояние работы проекта.\n")
    assert any("state file is back" in error
               for error in _contract_errors(planted))


def test_insertion_separator_is_named_not_contradicted():
    """spec: docs/plans/entry-and-continuity.md#Г1 — case 2 of the marker
    table inserts one separator blank line before the block."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    dropped = text.replace(f" ({SEPARATOR_CLAUSE})", "", 1)
    assert dropped != text
    assert any("insertion-separator clause" in error
               for error in _contract_errors(dropped))

    no_body = re.sub(
        r"одна\s+пустая\s+строка-разделитель перед блоком\s+при его вставке",
        "граница блока", text, count=1)
    assert no_body != text
    assert any("insertion-separator exception" in error
               for error in _contract_errors(no_body))


def test_bootstrap_names_core_roles_and_the_plugin_tools():
    """spec: docs/plans/review-config.md#Г3 — перечень ролей ядра и их
    маршруты: роли ядра названы, покрытие проверяет плагин раскладок."""
    text = SKILL.read_text("utf-8")
    for role in CORE_ROLES:
        assert role in text, f"core role {role} is not named"
    assert "`roles_check`" in text
    assert "`spawn_role`" in text


def test_model_distinctness_is_not_required():
    """spec: docs/plans/review-config.md#Г3 — обязательного отличия от
    сессионной модели нет, старое требование не возвращается."""
    text = SKILL.read_text("utf-8")
    flat = re.sub(r"\s+", " ", text.lower())
    assert _contract_errors(text) == []
    for phrase in RETIRED_MODEL_RULE:
        assert phrase not in flat

    planted = text + "\nМодель роли `critic` рекомендуется отличной от модели сессии.\n"
    assert any("retired model rule" in error
               for error in _contract_errors(planted))


def test_no_model_source_stops_with_a_named_gap():
    """spec: docs/plans/review-config.md#Г3 — деградация без источника
    моделей — названный пробел."""
    text = SKILL.read_text("utf-8")
    assert "назовите пробел и остановитесь" in text


def test_bootstrap_contract_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества — the
    bootstrap contract rejects a lost core role, a lost plugin tool and a lost
    gap rule."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    no_critic = text.replace("critic", "kritic")
    assert no_critic != text
    assert any("critic" in error for error in _contract_errors(no_critic))

    no_gap = text.replace("назовите пробел и остановитесь", "остановись")
    assert no_gap != text
    assert any("назовите пробел и остановитесь" in error
               for error in _contract_errors(no_gap))

    no_tool = text.replace("`roles_check`", "`roles`")
    assert no_tool != text
    assert any("plugin: missing" in error for error in _contract_errors(no_tool))


def test_zcode_purge_contract_can_fail():
    """invariant: docs/reference/harnesses.md#dsh — the contract rejects a
    returned ZCode root, host tool, generator or plan-mode parenthetical."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    for leaked in ("\nUse `.zcode/skills` as the second root.\n",
                   "\nListModels marks the session model.\n",
                   "\nRun gen_agents.py from the init bundle.\n",
                   "\nВ ZCode — план-мод не используется.\n"):
        mutated = text + leaked
        assert _contract_errors(mutated), f"a returned rail {leaked!r} did not redden"


def test_registry_wording_contract_can_fail():
    """invariant: docs/plans/review-loose-ends.md#критерии-готовности — the old review
    registry phrase does not return, even across a line break."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    reverted_body = text.replace("реестр ролей init", "реестр ролей ревью init", 1)
    assert reverted_body != text
    assert any("реестр ролей ревью" in error
               for error in _contract_errors(reverted_body))

    wrapped_return = text.replace("реестр ролей init", "реестр ролей\n  ревью init", 1)
    assert wrapped_return != text
    assert any("реестр ролей ревью" in error
               for error in _contract_errors(wrapped_return))


def test_role_count_contract_can_fail():
    """invariant: docs/plans/review-loose-ends.md#цель — формулировки ролей
    нейтральны к росту их числа."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []

    counted_list = text.replace("Сверьте роли ядра —", "Сверь шесть ролей ядра —", 1)
    assert any("counted role snapshot" in error
               for error in _contract_errors(counted_list))

    injected = text + "\nШестой вопрос — модель роли `curator`.\n"
    assert any("counted question" in error for error in _contract_errors(injected))

    phantom = text.replace("`reviewer-spec`, `reviewer-tests`,",
                           "`reviewer-spec`, `reviewer-tests`, `extra-role`,", 1)
    assert any("phantom extra-role role" in error
               for error in _contract_errors(phantom))

    dropped = re.sub(r"`reviewer-code`,\s+`reviewer-kb`, `critic`, `chairman`",
                     "`reviewer-code`, `critic`, `chairman`", text, count=1)
    assert any("reviewer-kb" in error for error in _contract_errors(dropped))

    duplicated = re.sub(r"`reviewer-kb`,\s*`critic`,\s*`chairman`",
                        "`reviewer-kb`, `critic`, `chairman`, `reviewer-kb`", text,
                        count=1)
    assert any("not a permutation" in error
               for error in _contract_errors(duplicated))

    alien_token = text.replace("`worker`", "`Extra`", 1)
    assert any("non-role token" in error
               for error in _contract_errors(alien_token))

    rephrased_anchor = text.replace("Сверьте роли ядра —", "Проверьте роли ядра —", 1)
    assert any("check list anchor is missing" in error
               for error in _contract_errors(rephrased_anchor))

    for innocent in ("смотри роли", "опять роль", "внутри роли"):
        assert COUNTED_ROLE.search(innocent) is None, innocent


def test_repo_managed_block_matches_the_init_block():
    """invariant: docs/plans/continue-removal.md#критерии-готовности — собственный
    блок репозитория равен DSH-шаблону init."""
    agents = (REPO / "AGENTS.md").read_text("utf-8")
    match = re.search(
        rf"{re.escape(BEGIN)}\n(.*?){re.escape(END)}", agents, re.DOTALL)
    assert match, "the managed block is missing from AGENTS.md"
    inner = match.group(1)
    expected = BLOCK.replace(f"{BEGIN}\n", "").replace(f"\n{END}", "")
    assert inner.strip("\n") == expected.strip("\n")


PACK_DISCOVERY_NEEDLES = (
    ".agents/packs/",
    "validate_pack.py",
    "reviewer-<kontur>-<aspect>",
    "невалидный манифест",
    "остановите шаг",
    "роль, активный профиль и раскладку",
    "Плагин манифесты паков не читает",
    "канон > стандарты проекта > пак команды > пак стека > базовый документ",
)


def _pack_discovery_missing(text: str) -> list[str]:
    layout = _branch(text, "## 4. Проверьте покрытие ролей",
                     "## 5. Заведите индекс трекера ишью")
    if not layout:
        return ["bootstrap section missing"]
    marker = "**Паки стандартов.**"
    if marker not in layout:
        return ["pack block missing"]
    block = layout.split(marker, 1)[1]
    flat = re.sub(r"\s+", " ", block)
    return [needle for needle in PACK_DISCOVERY_NEEDLES if needle not in flat]


def test_bootstrap_discovers_and_checks_pack_roles():
    """spec: docs/plans/standards-autoship.md#Г3 — init обнаруживает
    .agents/packs/, валидирует манифесты, называет пропуски; роль пака без
    покрытия — остановка шага, плагин манифесты паков не читает."""
    text = SKILL.read_text("utf-8")
    assert _pack_discovery_missing(text) == []
    assert "Для паков назовите итог" in re.sub(r"\s+", " ", text)


def test_pack_discovery_contract_can_fail():
    """spec: docs/plans/standards-autoship.md#Г3 — потеря каждого носителя
    краснит проверку."""
    text = SKILL.read_text("utf-8")
    assert _pack_discovery_missing(text) == []
    marker = "**Паки стандартов.**"
    head, block = text.split(marker, 1)
    for needle in PACK_DISCOVERY_NEEDLES:
        pattern = re.escape(needle).replace("\\ ", r"\s+")
        mutated_block = re.sub(pattern, "", block, count=1, flags=re.IGNORECASE)
        assert mutated_block != block, f"the mutation must change the text: {needle!r}"
        assert needle in _pack_discovery_missing(head + marker + mutated_block), \
            needle


def test_new_file_newline_rule_is_pinned_and_mutation_reddens():
    """spec: docs/plans/entry-and-continuity.md#Г2 — новый файл байт-в-байт
    по шаблону, включая завершающий перевод строки."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    flat = re.sub(r"\s+", " ", text)
    for rule in NEW_FILE_NEWLINE_RULE:
        assert rule in flat

    for rule in NEW_FILE_NEWLINE_RULE:
        pattern = re.escape(rule).replace("\\ ", r"\s+")
        mutated = re.sub(pattern, "", text, count=1)
        assert mutated != text
        assert _contract_errors(mutated), f"removal of {rule!r} did not redden"

    widened = text.replace("относится только к существующим файлам",
                           "относится ко всем файлам", 1)
    assert widened != text
    assert _contract_errors(widened), "scope widening did not redden"

# operator-text Г1: the managed block carries the single full rule for the
# operator text. Old form names must not return; anchors cover both forms
# and the canonical requirements.
OPERATOR_TEXT_HEADING = "## Правило текста оператору"
OPERATOR_TEXT_ANCHORS = (
    "Первая строка — ответ или статус словами",
    "Детали — списком, каждый пункт с новой строки",
    "плотное перечисление в скобках через запятую — дефект",
    "Строка через запятую — дефект",
    "Внутренние коды (короткие обозначения из документов проекта)",
    "Смысл называйте словами: «проверка тестов», «проверка документации», "
    "«обязательная правка», «необязательное замечание»",
    "Номер тикета и путь к файлу допустимы",
    "Находка — что не так и что делать",
    "Сухие строки находок с приоритетом и местом",
    "Промежуточный статус называет, что уже проверено",
    "Заголовок — 2–4 слова: объект и действие",
    "Поле вопроса несёт само решение",
    "списком из 2–3 пунктов",
    "Название варианта — 1–4 слова",
    "рекомендованный — первым",
    "Один ask-вызов несёт один вопрос; несколько вопросов — отдельные вызовы.",
    "к его названию дописан ровно машинный литерал `(Recommended)`",
    "UI скрывает литерал и показывает значок «Рекомендуется» с предвыбором",
    "Агент сам исследует варианты, отбрасывает негодные и приносит одну рекомендацию с обоснованием",
    "Перекладывать анализ на оператора — дефект",
    "Вопрос и варианты самодостаточны без истории чата",
    "Отчёт фактами и доказательства — в чате до вызова",
    "следствие выбора, не свидетельства",
    "стена отчёта в поле вопроса — тот же дефект",
)
OPERATOR_TEXT_OLD_NAMES = (
    "Форма ask-вопроса",
    "Форма сообщения оператору",
    "Жанр ask-вопроса",
    "Жанр сообщения оператору",
    "message-form",
)


def _operator_rule_errors(text: str) -> list[str]:
    """Violated operator-text rule in the managed block; empty is sound."""
    blocks = _blocks(text)
    if not blocks:
        return ["the managed block is missing"]
    block = blocks[0]
    heading_at = block.find(OPERATOR_TEXT_HEADING)
    if heading_at < 0:
        return [f"section {OPERATOR_TEXT_HEADING!r} is missing"]
    section = block[heading_at:]
    flat = re.sub(r"\s+", " ", section.replace("**", "")).lower()
    errors = [f"rule lost anchor {anchor!r}"
              for anchor in OPERATOR_TEXT_ANCHORS
              if re.sub(r"\s+", " ", anchor).lower() not in flat]
    errors.extend(f"old form name {name!r} is back"
                  for name in OPERATOR_TEXT_OLD_NAMES
                  if name.lower() in flat)
    return errors


def test_operator_text_rule_in_init_template():
    """spec: docs/plans/operator-text.md#Г1 — полное правило текста
    оператору в управляемом блоке init: требования обеих форм и канона,
    новый заголовок, старых имён блоков нет; remove-мутация краснит."""
    text = SKILL.read_text("utf-8")
    assert _blocks(text) == [BLOCK]
    assert _operator_rule_errors(text) == []

    for anchor in OPERATOR_TEXT_ANCHORS:
        pattern = re.escape(anchor).replace(r"\ ", r"\s+")
        mutated = re.sub(pattern, "", text, count=1, flags=re.IGNORECASE)
        assert mutated != text, f"the mutation must change the text: {anchor!r}"
        assert _operator_rule_errors(mutated), \
            f"removal of {anchor!r} did not redden"
    for name in OPERATOR_TEXT_OLD_NAMES:
        mutated = text.replace(
            OPERATOR_TEXT_HEADING + "\n",
            OPERATOR_TEXT_HEADING + f"\n\n{name}\n", 1)
        assert mutated != text
        assert _operator_rule_errors(mutated), name

def test_init_stops_on_not_configured_layout_before_issue_index():
    """spec: docs/plans/layouts-panel-creation.md#Г4 — при отсутствии живого
    файла init останавливается на шаге покрытия, называет причину и панель;
    AGENTS.md и .gitignore могли обновиться, индекс ишью не создаётся."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    layout = _branch(text, "## 4. Проверьте покрытие ролей",
                     "## 5. Заведите индекс трекера ишью")
    assert layout, "the coverage section is missing"
    flat = re.sub(r"\s+", " ", layout)
    for needle in ("`LAYOUTS_NOT_CONFIGURED`", "раскладка не настроена",
                   "панель «Раскладки Онтошип»",
                   "`issues/README.md` не создавай"):
        assert needle in flat, f"not-configured refusal lost {needle!r}"
        mutated = _drop(text, needle)
        assert mutated != text, f"the mutation must remove {needle!r}"
        assert any("coverage: missing" in error
                   for error in _contract_errors(mutated)), needle
