"""Ask-question form carriers (ask-question-readability).

The genre lives in ``docs/reference/text-style.md``; the six skills that ask
the operator carry the same short block «Форма ask-вопроса» and point to it
from every place that asks a question, except the verbatim plan-gate item and
the comprehension-check form. The canon and its bundle mirror do not carry
the retired limits («одно предложение», «два-три предложения, не отчёт»).

spec: docs/plans/ask-question-readability.md#Г1 — жанр ask-вопроса в
text-style, канон и зеркало называют жанр и сняли старые лимиты
spec: docs/plans/ask-question-readability.md#Г2 — одинаковый блок в шести
скиллах и указатель в каждом месте ask-вопроса, кроме план-гейта и сверки
понимания; блок и ссылка зеркала независимы от docs/
spec: docs/plans/ask-question-readability.md#Г3 — строка в AGENTS.md
spec: docs/plans/ask-question-readability.md#Г4 — старые лимиты сняты,
фразы сути сохранены
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TEXT_STYLE = REPO / "docs/reference/text-style.md"
CANON = REPO / "docs/decisions/ontoship-core.md"
MIRROR = REPO / "skills/ship/references/method-phases.md"
AGENTS = REPO / "AGENTS.md"

SKILLS = ("grilling", "to-tickets", "critic", "deliver", "ship", "pack")
GENRE_HEADING = "## Жанр ask-вопроса"
BLOCK_HEADING = "## Форма ask-вопроса"
POINTER = "«Форма ask-вопроса»"

GENRE_ANCHORS = (
    "Заголовок — 2–4 слова: объект и действие",
    "Поле вопроса — одно решение: 1–2 предложения или короткий список из "
    "2–3 пунктов, всего до 30 слов",
    "внутренние коды (короткие обозначения из документов проекта), "
    "сокращения и имена юнитов не употребляются",
    "номер тикета допустим; смысл называется словами",
    "Перечисление в поле вопроса — только списком, каждый пункт с новой "
    "строки; строка через запятую — дефект",
    "Название варианта — 1–4 слова; описание — одна строка, только если "
    "добавляет новый смысл, а не пересказывает название; рекомендованный — "
    "первым",
    "Отчёт фактами и доказательства — в чате до вызова; таблица и полотно "
    "в поле вопроса — дефект",
    "Тикет 04: чистка реестра",
    "Принять (рекомендую)",
)

BLOCK_ANCHORS = (
    "Заголовок — 2–4 слова: объект и действие",
    "Поле вопроса несёт само решение",
    "1–2 предложения или список из 2–3",
    "до 30 слов",
    "строка через запятую — дефект",
    "внутренние коды",
    "номер тикета допустим",
    "Название варианта — 1–4 слова",
    "рекомендованный — первым",
    "Отчёт фактами и доказательства — в чате до вызова",
    "таблица и полотно",
)

OLD_LIMITS = (
    "одно предложение",
    "два-три предложения, не отчёт",
    "выдержка в два-три предложения, не отчёт",
    "в поле вопроса — одно предложение",
)

# Places that ask the operator. The plan-gate item (grilling) and the
# comprehension check (to-tickets) are deliberate exceptions.
ASK_SITES = {
    "grilling": (
        "Цена доказательства входит во фронтир",
        "Задай оставшийся фронтир через ask-инструмент хоста",
        "классификацию корпуса",
        "раздел «Сверка фактов»",
        "Затем нарезка — по правилу канона",
    ),
    "to-tickets": (
        "проверь запись гейта проекций",
        "Предложи срезы через ask-инструмент хоста",
    ),
    "critic": (
        "пробел или отказ `ROLES_GAPS`",
        "Отказ первого прохода",
        "Меньше двух — стоп и вопрос оператору",
        "Падение или битая сводка председателя",
        "Подтверждение — ask-вопрос оператору",
        "оператору ask-инструментом хоста",
    ),
    "deliver": (
        "copy-продюсер — ask оператора о чекауте",
        "ask пути, не угадывай",
        "Свежая установка — ask канала link/copy",
        "Дрейф: установка на дрейфе",
        "протокол останавливается на ask удаления",
        "Ask-ноги протокола",
    ),
    "ship": (
        "Делегируй только ролью из активной раскладки",
        "нет записи — проход стоит и идёт вопрос оператору",
        "не ревью. Форма вопроса",
        "Незакрытое или остановка — вопрос оператору",
        "Пробел — остановка прохода и вопрос оператору",
        "Источник называется во входе роли",
        "**Провал роли.**",
        "записи нет — остановка и вопрос оператору",
        "решение оператору, проход стоит и вопрос уходит оператору",
        "Недоступный push — остановка и вопрос оператору",
        "незакрытое или остановка — вопрос оператору; форма вопроса",
    ),
    "pack": (
        "бутстрап-вопросом init",
        "документ ask-инструментом хоста один раз",
    ),
}

# Phrases that carry the essence of the old ask rules and must survive.
ESSENCE = {
    "grilling": (
        "поле вопроса несёт само решение",
        "идут в чат текстом перед вызовом",
        "следствие выбора, не свидетельства",
    ),
    "ship": (
        "отчёт фактами стоит в чате перед вызовом",
        "следствия выбора, не доказательства",
    ),
    "to-tickets": ("одно решение",),
}

ITEM_START = re.compile(r"^\s*(?:[-*]|\d+\.)\s")


def _flat(text: str) -> str:
    """Collapse wrapping and emphasis; phrasing is compared."""
    return re.sub(r"\s+", " ", text.replace("*", "")).strip().lower()


def _section(text: str, heading: str) -> str:
    """Body of one ``## `` section, matched case-insensitively by heading."""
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


