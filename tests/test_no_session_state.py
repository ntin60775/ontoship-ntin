"""Guard: the method keeps no session-state file.

The unit `continue-removal` deletes `docs/ops/continue.md` and replaces it with
a state map derived from files: `unit:` in the spec, `Статус:` in the ticket,
gate records in the unit folder. These checks pin the deletion, the inventory
of the file's sections, the shape of the plans index, the tracker rules and
the live carriers — and prove each check can fail (mutation probes).

spec: docs/plans/continue-removal.md#Г1 — Г1: файла нет, знание не
      потеряно, у каждого раздела есть дом с иглой
spec: docs/plans/continue-removal.md#Г2 — Г2: индекс планов — индекс
      папки без статусов и прозы
spec: docs/plans/continue-removal.md#Г3 — Г3: трекер без летописи,
      правила и следующий тикет
spec: docs/plans/continue-removal.md#Г7 — Г7: живые носители чисты,
      живые носители чисты, включая протокол `deliver`
spec: docs/plans/continue-removal.md#Г12 — Г12: зависимый плагин удалён
invariant: docs/decisions/ontoship-core.md#одно правило качества — the guard
      rejects a seeded mention, a lost rule and a rewritten index
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import test_assertion_diff

REPO = Path(__file__).resolve().parent.parent
STATE = "docs/ops/continue.md"
UNIT = Path("tickets/continue-removal")
FACTS = UNIT / "02-evidence" / "facts.md"
PLUGIN = ".dsh-created-plugins/bd6e3948-7d7f-4290-b12d-a11e815237cc"

# The file's eight sections on `2bc807a`; the inventory must cover each one.
SECTIONS = (
    "Где мы",
    "Что осталось (по проекту)",
    "Что где лежит",
    "Порядок тикетов",
    "Факты окружения",
    "Хэндофф оркестратора (2026-11-14)",
    "Стартовый промпт",
    "Правила продолжения",
)

# The live carriers of the spec's definition: instruction files, not history.
LIVE_FILES = (
    "AGENTS.md",
    "README.md",
    "docs/README.md",
    "docs/plans/README.md",
    "tickets/README.md",
    "docs/ontology.md",
    "docs/ops/README.md",
    "skills/README.md",
)
LIVE_DIRS = ("skills", "docs/reference", "docs/decisions", "scripts")
LIVE_SUFFIXES = (".md", ".py", ".sh", ".toml")
DELIVER = "skills/deliver/SKILL.md"
MENTION = "continue.md"


def _live_files(root: Path) -> list[Path]:
    files = [root / name for name in LIVE_FILES]
    agents = root / ".agents"
    if agents.is_dir():
        files.extend(agents.glob("*.md"))
    for folder in LIVE_DIRS:
        base = root / folder
        if not base.is_dir():
            continue
        files.extend(p for p in base.rglob("*")
                     if p.is_file() and p.suffix in LIVE_SUFFIXES)
    return [p for p in files if p.is_file()]


def _carrier_errors(root: Path) -> list[str]:
    """Every live carrier still naming the deleted file; empty is sound."""
    errors: list[str] = []
    for path in _live_files(root):
        rel = path.relative_to(root).as_posix()
        count = path.read_text("utf-8", errors="replace").count(MENTION)
        if count:
            errors.append(f"live carrier {rel} names the file {count} times")
    return errors


def _facts_rows(text: str) -> list[tuple[str, str, str]]:
    """(section, home, needle) of every non-header inventory row."""
    rows: list[tuple[str, str, str]] = []
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 4 or cells[0] in ("раздел", "---") \
                or set(cells[0]) <= {"-", ":"}:
            continue
        section, _fact, home, needle = cells
        rows.append((section, home.strip("`"), needle.strip("`")))
    return rows


def _facts_errors(root: Path) -> list[str]:
    """Every inventory row whose home cannot show its needle; empty is sound."""
    errors: list[str] = []
    path = root / FACTS
    if not path.is_file():
        return [f"facts inventory missing: {FACTS}"]
    text = path.read_text("utf-8")
    for number, line in enumerate(text.splitlines(), 1):
        if not line.startswith("|") or set(line) <= {"|", "-", ":", " "}:
            continue
        cells = [cell for cell in line.strip().strip("|").split("|")]
        if len(cells) != 4:
            errors.append(f"inventory row {number} is not a four-column row")
    rows = _facts_rows(text)
    sections = [section for section, _home, _needle in rows]
    for section in SECTIONS:
        if section not in sections:
            errors.append(f"inventory misses the {section!r} section")
    for section, home, needle in rows:
        if home in ("git log", "", "—"):
            continue
        carrier = root / home
        if not carrier.is_file():
            errors.append(f"{section}: home {home!r} is not a file")
            continue
        if needle and needle not in carrier.read_text("utf-8"):
            errors.append(f"{section}: needle {needle!r} is not in {home}")
    return errors


INDEX_LINE = re.compile(r"^- \[[^\]]+\]\(([^)]+)\)$")
INDEX_STATUS = re.compile(
    r"(утвержд|завершен|завершён|влит|принят|тикет|закрыт)", re.IGNORECASE)


def _index_errors(text: str) -> list[str]:
    """The plans index is a folder index: one link per plan, no prose."""
    errors: list[str] = []
    lines = text.splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        for index in range(1, len(lines)):
            if lines[index].strip() == "---":
                start = index + 1
                break
    for number, line in enumerate(lines[start:], start + 1):
        if not line.strip():
            continue
        if line.startswith("# "):
            continue
        match = INDEX_LINE.match(line)
        if not match:
            errors.append(f"index line {number} is not one plan link: {line!r}")
            continue
        target = match.group(1)
        if not target.endswith(".md") or "/" in target or target == "README.md":
            errors.append(f"index line {number} links outside the folder: {target!r}")
        if INDEX_STATUS.search(line):
            errors.append(f"index line {number} carries a state word: {line!r}")
    return errors


TRACKER_RULES = (
    "Один файл на тикет",
    "Блокеры первыми",
    "не документы KB",
    "`00-*` — записи гейтов",
)
NEXT_TICKET_RULES = (
    "минимальный `NN`",
    "`NN-*.md`",
    "`Блокеры:`",
    "`00-*` — записи гейтов, не тикеты",
)


def _tracker_errors(text: str, limit: int = 60) -> list[str]:
    """The tracker file carries rules, not a chronicle: budget and pins."""
    errors: list[str] = []
    flat = re.sub(r"\s+", " ", text)
    lines = text.splitlines()
    if len(lines) > limit:
        errors.append(f"tracker budget: {len(lines)} lines, limit {limit}")
    for needle in TRACKER_RULES:
        if needle not in flat:
            errors.append(f"tracker rule missing: {needle!r}")
    if "следующий тикет" not in flat.lower():
        errors.append("tracker rule missing: 'следующий тикет'")
    if re.search(r"\b20\d\d-\d\d-\d\d\b", text):
        errors.append("tracker chronicle: the file carries dates")
    if re.search(r"merge `", text):
        errors.append("tracker chronicle: the file carries merge hashes")
    return errors


def _next_ticket_errors(text: str) -> list[str]:
    flat = re.sub(r"\s+", " ", text)
    return [f"next-ticket rule missing: {needle!r}"
            for needle in NEXT_TICKET_RULES if needle not in flat]


UNIT_STATES = ("open", "done", "cancelled")


def _unit_state_errors(root: Path) -> list[str]:
    """Every plan carries `unit:`; values come from one dictionary."""
    errors: list[str] = []
    for path in sorted((root / "docs/plans").glob("*.md")):
        if path.name == "README.md":
            continue
        text = path.read_text("utf-8")
        if "node_type: plan" not in text:
            continue
        match = re.search(r"^unit:\s*(\S+)\s*$", text, re.MULTILINE)
        if not match:
            errors.append(f"{path.name}: no unit: field")
        elif match.group(1) not in UNIT_STATES:
            errors.append(f"{path.name}: unit: value {match.group(1)!r} is outside "
                          "the dictionary")
    unit_spec = root / "docs/plans/continue-removal.md"
    if unit_spec.is_file():
        # `open` while the unit runs, `done` after closure: both are legal
        # dictionary values, so the guard pins membership, not a moment.
        text = unit_spec.read_text("utf-8")
        if not re.search(r"^unit:\s*(open|done)\s*$", text, re.MULTILINE):
            errors.append("the unit's spec carries no legal unit: value")
    return errors


def test_artifact_is_gone() -> None:
    """spec: docs/plans/continue-removal.md#Г1 — Г1, критерий К2.1:
    пути `docs/ops/continue.md` нет и в индексе git его нет; каталог
    `docs/ops/` остаётся домом типа runbook со своим README."""
    assert not (REPO / STATE).exists(), "the state file is back on disk"
    tracked = subprocess.run(["git", "ls-files", STATE], cwd=REPO,
                             capture_output=True, text=True, check=True)
    assert tracked.stdout.strip() == "", "the state file is still tracked"
    assert (REPO / "docs/ops/README.md").is_file(), "the ops folder index is gone"


def test_facts_inventory_needles() -> None:
    """spec: docs/plans/continue-removal.md#Г1 — Г1, критерий К2.2: у
    каждого из восьми разделов есть строка инвентаря, и каждая строка с
    домом находит свою иглу в названном носителе."""
    assert _facts_errors(REPO) == []


def test_plans_index_shape() -> None:
    """spec: docs/plans/continue-removal.md#Г2 — Г2, критерий К2.3: индекс
    без прозы, статусов и ссылок на тикеты; ссылка — только на план папки."""
    text = (REPO / "docs/plans/README.md").read_text("utf-8")
    assert _index_errors(text) == []


def test_live_carriers_clean() -> None:
    """spec: docs/plans/continue-removal.md#Г7 — Г7, критерий К2.4: ноль
    упоминаний в именованном списке живых носителей, `deliver` включён."""
    assert _carrier_errors(REPO) == []


def _deliver_errors(text: str) -> list[str]:
    """The protocol no longer names the state file at all: the transition
    moved into the engine's package (upgrade-engine Т08)."""
    count = text.count(MENTION)
    if count:
        return [f"deliver: the state file is mentioned {count} times, expected none"]
    return []


