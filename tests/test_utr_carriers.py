"""Live carriers translated to UTR (utr-adoption ticket 04).

spec: docs/plans/utr-adoption.md#Г5 — живые носители переведены на УТР,
      канон и зеркало держат приоритет УТР, блок init несёт ядро и указатель
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import test_utr_core

REPO = Path(__file__).resolve().parent.parent
LINTER = (REPO / "skills" / "simplified-technical-russian" / "scripts"
          / "utr_lint.py")
EVIDENCE = REPO / "tickets" / "utr-adoption" / "04-evidence"
LIVE_CARRIERS = (
    REPO / "docs" / "decisions" / "ontoship-core.md",
    REPO / "skills" / "ship" / "references" / "method-phases.md",
    REPO / "docs" / "ontology.md",
    REPO / "skills" / "kb-curate" / "ontology.md",
    REPO / "docs" / "README.md",
    REPO / "docs" / "decisions" / "README.md",
    REPO / "docs" / "reference" / "README.md",
    REPO / "docs" / "reference" / "baseline-standards.md",
    REPO / "docs" / "reference" / "dsh-session-probe.md",
    REPO / "docs" / "reference" / "sources.md",
    REPO / "docs" / "reference" / "spec-kit-comparison.md",
    REPO / "docs" / "reference" / "versioning.md",
    REPO / "docs" / "ops" / "README.md",
    REPO / "docs" / "ops" / "migration-dry-contract.md",
    REPO / "docs" / "ops" / "registry-migration.md",
    REPO / "docs" / "ops" / "upgrade.md",
    REPO / "README.md",
    REPO / "skills" / "README.md",
    REPO / "plugins" / "dsh-ontoship" / "README.md",
    REPO / "skills" / "pack" / "reference-pack" / "roles" / "reference-code.md",
    REPO / "skills" / "pack" / "reference-pack" / "standards"
    / "reference-standards.md",
    REPO / "skills" / "kb-search" / "SKILL.md",
    REPO / "skills" / "kb-curate" / "SKILL.md",
    REPO / "skills" / "testing" / "SKILL.md",
    REPO / "skills" / "testing" / "references" / "quality-rule.md",
    REPO / "docs" / "reference" / "testing.md",
    REPO / "skills" / "onto-doc" / "SKILL.md",
    REPO / "skills" / "onto-doc" / "references" / "ontodoc-run.md",
    REPO / "docs" / "reference" / "harnesses.md",
    REPO / "docs" / "reference" / "pack-contract.md",
    REPO / "skills" / "pack" / "references" / "pack-contract.md",
    REPO / "docs" / "reference" / "text-style.md",
    REPO / "docs" / "reference" / "review-roles.md",
    REPO / "skills" / "ship" / "references" / "review-panel.md",
    REPO / "docs" / "reference" / "model-comparison.md",
    REPO / "AGENTS.md",
    REPO / ".agents" / "redpolitika.md",
    REPO / "skills" / "init" / "SKILL.md",
    REPO / "skills" / "grilling" / "SKILL.md",
    REPO / "skills" / "to-tickets" / "SKILL.md",
    REPO / "skills" / "critic" / "SKILL.md",
    REPO / "skills" / "deliver" / "SKILL.md",
    REPO / "skills" / "ship" / "SKILL.md",
    REPO / "skills" / "pack" / "SKILL.md",
    REPO / "skills" / "orchestrator" / "SKILL.md",
)
# Формы повелительного наклонения единственного числа, которые обязаны
# исчезнуть из живых носителей. Список расширяет IMPERATIVE_SG линтера:
# линтер смотрит только первые слова предложения и пропускает таблицы,
# поэтому тест проверяет весь текст носителей.
SINGULAR_IMPERATIVES = (
    "нажми", "открой", "закрой", "введи", "выбери", "проверь", "установи",
    "запусти", "добавь", "удали", "сохрани", "посмотри", "сделай", "укажи",
    "замени", "настрой", "перейди", "скопируй", "вставь", "включи", "выключи",
    "отправь", "создай", "напиши", "прочитай", "читай", "смотри", "жми",
    "кликни", "обнови", "измени", "задай", "возьми", "поставь", "убери",
    "останови", "перезапусти", "подожди", "попробуй", "убедись", "учти",
    "заполни", "отключи", "подключи", "собери", "разверни", "откати", "жди",
    "правь", "используй", "отказывай", "разложи", "расклади", "воспроизведи",
    "исправляй", "найди", "сверь", "проверяй", "учитывай", "называй",
    "указывай", "выбирай", "думай", "помни", "держи", "бери", "пиши",
    "зови", "скажи", "спроси", "ответь", "реши", "прими", "отдай", "верни",
    "учи", "знай", "делай", "работай", "оставляй", "меняй", "убирай",
    "избегай", "опиши", "объясни", "приведи", "сравни", "оцени", "запомни",
    "умей", "различай", "следуй", "веди", "ищи", "изучи", "спрашивай",
)
OLD_NORMS = (
    "императив единственного числа",
    "без «вы»-форм",
    "«вы»-формы не используются",
    "всего до 30 слов",
    "1–2 предложения",
    "1-2 предложения",
    "императив или инфинитив, без",
)
ASK_LIMITS = (
    "Заголовок — 2–4 слова",
    "списком из 2–3 пунктов",
    "Название варианта — 1–4 слова",
    "описание — одна строка",
)
PRIORITY_CLAUSE = (
    "Язык и форма — по УТР; остальная цепочка приоритетов норм сохраняется.")
CHAIN = "канон > стандарты проекта > пак команды > пак стека > базовый документ"


def _priority_ok(text: str) -> bool:
    return PRIORITY_CLAUSE in text and CHAIN in text


def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def _lint() -> list[dict]:
    proc = subprocess.run(
        [sys.executable, str(LINTER), "--format", "json",
         "--fail-on", "never", *[str(p) for p in LIVE_CARRIERS]],
        cwd=REPO, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def _init_template() -> str:
    text = (REPO / "skills" / "init" / "SKILL.md").read_text("utf-8")
    blocks = [match for match in re.findall(
        r"^````markdown\n(.*?)^````$", text,
        re.MULTILINE | re.DOTALL)
        if "<!-- BEGIN ontoship -->" in match]
    assert len(blocks) == 1, "init carries no single managed-block template"
    return blocks[0]


def _root_block() -> str:
    text = (REPO / "AGENTS.md").read_text("utf-8")
    match = re.search(
        r"<!-- BEGIN ontoship -->\n(.*?)\n<!-- END ontoship -->",
        text, re.DOTALL)
    assert match, "root AGENTS.md has no managed block"
    return (match.group(0).splitlines()[0] + "\n"
            + match.group(1) + "\n<!-- END ontoship -->\n")


def test_all_live_carriers_use_utr() -> None:
    """spec: docs/plans/utr-adoption.md#Г5 — поиск старых норм по живым
    носителям пуст, линтер не даёт ошибок STR001/STR030, интерфейсные
    лимиты ask и правило маркера сохранены."""
    missing = [str(path.relative_to(REPO))
               for path in LIVE_CARRIERS if not path.is_file()]
    assert missing == [], missing
    for path in LIVE_CARRIERS:
        flat = _flat(path.read_text("utf-8"))
        for old in OLD_NORMS:
            assert old not in flat, f"{path.relative_to(REPO)}: {old!r}"
        for word in SINGULAR_IMPERATIVES:
            found = re.search(
                rf"(?<![а-яёА-ЯЁ]){word}(?![а-яёА-ЯЁ])", path.read_text("utf-8"),
                re.IGNORECASE)
            assert found is None, f"{path.relative_to(REPO)}: {word!r}"

    second_person = re.compile(r"[а-яё]+(?:ешь|ёшь|ишь)(?![а-яё])",
                               re.IGNORECASE)
    for path in LIVE_CARRIERS:
        text = path.read_text("utf-8")
        for found in second_person.finditer(text):
            assert found.group(0).lower() == "лишь", (
                f"{path.relative_to(REPO)}: {found.group(0)!r}")
        for word in ("ты", "тебя", "тебе", "тобой", "твой", "твоя", "твоё",
                     "твои", "публиковал"):
            assert re.search(
                rf"(?<![а-яёА-ЯЁ]){word}(?![а-яёА-ЯЁ])", text,
                re.IGNORECASE) is None, f"{path.relative_to(REPO)}: {word!r}"

    errors = [item for item in _lint()
              if item["rule"] in ("STR001", "STR030")]
    assert errors == [], errors[:5]

    for carrier, text in (("init", _init_template()),
                          ("AGENTS.md", _root_block())):
        flat = _flat(text)
        for limit in ASK_LIMITS:
            assert limit in flat, f"{carrier}: нет {limit!r}"
        assert "машинный литерал `(Recommended)`" in flat
        assert "Рекомендованный вариант — первым" in flat

    log = (EVIDENCE / "carriers.log").read_text("utf-8")
    assert "Итого: ошибок 0" in log
    assert "маркер (Recommended): True" in log
    assert "равны: False" not in log
    assert "test_all_live_carriers_use_utr" in log


def test_canon_priority_clause() -> None:
    """spec: docs/plans/utr-adoption.md#Г5 — канон и зеркало держат одну
    оговорку приоритета УТР, остальная цепочка норм сохранена."""
    canon = _flat(
        (REPO / "docs" / "decisions" / "ontoship-core.md").read_text("utf-8"))
    mirror = _flat(
        (REPO / "skills" / "ship" / "references" / "method-phases.md")
        .read_text("utf-8"))
    for name, text in (("канон", canon), ("зеркало", mirror)):
        assert _priority_ok(text), name

    mut = mirror.replace(PRIORITY_CLAUSE, "Язык — по УТР.", 1)
    assert mut != mirror
    assert not _priority_ok(mut)

    sync = (REPO / "tests" / "test_canon_sync.py").read_text("utf-8")
    assert PRIORITY_CLAUSE in sync

    log = (EVIDENCE / "canon.log").read_text("utf-8")
    assert PRIORITY_CLAUSE in log
    assert "test_canon_priority_clause" in log


def test_init_managed_block_carries_utr() -> None:
    """spec: docs/plans/utr-adoption.md#Г5 — шаблон init и управляемый блок
    проекта равны, несут ядро УТР, указатель на скилл и глоссарий."""
    template = _init_template()
    root = _root_block()
    assert template == root, "managed blocks differ"
    flat = _flat(template)
    for anchor in test_utr_core.UTR_ANCHORS:
        assert anchor in flat, anchor
    for anchor in ("установленном скилле `simplified-technical-russian`",
                   "`scripts/utr_lint.py`", "`glossary.json`"):
        assert anchor in flat, anchor

    log = (EVIDENCE / "init.log").read_text("utf-8")
    assert "test_init_managed_block_carries_utr" in log
    assert "различий нет" in log