def _site_block(text: str, marker: str) -> str:
    """The paragraph or list item that contains the marker."""
    lines = text.splitlines()
    index = next((i for i, line in enumerate(lines) if marker in line), None)
    if index is None:
        return ""
    start = index
    while (start > 0 and lines[start - 1].strip()
           and not ITEM_START.match(lines[start - 1])
           and not lines[start - 1].startswith("#")):
        start -= 1
    end = index + 1
    while (end < len(lines) and lines[end].strip()
           and not ITEM_START.match(lines[end])
           and not lines[end].startswith("#")):
        end += 1
    return "\n".join(lines[start:end])


def _skill_texts() -> dict[str, str]:
    return {skill: (REPO / "skills" / skill / "SKILL.md").read_text("utf-8")
            for skill in SKILLS}


def _blocks(texts: dict[str, str]) -> dict[str, str]:
    return {skill: _section(text, BLOCK_HEADING)
            for skill, text in texts.items()}


def _genre_errors(text: str) -> list[str]:
    section = _section(text, GENRE_HEADING)
    if not section:
        return [f"section {GENRE_HEADING!r} is missing"]
    flat = _flat(section)
    return [f"genre rule lost {anchor!r}"
            for anchor in GENRE_ANCHORS if _flat(anchor) not in flat]


def _old_limit_errors(text: str) -> list[str]:
    flat = _flat(text)
    return [f"retired limit {limit!r} is back"
            for limit in OLD_LIMITS if _flat(limit) in flat]


def _block_errors(blocks: dict[str, str]) -> list[str]:
    errors = []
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
            errors.append("the six ask-form blocks are not identical")
    return errors


def _pointer_errors(texts: dict[str, str]) -> list[str]:
    errors = []
    for skill, markers in ASK_SITES.items():
        text = texts[skill]
        for marker in markers:
            site = _site_block(text, marker)
            if not site:
                errors.append(f"{skill}: ask site {marker!r} is missing")
                continue
            if POINTER.lower() not in _flat(site):
                errors.append(
                    f"{skill}: ask site {marker!r} has no pointer to "
                    f"{POINTER}")
    return errors


def _docs_path_errors(blocks: dict[str, str], mirror: str) -> list[str]:
    errors = [f"{skill}: the block names a docs/ path"
              for skill, block in blocks.items() if "docs/" in block]
    if "docs/" in mirror:
        errors.append("the mirror's ask-form reference names a docs/ path")
    if POINTER.lower() not in _flat(mirror):
        errors.append(f"the mirror does not name {POINTER}")
    if "`ship`" not in mirror:
        errors.append("the mirror does not name the ship skill")
    return errors


def _essence_errors(texts: dict[str, str]) -> list[str]:
    errors = []
    for skill, text in texts.items():
        flat = _flat(text)
        errors.extend(f"{skill}: {limit!r} is back"
                      for limit in OLD_LIMITS if _flat(limit) in flat)
        errors.extend(f"{skill}: essence phrase {phrase!r} is missing"
                      for phrase in ESSENCE.get(skill, ())
                      if _flat(phrase) not in flat)
    return errors


def _replace_all(text: str, old: str, new: str) -> str:
    pattern = re.escape(old).replace(r"\ ", r"\s+")
    mutated = re.sub(pattern, new, text, flags=re.IGNORECASE)
    assert mutated != text, f"the mutation must change the text: {old!r}"
    return mutated