def test_deliver_mentions_file_once() -> None:
    """spec: docs/plans/continue-removal.md#Г7 — Г7, критерий К2.5: пин
    упоминания файла в `deliver`. Имя теста историческое (его называет
    критерий); ожидание правлено выводом прозы шага в пакет движка
    (upgrade-engine Т08): ноль упоминаний. На базовом коммите упоминание
    было — проба различает состояния."""
    text = (REPO / DELIVER).read_text("utf-8")
    assert _deliver_errors(text) == []
    base_like = "Установка.\n   Факт rollout пишется только в реестр; continue.md\n" \
                "   целевого проекта deliver не пишет.\n"
    assert _deliver_errors(base_like) != []


def _plugin_errors(root: Path) -> list[str]:
    """The dependent plugin is gone and no live carrier names its id."""
    errors: list[str] = []
    if (root / PLUGIN).exists():
        errors.append("the dependent plugin is back")
    leaked = [path.relative_to(root).as_posix() for path in _live_files(root)
              if "bd6e3948" in path.read_text("utf-8", errors="replace")]
    if leaked:
        errors.append(f"the plugin id is still in live files: {leaked}")
    return errors


def test_plugin_removed(tmp_path: Path) -> None:
    """spec: docs/plans/continue-removal.md#Г12 — Г12, критерий К2.8:
    каталога плагина нет, в индексе git его нет, идентификатора нет в живых
    файлах (evidence закрытых юнитов остаётся историей)."""
    assert _plugin_errors(REPO) == []
    tracked = subprocess.run(["git", "ls-files", PLUGIN], cwd=REPO,
                             capture_output=True, text=True, check=True)
    assert tracked.stdout.strip() == "", "the plugin is still tracked"
    # The open spec names the plugin as its subject (decision 6); the
    # invariant covers live carriers, so the scan skips plans and tickets.
    seeded = tmp_path / "AGENTS.md"
    seeded.write_text("Плагин .dsh-created-plugins/bd6e3948-x удалён.\n", "utf-8")
    assert any("plugin id is still in live files" in error
               for error in _plugin_errors(tmp_path))


def test_tickets_readme_budget() -> None:
    """spec: docs/plans/continue-removal.md#Г3 — Г3, критерий К3.1:
    трекер ≤ 60 строк, летописи закрытых юнитов нет."""
    text = (REPO / "tickets/README.md").read_text("utf-8")
    assert _tracker_errors(text) == []


def test_tracker_rules_pinned() -> None:
    """spec: docs/plans/continue-removal.md#Г3 — Г3, критерий К3.2:
    правила трекера перечислены и запинены — один файл на тикет, блокеры
    первыми, тикеты не KB, `00-*` — записи гейтов."""
    text = (REPO / "tickets/README.md").read_text("utf-8")
    flat = re.sub(r"\s+", " ", text)
    for needle in TRACKER_RULES:
        assert needle in flat, f"tracker rule missing: {needle!r}"


def test_next_ticket_rule() -> None:
    """spec: docs/plans/continue-removal.md#Г3 — Г3, критерий К3.3:
    правило «следующий тикет» разрешимо — `NN-*.md`, `Блокеры:`, `00-*` не
    тикеты."""
    text = (REPO / "tickets/README.md").read_text("utf-8")
    assert _next_ticket_errors(text) == []


def test_unit_state_field() -> None:
    """spec: docs/plans/continue-removal.md#Г3 — Г3, критерий К3.6:
    `unit:` есть у каждого плана, значения из словаря open/done/cancelled;
    у текущего юнита — `open` до закрытия."""
    assert (REPO / "docs/plans/continue-removal.md").is_file()
    assert _unit_state_errors(REPO) == []