def test_genre_section_and_old_limits():
    """spec: docs/plans/ask-question-readability.md#Г1 — жанр ask-вопроса."""
    text = TEXT_STYLE.read_text("utf-8")
    assert _genre_errors(text) == []

    mutated = text.replace("Поле вопроса — одно решение",
                           "Поле вопроса — что угодно", 1)
    assert mutated != text
    assert any("Поле вопроса — одно решение" in error
               for error in _genre_errors(mutated))

    mutated = text.replace("Отчёт фактами и доказательства — в чате до вызова",
                           "Отчёт в поле вопроса", 1)
    assert mutated != text
    assert any("Отчёт фактами и доказательства" in error
               for error in _genre_errors(mutated))

    removed = text.replace(
        "Поле вопроса — одно решение: 1–2 предложения или короткий список из\n"
        "  2–3 пунктов, всего до 30 слов; простым языком; ",
        "", 1)
    assert removed != text
    assert any("Поле вопроса — одно решение" in error
               for error in _genre_errors(removed))

    canon = CANON.read_text("utf-8")
    mirror = MIRROR.read_text("utf-8")
    assert _old_limit_errors(canon) == []
    assert _old_limit_errors(mirror) == []
    for text_with_limit in (
        canon.replace("Жанр ask-вопроса",
                      "Жанр ask-вопроса, одно предложение", 1),
        mirror.replace("Жанр ask-вопроса",
                       "Жанр ask-вопроса, два-три предложения, не отчёт", 1),
    ):
        assert _old_limit_errors(text_with_limit), \
            "a planted retired limit must redden"


def test_six_skill_blocks_and_pointers():
    """spec: docs/plans/ask-question-readability.md#Г2 — блок и указатели."""
    texts = _skill_texts()
    blocks = _blocks(texts)
    assert _block_errors(blocks) == []
    assert _pointer_errors(texts) == []

    without_pointer = dict(texts)
    without_pointer["grilling"] = texts["grilling"].replace(
        "Форма вопроса — по блоку «Форма ask-вопроса»: поле вопроса",
        "Форма вопроса: поле вопроса", 1)
    assert without_pointer["grilling"] != texts["grilling"]
    assert any("ask site" in error and "pointer" in error
               for error in _pointer_errors(without_pointer))


def test_blocks_have_no_docs_paths():
    """spec: docs/plans/ask-question-readability.md#Г2 — блок и ссылка
    зеркала самодостаточны без docs/."""
    texts = _skill_texts()
    blocks = _blocks(texts)
    mirror = MIRROR.read_text("utf-8")
    assert _docs_path_errors(blocks, mirror) == []

    planted = dict(blocks)
    planted["critic"] = planted["critic"].replace(
        "Поле вопроса несёт само решение",
        "Поле вопроса несёт само решение (docs/reference/text-style.md)", 1)
    assert planted["critic"] != blocks["critic"]
    assert any("critic" in error for error in _docs_path_errors(planted, mirror))

    planted_mirror = mirror.replace(
        "Жанр ask-вопроса — блок",
        "Жанр ask-вопроса — docs/reference/text-style.md, блок", 1)
    assert planted_mirror != mirror
    assert any("mirror" in error
               for error in _docs_path_errors(blocks, planted_mirror))


def test_agents_digest_line():
    """spec: docs/plans/ask-question-readability.md#Г3 — строка в AGENTS."""
    text = AGENTS.read_text("utf-8")
    section = _section(text, "## Форма")
    assert section, "the project AGENTS.md has no «Форма» section"
    assert "жанр ask-вопроса" in _flat(section)

    mutated = text.replace("жанр ask-вопроса", "жанр вопроса", 1)
    assert mutated != text
    assert "жанр ask-вопроса" not in _flat(_section(mutated, "## Форма"))


def test_old_limits_gone_and_core_anchors_kept():
    """spec: docs/plans/ask-question-readability.md#Г4 — старые лимиты
    сняты, фразы сути сохранены."""
    texts = _skill_texts()
    assert _essence_errors(texts) == []

    for skill, limit in (("grilling", "одно предложение"),
                         ("to-tickets", "выдержка в два-три предложения, не отчёт"),
                         ("ship", "в поле вопроса — одно предложение")):
        planted = dict(texts)
        planted[skill] = _replace_all(planted[skill], "Поле вопроса",
                                      f"Поле вопроса {limit}. Поле вопроса")
        assert any(skill in error and "is back" in error
                   for error in _essence_errors(planted)), \
            f"a planted limit in {skill} must redden"

    stripped = dict(texts)
    stripped["grilling"] = _replace_all(
        stripped["grilling"], "поле вопроса несёт само решение",
        "поле вопроса несёт отчёт")
    assert any("essence phrase" in error
               for error in _essence_errors(stripped))