def test_guard_can_fail(tmp_path: Path) -> None:
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    each guard rejects its own seeded violation: a mention in a live carrier,
    a facts row with a lost needle, a rewritten index, a chronicle in the
    tracker, a lost next-ticket rule, a plan without `unit:` and the plugin
    identity."""
    # Live carrier: seed a mention into a copy of the tree.
    seeded = tmp_path / "AGENTS.md"
    seeded.write_text("Состояние — docs/ops/continue.md.\n", "utf-8")
    assert any("live carrier AGENTS.md" in error
               for error in _carrier_errors(tmp_path))

    # Deliver: one mention reddens too — the protocol names no state file.
    deliver = tmp_path / DELIVER
    deliver.parent.mkdir(parents=True)
    deliver.write_text("continue.md\n", "utf-8")
    assert any("live carrier skills/deliver/SKILL.md" in error
               for error in _carrier_errors(tmp_path))

    # Facts: a row whose home is missing and one whose needle is lost.
    (tmp_path / "0000.md").write_text(
        "# facts\n| раздел | факт | дом | игла |\n|---|---|---|---|\n"
        "| Где мы | история | `git log` | — |\n"
        "| Факты окружения | путь | `harnesses.md` | `игла` |\n", "utf-8")
    facts = tmp_path / FACTS
    facts.parent.mkdir(parents=True)
    facts.write_text((tmp_path / "0000.md").read_text("utf-8"), "utf-8")
    errors = _facts_errors(tmp_path)
    assert any("home 'harnesses.md' is not a file" in error for error in errors)
    assert any("inventory misses" in error for error in errors)

    # A lost needle reddens its own row.
    carrier = tmp_path / "AGENTS.md"
    carrier.write_text("# OntoShip\n", "utf-8")
    (tmp_path / "0000.md").unlink()
    facts.write_text("# facts\n| раздел | факт | дом | игла |\n|---|---|---|---|\n"
                     "| Где мы | история | `git log` | — |\n"
                     "| Факты окружения | путь | `AGENTS.md` | `## Раскладка` |\n",
                     "utf-8")
    assert any("needle '## Раскладка' is not in AGENTS.md" in error
               for error in _facts_errors(tmp_path))

    # A malformed row is a finding, not a silent skip.
    facts.write_text("# facts\n| раздел | факт | дом | игла |\n|---|---|---|---|\n"
                     "| Где мы | история | `git log` |\n", "utf-8")
    assert any("not a four-column row" in error
               for error in _facts_errors(tmp_path))

    # Index: prose and a state word redden.
    index = "# Планы\n\n- [a.md](a.md)\n- [завершён](b.md)\nпроза\n"
    errors = _index_errors(index)
    assert any("is not one plan link" in error for error in errors)
    assert any("carries a state word" in error for error in errors)

    # Tracker: budget, dates, a lost rule.
    chronicle = "# Тикеты\n\nЮнит закрыт 2026-11-30, merge `abc123`.\n"
    errors = _tracker_errors(chronicle, limit=2)
    assert any("tracker budget" in error for error in errors)
    assert any("carries dates" in error for error in errors)
    assert any("tracker rule missing" in error for error in errors)

    assert _next_ticket_errors("только проза") != []

    # Unit state: a plan without the field and an unknown value.
    plans = tmp_path / "docs/plans"
    plans.mkdir(parents=True)
    (plans / "x.md").write_text("---\nnode_type: plan\n---\n", "utf-8")
    (plans / "y.md").write_text("---\nnode_type: plan\nunit: frozen\n---\n",
                                "utf-8")
    errors = _unit_state_errors(tmp_path)
    assert any("x.md: no unit: field" in error for error in errors)
    assert any("outside the dictionary" in error for error in errors)


# --- unit-worktree 01: status readiness rule synced with closed specs ---

UNIT_CLOSED_SPECS = (
    "ship-isolation.md",
    "orchestrator-role.md",
    "orchestrator-supervision.md",
    "continue-removal.md",
)
UNIT_SPEC_ANCHORS = {
    "ship-isolation.md": (
        "один worktree юнита",
        "`.agents/worktrees/<slug>`",
        "между тикетами каталог worktree и ветка юнита не удаляются",
    ),
    "orchestrator-role.md": (
        "один worktree юнита",
        "`.agents/worktrees/<slug>`",
        "ветка `slug` юнита",
        "`Статус: принят <дата>`",
    ),
    "orchestrator-supervision.md": (
        "worktree юнита",
        "`.agents/packs`",
        "evidence коммитится в ветку юнита",
    ),
    "continue-removal.md": (
        "`Статус: принят <дата>`",
        "`Статус: влит <дата>`",
        "каждый номер из `Блокеры:` имеет строку `Статус: принят <дата>` или "
        "`Статус: влит <дата>`",
    ),
}
UNIT_SPEC_RETIRED = {
    "ship-isolation.md": (
        "изолированный worktree от базового коммита тикета",
        "снос worktree",
        "новый worktree",
    ),
    "orchestrator-role.md": (
        "новый worktree",
        "снос worktree",
        "влитыми блокерами",
        "занятое имя worktree",
        "новый worktree и новая сессия",
    ),
    "orchestrator-supervision.md": (
        "занятым worktree",
        "если evidence не переживает снос worktree",
        "сохранив `.agents/skills`;",
    ),
    "continue-removal.md": (
        "все `Блокеры:` которого влиты",
        "у которого все блокеры (поле `Блокеры:`) влиты",
        "строка `Статус:` — пометка о слиянии",
    ),
}
TRACKER_CARRIERS = ("tickets/README.md", "docs/ops/README.md")
TRACKER_STATUS_ANCHORS = (
    "`Статус: принят <дата>`",
    "`Статус: влит <дата>`",
    "минимальный `NN`",
    "`NN-*.md` (кроме `00-*` и `NN-ui-scenario.md`) без строки `Статус:`",
    "без строки `Статус:`",
    "каждый номер из `Блокеры:` имеет строку `Статус: принят <дата>` или "
    "`Статус: влит <дата>`",
    "автоприёмку исполнения тикета, а не приёмку нарезки оператором",
)
TRACKER_STATUS_RETIRED = (
    "все номера из `Блокеры:` влиты",
    "все `Блокеры:` которого влиты",
    "все `Блокеры:` влиты",
    "строка `Статус: влит <дата>` — след слияния",
)


def _unit_text_flat(text: str) -> str:
    return re.sub(r"\s+", " ", text).lower()


def _frontmatter_field(text: str, key: str) -> str | None:
    """Read a single-line field from the YAML frontmatter only."""
    if not text.startswith("---"):
        return None
    parts = text.split("---", 2)
    if len(parts) != 3:
        return None
    match = re.search(rf"^{re.escape(key)}:\s*(\S+)\s*$", parts[1],
                      re.MULTILINE)
    return match.group(1) if match else None


def _decisions_section(text: str) -> str:
    match = re.search(r"^## Решения\b(.*?)(?=^## |\Z)", text,
                      re.MULTILINE | re.DOTALL)
    return match.group(1) if match else ""


def _closed_unit_spec_errors(text: str, name: str) -> list[str]:
    flat = _unit_text_flat(text)
    errors = [f"{name}: readiness rule lost {anchor!r}"
              for anchor in UNIT_SPEC_ANCHORS[name]
              if _unit_text_flat(anchor) not in flat]
    errors.extend(f"{name}: retired rule {anchor!r} is back"
                  for anchor in UNIT_SPEC_RETIRED[name]
                  if _unit_text_flat(anchor) in flat)
    if _frontmatter_field(text, "unit") != "done":
        errors.append(f"{name}: unit: done is missing")
    if "](unit-worktree.md)" not in _decisions_section(text):
        errors.append(f"{name}: «Решения» has no unit-worktree revision row")
    return errors


def _tracker_status_errors(text: str) -> list[str]:
    flat = _unit_text_flat(text)
    errors = [f"tracker rule lost {anchor!r}"
              for anchor in TRACKER_STATUS_ANCHORS
              if _unit_text_flat(anchor) not in flat]
    errors.extend(f"tracker retired rule {anchor!r} is back"
                  for anchor in TRACKER_STATUS_RETIRED
                  if _unit_text_flat(anchor) in flat)
    return errors


def _tracker_mutated(text: str) -> str:
    pattern = re.escape(
        "`Статус: принят <дата>` или `Статус: влит <дата>`"
    ).replace(r"\ ", r"\s+")
    mutated = re.sub(pattern, "`Статус: влит <дата>`", text, count=1,
                     flags=re.IGNORECASE)
    assert mutated != text, "the mutation must change the tracker rule"
    return mutated


def test_next_ticket_status_rule_sync() -> None:
    """spec: docs/plans/unit-worktree.md#Г9 — четыре закрытые спеки
    переписаны под один worktree юнита и статус готовности, их «Решения»
    ссылаются на unit-worktree, живые индексы трекера несут новый предикат
    блокеров, сторож assertion_diff зелёный.
    """
    for name in UNIT_CLOSED_SPECS:
        text = (REPO / "docs" / "plans" / name).read_text("utf-8")
        assert _closed_unit_spec_errors(text, name) == [], (
            name, _closed_unit_spec_errors(text, name))

    for relative in TRACKER_CARRIERS:
        text = (REPO / relative).read_text("utf-8")
        assert _tracker_status_errors(text) == [], (
            relative, _tracker_status_errors(text))
        mutated = _tracker_mutated(text)
        assert _tracker_status_errors(mutated) != [], relative

    corpus = test_assertion_diff._cleanable_specs(REPO)
    assert corpus, "корпус вычищаемых спек пуст: скан ничего не проверяет"
    violations = {
        slug: test_assertion_diff._chronicle_violations(
            (REPO / "docs" / "plans" / f"{slug}.md").read_text("utf-8"))
        for slug in corpus
    }
    assert {slug: problems for slug, problems in violations.items()
            if problems} == {}
