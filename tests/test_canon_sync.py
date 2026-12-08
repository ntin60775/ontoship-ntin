"""Guard for method sections across KB docs and bundle carriers.

Named carrier sets share the anchor mechanics:

- ``spec-genre`` — the spec genre (the contract zone plus the records zone
  «Решения», no chronicle, decision dates in git): the canon, the method
  mirror, the producing skill, the two ontology copies and the text-style
  page; dry-contract ticket 02 added the canon and the mirror;
- ``quality`` — the quality rule in full: the canon, the testing skill, the
  KB page (docs/reference/testing.md) and the bundle carrier
  (skills/testing/references/quality-rule.md);
- ``panel-rules`` — the panel rules (a base-set role without a config section
  is not launched, an unavailable route stops the pass): the ship skill and
  its bundle carrier (skills/ship/references/review-panel.md);
- ``panel-run`` — the launch ways of the panel: the KB page
  (docs/reference/harnesses.md) and the bundle carrier;
- ``panel-intro`` — the panel's contract preamble and finding scale:
  the KB page (docs/reference/review-roles.md) and the bundle carrier;
- ``ontodoc-run`` — the onto-doc run ways: the KB page
  (docs/reference/harnesses.md) and the bundle carrier
  (skills/onto-doc/references/ontodoc-run.md);
- ``method-phases`` — the canon's three-phase section: the canon and the
  bundle carrier (skills/ship/references/method-phases.md); the anchors carry
  the new flow (projection gate, slicing self-check, auto-acceptance, pack
  gates, standards priority), and the gate-shape test guards the manual gate
  list and forbids the retired flow phrases and the retired team wordings
  (core-team-boundaries ticket 01: the chain description, the team-role
  paragraph and the methodContract check paragraph left the core);
- ``boundaries`` — the canon-only «Границы» section (core-team-boundaries
  ticket 01): the core/team purpose, the three connectors with directions
  and absence behaviour, the team↔stack pin line, functional
  self-sufficiency, the team-pack distinction and the bump rule with the
  load-bearing-norm definition;
- ``dsh-boundaries`` — the DSH anchors of harnesses.md (core-team-boundaries
  ticket 01): the contract reference file and the pointer at the team repo
  as the single full carrier of the chain norms; page-level presence by the
  spec's placement, the section-scoped projection way and the retired
  chain-mechanics absence live in test_kb_flow;
- ``pack-contract`` — the pack contract API v1: the KB project carrier
  (docs/reference/pack-contract.md) and the bundle carrier
  (skills/pack/references/pack-contract.md);
- ``guard`` — the boundary rule (a bundle file is the primary source, the
  project overrides it): the canon and the four referencing skills.

Carriers retell the rules on purpose — bundles install into foreign projects
without docs/ — but the anchor wordings must stay identical in every carrier
of a set: a rephrase in one file without the others is a silent divergence.
Every KB page of a method section names its bundle carrier file with the
phrase «Носитель методной секции в бандле» (bundle-references, «Готово» 3).
Short mentions elsewhere (AGENTS.md, .agents/redpolitika.md) are digests and
are covered by review, not by anchors.

The can-fail probe guards the shared helpers (the comparator and the naming
predicate) on seeded files; the parametrized tests guard the real carriers.

invariant: docs/decisions/ontoship-core.md#одно правило качества — якорные
формулировки правила трёх классов теста и его планки совпадают в каноне,
скилле testing, справочнике testing.md и бандле quality-rule.md
spec: docs/plans/bundle-references.md#Г3 — якорные наборы методных
секций: правила панели, запуск панели, контракты панели, прогон онто-дока,
guard-фраза; KB-страница каждой секции называет файл бандла носителем
spec: docs/plans/critic-consilium.md#Г4 — пункт 4: канон и зеркало
несут дословную фразу консилиума и не возвращают срезы.
spec: docs/plans/canon-section-in-bundles.md#Г1 — набор method-phases:
канон ↔ секция бандла ship, четыре якоря тикета
spec: docs/plans/standards-autoship.md#Г10 — «Готово» 10, 13: новый поток
в каноне и зеркале, форма ручных гейтов; справочник паков — проектный
носитель контракта, якорный паритет с бандлом pack
spec: docs/plans/core-team-boundaries.md#Г1 — «Готово» 1: секция
«Границы» канона, снятые team-формулировки в gate-shape, canon-only набор
«Границ», DSH-набор harnesses (эталон из файла, указатель на team)
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent

QUALITY_CARRIERS = (
    REPO / "docs/decisions/ontoship-core.md",
    REPO / "skills/testing/SKILL.md",
    REPO / "docs/reference/testing.md",
    REPO / "skills/testing/references/quality-rule.md",
)
QUALITY_ANCHORS = (
    "ровно три законные цели",
    "тест без ни одной из трёх целей — сирота",
    "тест-сироту не хранят",
    "вместе с прочитанным артефактом",
    "реальный путь сбоя",
    "red→green",
    "спеки, инварианта, наблюдённого сбоя, литерала или разобранного примера",
)

PANEL_CARRIERS = (
    REPO / "skills/ship/SKILL.md",
    REPO / "skills/ship/references/review-panel.md",
)
# The panel carries a single route rule: the role runs on the route from the
# registry; an unavailable route stops the pass instead of a model fallback.
PANEL_ANCHORS = (
    "без секции в конфиге не запускается",
    "молчаливая подмена не делается",
    "недоступная пара — остановка прохода и вопрос оператору",
    "одна повторная проба, затем остановка прохода",
    "«ревью провёл исполнитель» законным исходом не является",
)

PANEL_RUN_CARRIERS = (
    REPO / "docs/reference/harnesses.md",
    REPO / "skills/ship/references/review-panel.md",
)
PANEL_RUN_ANCHORS = (
    "недоступная пара — остановка прохода и вопрос оператору",
    "«ревью провёл исполнитель» законным исходом не является",
    "одна повторная проба, затем остановка прохода",
    # review-output 01: a capacity refusal of the host pool waits for a slot;
    # the limit is read from the live profile, it is not a role failure.
    "`ACTIVATION_LIMIT_REACHED` — ожидание слота, не отказ роли",
    "лимит из живого профиля",
)

PANEL_INTRO_CARRIERS = (
    REPO / "docs/reference/review-roles.md",
    REPO / "skills/ship/references/review-panel.md",
)
PANEL_INTRO_ANCHORS = (
    "Роли и их модели назначает",
    "Шкала приоритетов находок",
    "приоритет, место и зацепка",
    "P3 — не долг, а триаж",
    # review-output 01: the output contract of the panel — a holistic scope per
    # role and dry structured findings without echoing the input; an empty
    # scope is a named skip, the role does not start.
    "область роли целиком",
    "сухие структурированные находки",
    "без дословного эха",
    "зацепка ≤10 слов",
    "пустая область",
    # review-output 2026-11-26: the finding line shape is explicit — the run-3
    # probe showed a place and a lead without the dash separator; the output
    # template is part of the contract, not a convention.
    "одна строка: `p2 <файл:строка> — зацепка",
    "<принять | принять с находками | вернуть>",
    # dry-contract Г4: the review role's input is its own domain by the
    # review-output contract — not one unified diff with a shared artifact
    # list for every role.
    "у каждой роли своя область",
    "раздел «Область» роли",
    "унифицированного набора «дифф плюс тикет, спека, лог» нет",
)

ONTODOC_CARRIERS = (
    REPO / "docs/reference/harnesses.md",
    REPO / "skills/onto-doc/references/ontodoc-run.md",
)
ONTODOC_ANCHORS = (
    "fan-out `subagent` (spawn, не `subagent_fork`)",
    "`git diff --cached --name-only`",
    "`git add -A`",
)

METHOD_CARRIERS = (
    REPO / "docs/decisions/ontoship-core.md",
    REPO / "skills/ship/references/method-phases.md",
)
# The manual-gate shape (decision 11): plan gate, slicing and final acceptance
# are the only manual gates; the ship command left the list, ticket acceptance
# is automatic on the full green contour. The three literals live once and
# feed both the anchor tuple and the gate-shape test.
MANUAL_GATES = "Гейты ручные: план-гейт, нарезка и финишная приёмка"
GATE_EXCLUSIVITY = "других ручных гейтов нет"
AUTO_ACCEPT = "автоприёмка на полном зелёном контуре"

# team-profiles ticket 14 (decision 23): the triviality filter is the
# authorized override of the «decisions are the operator's work» principle.
# The canon's grilling item and the bundle mirror must carry the same
# wording; the can-fail probe below mutates it in memory.
TRIVIALITY_ANCHORS = (
    "тривиальные обратимые решения при полных требованиях",
    "(имена, тексты, формат, маловлияющий выбор)",
    "принимает агент по рекомендации",
    "называя выбор в отчёте",
    "оператору через ask — содержательные и необратимые решения",
    "критерий тривиальности: обратимость, малое влияние на цель, "
    "отсутствие явного требования оператора",
    "сомнение в тривиальности — решение оператору",
    "тривиальные — по фильтру раундов",
)

# standards-autoship 07 («Готово» 10; решения 8, 10, 11, 13, 16, 17): the
# new flow replaces the retired one in every carrier of the set — projection
# validation before slicing, the slicing self-check, auto-acceptance, the
# pack mechanical gates and the standards priority. The retired anchors
# («Гейты ручные: … команда ship», «вручную, то есть без автоматических
# цепочек») left the tuple with the rule; the gate-shape test below forbids
# their return. core-team-boundaries 01 («Готово» 1, триаж G1/G3): the chain
# description, the team-role paragraph and the methodContract check paragraph
# left the core for the team bundle — their anchors left the tuple with them;
# the bump rule and the load-bearing-norm definition stay in the core as the
# connector norm and moved to the canon-only BOUNDARIES_ANCHORS set.
METHOD_ANCHORS = (
    "Факты — работа агента; решения — работа оператора",
    "Никаких якорей `file:line` — они гниют",
    "`to-tickets` **вызывает агент**",
    "один прогон ревью (панель специалистов параллельно, один отчёт)",
    MANUAL_GATES,
    GATE_EXCLUSIVITY,
    AUTO_ACCEPT,
    "запись гейта проекций",
    "без записи нарезка не идёт",
    "один прогон — консилиум: три члена на разных маршрутах, "
    "председатель сводит, независимость держится входом",
    "механические гейты пака",
    "канон > стандарты проекта > пак команды > пак стека > базовый документ",
    "каждый пункт «Готово» спеки закрыт критерием",
    "P3 — не долг, а триаж",
    "пустой реестр зацепок называет «открытых зацепок нет»",
    # formal-convergence Г1: нарезка замыкается логическим гейтом и
    # валидатором критериев; записи гейтов живут в каталоге юнита.
    "`validate_criteria.py --check`",
    "`00-logic-report.md`",
    "`00-obligations.md`",
    "логическая вычитка `logika`",
    *TRIVIALITY_ANCHORS,
)

# The retired flow phrases must not return into the canon or the mirror. The
# full old gate list and the bare «команда ship» are a deliberate double
# guard: the first names the exact retired wording, the second catches any
# return of the ship command as a manual gate.
RETIRED_FLOW_PHRASES = (
    "смысловые срезы",
    "модель под срез",
    "P3 — в реестр зацепок",
    "исправь P1/P2",
    "автоматических цепочек нет",
    "вручную, то есть без автоматических цепочек",
    "гейты ручные: план-гейт, вопрос нарезки и команда ship",
    "команда ship",
    "критик плана",
    "до первого ship",
    "каждое решение идёт оператору",
)

# core-team-boundaries 01 («Готово» 1, триаж G3): the team wordings removed
# from the canon and the mirror — the chain description, the team-role
# paragraph and the methodContract check paragraph. The norms of vedenie live
# in the chain SKILL.md of the team bundle; the core keeps the connector norm
# in the «Границы» section (BOUNDARIES_ANCHORS). The tuple reddens on the base
# commit, where the wordings are still present.
RETIRED_TEAM_PHRASES = (
    "Цепочку ведёт скилл `chain`",
    "оркестратор в чистой сессии передаёт тикеты",
    "одной продолжаемой сессии-исполнителю",
    "`ship` вызывается моделью",
    "автономная цепочка после принятой нарезки",
    "Роли команды — носитель профиля, не проекта",
    "DSH-пресеты поставляет team-бандл уровня профиля",
    "`init` называет его ссылкой",
    "`methodContract` (версия 2) в манифесте бандла",
    "эталон — релиз метода",
    "проверяет контракт через сервис плагина",
    "останавливается с вопросом при mismatch или отсутствии",
)

# core-team-boundaries 01 («Готово» 1, критерий 1): the canon-only «Границы»
# section. The mirror carries the «Три фазы» section alone, so these anchors
# are required in the canon only; the bump rule and the load-bearing-norm
# definition arrived here from the removed methodContract paragraph (G1).
BOUNDARIES_CARRIERS = (
    REPO / "docs/decisions/ontoship-core.md",
)
BOUNDARIES_ANCHORS = (
    "## Границы",
    "OntoShip core — метод",
    "OntoShip Team — ведение метода",
    "функциональная самодостаточность",
    "ядро доводит тикет до main без team",
    "Самодостаточность = DSH без team/stack-бандлов",
    "примитивы DSH и живой каталог моделей — хост-требование",
    "пак команды (стандарты, проект) ≠ OntoShip Team (ведение, профиль)",
    "пререквизит профиля, не бандл ядра",
    "объявление team→core",
    "method-contract.json",
    "Без team читателя контракта нет",
    "данные двусторонние, владелец формата — ядро",
    "Без team ядро ведёт артефакты само",
    "информационная core→team",
    "Бандла нет — шаг молчит",
    "Пин team↔стек — отдельный уровень",
    "поднимается вместе с релизом метода",
    "вход и выбор исполнителя цепочки",
    "форма записей",
    "READ-канал и стражи бюджета",
)

# core-team-boundaries 01 («Готово» 1, критерий 3, триаж G17): the DSH anchors
# of harnesses.md — the contract reference is the core file, the chain norms
# point at the team repo. Page-level presence by the spec's placement of the
# set; the DSH-block projection way and the retired-mechanics absence are
# guarded section-scoped by test_kb_flow (panel: no duplicate needles there).
DSH_BOUNDARIES_CARRIERS = (
    REPO / "docs/reference/harnesses.md",
)
DSH_BOUNDARIES_ANCHORS = (
    "method-contract.json",
    "ontoship-team",
    "единственный полный носитель норм ведения",
)

# standards-autoship 07 («Готово» 13): the KB pack reference is the project
# carrier of the pack contract; the bundle file stays the primary source.
PACK_CONTRACT_CARRIERS = (
    REPO / "docs/reference/pack-contract.md",
    REPO / "skills/pack/references/pack-contract.md",
)
PACK_CONTRACT_ANCHORS = (
    "конфиги гейтов исполняет ядро в окружении проекта",
    "reviewer-<kontur>-<aspect>",
    "канон > стандарты проекта > пак команды > пак стека > базовый документ",
    "валидатор проверяет схему, не семантику команды",
    "пак — доверенный источник команды",
)

# Operator decision 2026-11-18 (superseded by 2026-11-23): done includes
# commit and push; no remote or no push access is a named gap, never a silent
# skip. Decision 2026-11-23: readiness does not depend on a remote — a local
# commit in the target branch is the readiness act, the remote is a sync
# channel, and a remote that appears later is caught up by the next pass.
READINESS_CARRIERS = (
    REPO / "docs/decisions/ontoship-core.md",
)
READINESS_ANCHORS = (
    "Готовность не зависит от remote",
    "`origin` — канал синхронизации, а не условие готовности",
    "пушит неотправленные коммиты целевой ветки",
    "догон в отчёте",
)

GUARD_CARRIERS = (
    REPO / "docs/decisions/ontoship-core.md",
    REPO / "skills/ship/SKILL.md",
    REPO / "skills/onto-doc/SKILL.md",
    REPO / "skills/testing/SKILL.md",
    REPO / "skills/to-tickets/SKILL.md",
)
GUARD_ANCHORS = (
    "файл бандла — первоисточник",
    "проект переопределяет его документом",
)

# critic-canon Г1: the projection gate gets a first pass that protects the
# project invariants. The clause lives in the canon §«Три фазы», in the
# bundle mirror and, verbatim, in the critic skill; the mechanism (corpus,
# diff, verdict, refusal) lives in the critic skill contract
# (test_skill_critic). Panel P2-4: the skill was a paraphrase — the anchors
# now carry it as a third carrier, so a canon rewording reddens the parity.
CRITIC_SKILL = REPO / "skills/critic/SKILL.md"
INVARIANT_PRIORITY_ANCHORS = (
    "первый проход гейта проекций защищает инварианты проекта",
    "нарушение инварианта — P1 по определению",
    "общий путь «принять риск» не применяется",
    "снятие — решением оператора об изменении инварианта либо правкой спеки",
)
INVARIANT_PRIORITY_CARRIERS = (*METHOD_CARRIERS, CRITIC_SKILL)

# dry-contract ticket 01 («Готово» 1): the spec genre — the contract zone plus
# the records zone «Решения» — is one wording in the producing skill and the
# KB carriers; ticket 02 adds the canon and the method mirror, so the genre
# rule has one text in every carrier that states it.
GENRE_CARRIERS = (
    REPO / "docs/decisions/ontoship-core.md",
    REPO / "skills/ship/references/method-phases.md",
    REPO / "skills/grilling/SKILL.md",
    REPO / "docs/ontology.md",
    REPO / "skills/kb-curate/ontology.md",
    REPO / "docs/reference/text-style.md",
)
GENRE_ANCHORS = (
    "контрактная зона (цель, готово, рамки, ограничения, контекст) + "
    "зона записей «Решения» (номер/решение/кто); хроника не пишется, "
    "даты решений — git",
)

SETS = (
    ("spec-genre", GENRE_CARRIERS, GENRE_ANCHORS),
    ("quality", QUALITY_CARRIERS, QUALITY_ANCHORS),
    ("panel-rules", PANEL_CARRIERS, PANEL_ANCHORS),
    ("panel-run", PANEL_RUN_CARRIERS, PANEL_RUN_ANCHORS),
    ("panel-intro", PANEL_INTRO_CARRIERS, PANEL_INTRO_ANCHORS),
    ("ontodoc-run", ONTODOC_CARRIERS, ONTODOC_ANCHORS),
    ("method-phases", METHOD_CARRIERS, METHOD_ANCHORS),
    ("boundaries", BOUNDARIES_CARRIERS, BOUNDARIES_ANCHORS),
    ("readiness", READINESS_CARRIERS, READINESS_ANCHORS),
    ("dsh-boundaries", DSH_BOUNDARIES_CARRIERS, DSH_BOUNDARIES_ANCHORS),
    ("pack-contract", PACK_CONTRACT_CARRIERS, PACK_CONTRACT_ANCHORS),
    ("guard", GUARD_CARRIERS, GUARD_ANCHORS),
)

# The KB page of each method section names its bundle carrier file with the
# phrase (spec: docs/plans/bundle-references.md#Г3).
KB_NAMED_CARRIERS = (
    (REPO / "docs/reference/testing.md",
     "skills/testing/references/quality-rule.md"),
    (REPO / "docs/reference/harnesses.md",
     "skills/ship/references/review-panel.md"),
    (REPO / "docs/reference/harnesses.md",
     "skills/onto-doc/references/ontodoc-run.md"),
    (REPO / "docs/reference/review-roles.md",
     "skills/ship/references/review-panel.md"),
    (REPO / "docs/reference/pack-contract.md",
     "skills/pack/references/pack-contract.md"),
)
NAMING_PHRASE = "Носитель методной секции в бандле"


def _flat(text: str) -> str:
    """Collapse wrapping, spacing, emphasis and arrow spacing: phrasing is compared."""
    no_emphasis = text.replace("*", "")
    tight_arrow = re.sub(r"\s*→\s*", "→", no_emphasis)
    return re.sub(r"\s+", " ", tight_arrow).lower()


def _carrier_name(carrier: Path) -> str:
    try:
        return carrier.relative_to(REPO).as_posix()
    except ValueError:
        return carrier.as_posix()


ALL_CARRIERS = tuple(sorted({carrier for _name, carriers, _anchors in SETS
                             for carrier in carriers}, key=_carrier_name))

ANCHOR_CASES = tuple((name, anchor, carriers)
                     for name, carriers, anchors in SETS
                     for anchor in anchors)
ANCHOR_IDS = [f"{name}:{anchor[:20]}" for name, anchor, _ in ANCHOR_CASES]


def _missing_carriers(anchor: str, carriers: tuple[Path, ...]) -> list[str]:
    """Names of the carriers the anchor wording is absent from."""
    needle = _flat(anchor)
    return [_carrier_name(carrier) for carrier in carriers
            if needle not in _flat(carrier.read_text(encoding="utf-8"))]


def _page_names_carrier(page: Path, carrier: str) -> bool:
    """The KB page names the bundle carrier file with the naming phrase."""
    text = _flat(page.read_text(encoding="utf-8"))
    return NAMING_PHRASE.lower() in text and carrier in text


def _gate_shape_errors(text: str) -> list[str]:
    """Violated manual-gate shape of one method carrier; empty is sound."""
    flat = _flat(text)
    errors = [f"gate shape lost {phrase!r}"
              for phrase in (MANUAL_GATES, GATE_EXCLUSIVITY, AUTO_ACCEPT)
              if _flat(phrase) not in flat]
    errors.extend(f"retired flow phrase {phrase!r} is back"
                  for phrase in RETIRED_FLOW_PHRASES if _flat(phrase) in flat)
    errors.extend(f"retired team phrase {phrase!r} is back"
                  for phrase in RETIRED_TEAM_PHRASES if _flat(phrase) in flat)
    return errors


def _triviality_errors(text: str) -> list[str]:
    """Violated triviality-override wording of one method carrier."""
    flat = _flat(text)
    return [f"triviality rule lost {anchor!r}"
            for anchor in TRIVIALITY_ANCHORS if _flat(anchor) not in flat]


def _mutate(text: str, old: str, new: str, count: int = 1) -> str:
    """Replace a phrase tolerating the 80-column wrap; the text must change.

    count=1 mutates one occurrence (a single anchor); count=0 mutates every
    occurrence — a needle repeated in the carrier must leave all of them."""
    pattern = re.escape(old).replace(r"\ ", r"\s+")
    mutated = re.sub(pattern, new, text, count=count, flags=re.IGNORECASE)
    assert mutated != text, f"the mutation must change the text: {old!r}"
    return mutated


@pytest.mark.parametrize("carrier", ALL_CARRIERS,
                         ids=_carrier_name)
def test_carrier_exists(carrier: Path) -> None:
    assert carrier.is_file(), f"carrier missing: {_carrier_name(carrier)}"


@pytest.mark.parametrize("set_name,anchor,carriers", ANCHOR_CASES, ids=ANCHOR_IDS)
def test_anchor_in_every_carrier(set_name: str, anchor: str,
                                 carriers: tuple[Path, ...]) -> None:
    missing = _missing_carriers(anchor, carriers)
    if len(missing) == len(carriers):
        raise AssertionError(
            f"anchor «{anchor}» of the {set_name} set is missing from every "
            "carrier — if the rule was deliberately reworded, update the "
            "anchor tuples (QUALITY_ANCHORS / PANEL_ANCHORS / PANEL_RUN_"
            "ANCHORS / PANEL_INTRO_ANCHORS / ONTODOC_ANCHORS / METHOD_"
            "ANCHORS / BOUNDARIES_ANCHORS / DSH_BOUNDARIES_ANCHORS / "
            "PACK_CONTRACT_ANCHORS / GUARD_ANCHORS / GENRE_ANCHORS) "
            "in this test"
        )
    assert not missing, (
        f"anchor «{anchor}» of the {set_name} set missing from: "
        f"{', '.join(missing)} — reword one carrier without the others; "
        "edit all carriers or none"
    )


CANON_AND_MIRROR = (
    REPO / "docs/decisions/ontoship-core.md",
    REPO / "skills/ship/references/method-phases.md",
)


def test_canon_genre_and_mirror_parity() -> None:
    """spec: docs/plans/dry-contract.md#Г1 — Г1, критерий К2.1: канон
    описывает жанр спеки (контрактная зона + зона записей «Решения», хроника
    не пишется, даты решений — git), зеркало method-phases несёт ту же
    формулировку; на базе молчат оба, паритет красный."""
    assert _missing_carriers(GENRE_ANCHORS[0], CANON_AND_MIRROR) == [], (
        "the canon and the method mirror must carry the spec genre wording"
    )


def test_canon_genre_and_mirror_parity_can_fail(tmp_path: Path) -> None:
    """spec: docs/plans/dry-contract.md#Г1 — Г1, критерий К2.1: проба
    паритета жанра — потеря формулировки в каноне или отдельно в зеркале
    краснит компаратор; на базе формулировки нет, поэтому проба красна и
    там (посев не находит фразу), — это критерий нового поведения, не
    инвариант."""
    for carrier in CANON_AND_MIRROR:
        mutated = _mutate(carrier.read_text(encoding="utf-8"),
                          "хроника не пишется", "хроника пишется")
        seed = tmp_path / carrier.name
        seed.write_text(mutated, "utf-8")
        assert _missing_carriers(GENRE_ANCHORS[0], (seed, carrier)) == [
            seed.as_posix()], f"the probe must redden only {seed.name}"


@pytest.mark.parametrize("page,carrier", KB_NAMED_CARRIERS,
                         ids=[f"{page.name}->{carrier.rsplit('/', 1)[-1]}"
                              for page, carrier in KB_NAMED_CARRIERS])
def test_kb_page_names_its_bundle_carrier(page: Path, carrier: str) -> None:
    """spec: docs/plans/bundle-references.md#Г3 — the KB page of a method
    section names its bundle carrier file with the naming phrase."""
    assert _page_names_carrier(page, carrier), (
        f"{_carrier_name(page)} must name the bundle carrier {carrier} "
        f"with the phrase «{NAMING_PHRASE}»"
    )


@pytest.mark.parametrize("carrier", METHOD_CARRIERS, ids=_carrier_name)
def test_manual_gates_shape(carrier: Path) -> None:
    """spec: docs/plans/standards-autoship.md#Г10 — «Готово» 10, решение 11:
    план-гейт, нарезка и финишная приёмка — единственные ручные гейты; команда
    ship из перечня ручных гейтов ушла, автоприёмка тикета названа; снятый
    поток (критик после нарезки, «автоматических цепочек нет») не
    возвращается.
    spec: docs/plans/core-team-boundaries.md#Г1 — «Готово» 1, критерий 2:
    снятые team-формулировки (chain-описание, абзац ролей команды, абзац
    methodContract) не возвращаются в канон и зеркало."""
    errors = _gate_shape_errors(carrier.read_text(encoding="utf-8"))
    assert errors == [], f"{_carrier_name(carrier)}: {errors}"


def test_gate_shape_can_fail() -> None:
    """invariant: docs/decisions/ontoship-core.md#три фазы — the gate-shape
    check reddens on a returned ship command in the manual list, a lost final
    acceptance, a lost exclusivity clause, a lost auto-acceptance and a
    resurrected retired phrase; probes mutate the canon text in memory."""
    canon = METHOD_CARRIERS[0].read_text(encoding="utf-8")
    assert _gate_shape_errors(canon) == []

    returned = canon.replace(
        MANUAL_GATES,
        "Гейты ручные: план-гейт, нарезка, финишная приёмка и команда ship", 1)
    assert returned != canon, "the mutation must change the gate list"
    assert any("команда ship" in error
               for error in _gate_shape_errors(returned))

    no_final = canon.replace("и финишная приёмка", "и приёмка тикета", 1)
    assert no_final != canon
    assert any("gate shape lost" in error and "финишная приёмка" in error
               for error in _gate_shape_errors(no_final))

    no_exclusive = canon.replace(GATE_EXCLUSIVITY,
                                 "прочие гейты автоматичны", 1)
    assert no_exclusive != canon
    assert any(GATE_EXCLUSIVITY in error
               for error in _gate_shape_errors(no_exclusive))

    no_auto = canon.replace(AUTO_ACCEPT, "приёмка тикета оператором", 1)
    assert no_auto != canon
    assert any(AUTO_ACCEPT in error for error in _gate_shape_errors(no_auto))

    resurrected = canon + "\n\nАвтоматических цепочек нет.\n"
    assert any("автоматических цепочек нет" in error
               for error in _gate_shape_errors(resurrected))

    absolute_back = canon + "\n\nКаждое решение идёт оператору.\n"
    assert any("каждое решение идёт оператору" in error
               for error in _gate_shape_errors(absolute_back))

    # core-team-boundaries 01: a returned team wording reddens the gate shape.
    chain_back = canon + "\n\nЦепочку ведёт скилл `chain`.\n"
    assert any("retired team phrase" in error and "Цепочку ведёт скилл" in error
               for error in _gate_shape_errors(chain_back))
    roles_back = canon + "\n\nРоли команды — носитель профиля, не проекта.\n"
    assert any("Роли команды" in error
               for error in _gate_shape_errors(roles_back))
    contract_back = canon + "\n\n`methodContract` (версия 2) в манифесте бандла.\n"
    assert any("methodContract" in error
               for error in _gate_shape_errors(contract_back))

    # critic-consilium: the retired slice wording must not return.
    slices_back = canon + "\n\nСмысловые срезы на flash-пуле.\n"
    assert any("retired flow phrase" in error and "смысловые срезы" in error
               for error in _gate_shape_errors(slices_back))
    model_back = canon + "\n\nМодель под срез выбирает основная сессия.\n"
    assert any("retired flow phrase" in error and "модель под срез" in error
               for error in _gate_shape_errors(model_back))


def test_boundaries_anchors_can_fail() -> None:
    """invariant: docs/decisions/ontoship-core.md#границы — the canon-only
    boundaries check reddens when the canon loses a connector direction, the
    self-sufficiency definition, the reference file or the bump rule; probes
    mutate the canon text in memory.
    spec: docs/plans/core-team-boundaries.md#Г1 — «Готово» 1, критерий 5:
    набор «Границ» умеет падать."""
    canon = BOUNDARIES_CARRIERS[0].read_text(encoding="utf-8")
    flat = _flat(canon)
    assert all(_flat(anchor) in flat for anchor in BOUNDARIES_ANCHORS)
    for old, new in (
        ("объявление team→core", "объявление без направления"),
        ("ядро доводит тикет до main без team", "ядро работает вместе с team"),
        ("method-contract.json", "литерал в скилле"),
        ("поднимается вместе с релизом метода", "поднимается по вкусу агента"),
        ("Пин team↔стек — отдельный уровень", "Пин team↔стек — часть канона"),
        ("Без team читателя контракта нет", "Без team контракт проверяется"),
        ("Бандла нет — шаг молчит", "Бандла нет — шаг пишет ссылку"),
        ("примитивы DSH и живой каталог моделей — хост-требование",
         "примитивы DSH — зависимость от team"),
        ("## Границы", "## Пределы"),
    ):
        mutated = _mutate(canon, old, new)
        lost = [anchor for anchor in BOUNDARIES_ANCHORS
                if _flat(anchor) not in _flat(mutated)]
        assert lost, (old, new)


def test_dsh_boundaries_anchors_can_fail() -> None:
    """invariant: docs/reference/harnesses.md#цепочка и проекции по харнессам —
    the DSH anchors redden when harnesses loses the reference file or the team
    pointer; probes mutate the page text in memory.
    spec: docs/plans/core-team-boundaries.md#Г1 — «Готово» 1, критерий 3:
    DSH-набор якорей умеет падать."""
    page = DSH_BOUNDARIES_CARRIERS[0].read_text(encoding="utf-8")
    flat = _flat(page)
    assert all(_flat(needle) in flat for needle in DSH_BOUNDARIES_ANCHORS)
    for old, new in (
        ("method-contract.json", "релиз метода"),
        ("ontoship-team", "неизвестный репозиторий"),
        ("единственный полный носитель норм ведения", "один из носителей"),
    ):
        mutated = _mutate(page, old, new, count=0)
        lost = [needle for needle in DSH_BOUNDARIES_ANCHORS
                if _flat(needle) not in _flat(mutated)]
        assert lost, (old, new)


@pytest.mark.parametrize("carrier", METHOD_CARRIERS, ids=_carrier_name)
def test_triviality_override_in_canon_and_mirror(carrier: Path) -> None:
    """spec: docs/decisions/ontoship-core.md#три фазы — решение 23 (team-profiles 14;
    спека перенесена в ontoship-team, носитель нормы — канон):
    тривиальные обратимые решения при полных требованиях принимает агент;
    канон несёт дословную оговорку к принципу «решения — работа оператора»,
    зеркало бандла — ту же формулировку (паритет)."""
    errors = _triviality_errors(carrier.read_text(encoding="utf-8"))
    assert errors == [], errors


def test_triviality_override_can_fail() -> None:
    """invariant: docs/decisions/ontoship-core.md#три фазы — проверка оговорки
    краснеет на потере названного выбора, критерия тривиальности и ограждения
    «сомнение — оператору»; пробы мутируют текст канона в памяти."""
    canon = METHOD_CARRIERS[0].read_text(encoding="utf-8")
    assert _triviality_errors(canon) == []
    for old, new in (
        ("принимает агент по рекомендации", "принимает агент молча"),
        ("(имена, тексты, формат, маловлияющий выбор)", ""),
        ("тривиальные — по фильтру раундов", "тривиальные — по вкусу агента"),
        ("отсутствие явного требования оператора", "удобство агента"),
    ):
        mutated = _mutate(canon, old, new)
        assert _triviality_errors(mutated), (old, _triviality_errors(mutated))
    mirror = METHOD_CARRIERS[1].read_text(encoding="utf-8")
    assert _triviality_errors(mirror) == []
    mutated_mirror = _mutate(mirror, "называя выбор в отчёте", "не называя выбор")
    assert _triviality_errors(mutated_mirror), _triviality_errors(mutated_mirror)


def test_parity_mutations_can_fail(tmp_path: Path) -> None:
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    the shared helpers redden: the comparator names one carrier without the
    others (the KB page without the bundle, the bundle without the KB page,
    both directions of the panel pair), and the naming predicate drops a page
    that loses the mention or the phrase. Probes run on seeded carrier files,
    so a real divergence reddens only the parity tests, not this probe."""
    def seed(name: str, text: str) -> Path:
        path = tmp_path / name
        path.write_text(text, "utf-8")
        return path

    plank = "Планка target-теста:\n**Red→green.**\nТест падает на дереве с багом."

    # The KB page reworded without the bundle carrier (quality set). Both
    # spellings of the anchor — «**Red→green.**» in the планка and the
    # lowercase one in the метрики — must leave the text.
    kb = seed("kb.md", plank + "\n\nМетрики считают red→green тесты.")
    mutated_text = kb.read_text("utf-8").replace("Red→green", "цветовая проба") \
                                        .replace("red→green", "цветовая проба")
    assert mutated_text != kb.read_text("utf-8"), \
        "the mutation must remove the anchor"
    kb.write_text(mutated_text, "utf-8")
    bundle = seed("bundle.md", plank)
    missing = _missing_carriers("red→green", (kb, bundle))
    assert missing == [kb.as_posix()], missing

    # The bundle carrier reworded without the KB page (fresh pair: the KB
    # page above already lost the anchor to its own probe).
    kb = seed("kb2.md", plank)
    bundle = seed("bundle2.md", plank)
    mutated_text = bundle.read_text("utf-8").replace("Red→green",
                                                     "цветовая проба")
    assert mutated_text != bundle.read_text("utf-8"), \
        "the mutation must remove the anchor"
    bundle.write_text(mutated_text, "utf-8")
    missing = _missing_carriers("red→green", (kb, bundle))
    assert missing == [bundle.as_posix()], missing

    # The ship skill reworded without its bundle carrier (panel-rules pair).
    panel_rule = ("Роль без секции в конфиге не запускается —\nмолчаливая "
                  "подмена не делается.")
    ship = seed("ship.md", panel_rule)
    panel = seed("panel.md", panel_rule)
    mutated_text = ship.read_text("utf-8").replace(
        "молчаливая подмена не делается", "молчаливая подмена исключена")
    assert mutated_text != ship.read_text("utf-8"), \
        "the mutation must remove the anchor"
    ship.write_text(mutated_text, "utf-8")
    missing = _missing_carriers("молчаливая подмена не делается",
                                (ship, panel))
    assert missing == [ship.as_posix()], missing

    # The bundle carrier reworded without the ship skill (panel-rules pair):
    # the route-stop anchor arrives wrapped, the flat comparator still holds
    # it until the exact wrapped fragment is reworded.
    ship = seed("ship2.md",
                "Недоступная пара — остановка\nпрохода и вопрос оператору.")
    panel = seed("panel2.md",
                 "Недоступная пара — остановка\nпрохода и вопрос оператору; "
                 "одна повторная проба, затем остановка.")
    mutated_text = panel.read_text("utf-8").replace(
        "остановка\nпрохода и вопрос оператору",
        "остановка\nпрогона и вопрос оператору")
    assert mutated_text != panel.read_text("utf-8"), \
        "the mutation must remove the anchor"
    panel.write_text(mutated_text, "utf-8")
    missing = _missing_carriers("остановка прохода и вопрос оператору",
                                (ship, panel))
    assert missing == [panel.as_posix()], missing

    # The canon/mirror pair on a surviving anchor: the canon keeps the
    # standards priority while the bundle section loses it alone — the
    # comparator names the mirror. (The former team-profiles 04 seed carried
    # the role/contract wordings; core-team-boundaries 01 removed them from
    # the core, so the probe seeds a current anchor instead.)
    priority = "канон > стандарты проекта > пак команды > пак стека > базовый документ"
    canon = seed("canon-priority.md", f"Приоритет норм: {priority}.")
    mirror = seed("mirror-priority.md", f"Приоритет норм: {priority}.")
    mutated_text = mirror.read_text("utf-8").replace(priority, "порядок не важен")
    assert mutated_text != mirror.read_text("utf-8"), \
        "the mutation must remove the anchor"
    mirror.write_text(mutated_text, "utf-8")
    missing = _missing_carriers(priority, (canon, mirror))
    assert missing == [mirror.as_posix()], missing

    # The method-phases pair: an anchor dropped from the bundle section
    # alone reddens while the canon still holds it. The seed carries the
    # new-flow gate wording (standards-autoship 07).
    canon = seed("canon-phases.md",
                 "Гейты ручные: план-гейт, нарезка и финишная приёмка.")
    section = seed("method-phases.md",
                   "Гейты ручные: план-гейт, нарезка и финишная приёмка.")
    mutated_text = section.read_text("utf-8").replace(
        "финишная приёмка", "приёмка тикета")
    assert mutated_text != section.read_text("utf-8"), \
        "the mutation must remove the anchor"
    section.write_text(mutated_text, "utf-8")
    missing = _missing_carriers(
        "Гейты ручные: план-гейт, нарезка и финишная приёмка",
        (canon, section))
    assert missing == [section.as_posix()], missing

    # The naming predicate: a page that drops the carrier mention or the
    # phrase stops naming its bundle carrier — the same predicate the
    # parametrized test asserts.
    page = seed("page.md",
                f"{NAMING_PHRASE}: skills/testing/references/quality-rule.md.")
    assert _page_names_carrier(page, "skills/testing/references/quality-rule.md")
    page.write_text(page.read_text("utf-8").replace(
        "skills/testing/references/quality-rule.md", ""), "utf-8")
    assert not _page_names_carrier(
        page, "skills/testing/references/quality-rule.md")
    page = seed("page2.md", "skills/testing/references/quality-rule.md.")
    assert not _page_names_carrier(
        page, "skills/testing/references/quality-rule.md")


def test_gate_anchors_in_canon_and_mirror() -> None:
    """spec: docs/plans/formal-convergence.md#Г1 — Г1: канон и зеркало
    несут логический гейт, валидатор критериев и пререквизит `logika`."""
    for anchor in ("`validate_criteria.py --check`", "`00-logic-report.md`",
                   "`00-obligations.md`", "логическая вычитка `logika`"):
        assert _missing_carriers(anchor, METHOD_CARRIERS) == [], anchor
    assert _missing_carriers("пререквизит профиля, не бандл ядра",
                             BOUNDARIES_CARRIERS) == []


def test_critic_invariant_priority_clause() -> None:
    """spec: docs/plans/critic-canon.md#Г1 — Г1: канон §«Три фазы» несёт
    клаузу приоритета первого прохода (инварианты проекта защищаются,
    нарушение — P1 по определению, «принять риск» не применяется, снятие —
    решением оператора об изменении инварианта либо правкой спеки), зеркало
    бандла ship и скилл critic — ту же формулировку дословно (паритет
    носителей, ревью-панель P2-4). Якоря красны на базовом коммите по
    отсутствию клаузы."""
    canon = METHOD_CARRIERS[0].read_text(encoding="utf-8")
    assert "## Три фазы" in canon, "the canon lost the phases section"
    section = _flat(canon.split("## Три фазы", 1)[1].split("\n## ", 1)[0])
    for anchor in INVARIANT_PRIORITY_ANCHORS:
        assert _flat(anchor) in section, (
            f"the canon §«Три фазы» lost {anchor!r}")
        assert _missing_carriers(anchor, INVARIANT_PRIORITY_CARRIERS) == [], (
            f"a carrier lost {anchor!r}")


def test_critic_invariant_priority_clause_can_fail() -> None:
    """invariant: docs/decisions/ontoship-core.md#три фазы — the clause check
    reddens when the clause is reworded in the canon: the first pass stops
    protecting invariants, the violation stops being P1, the risk path comes
    back or the removal form is lost; probes mutate the canon text in
    memory."""
    canon = METHOD_CARRIERS[0].read_text(encoding="utf-8")
    for old, new in (
        ("первый проход гейта проекций защищает инварианты проекта",
         "первый проход гейта проекций проверяет качество спеки"),
        ("нарушение инварианта — P1 по определению",
         "нарушение инварианта — P2 по умолчанию"),
        ("общий путь «принять риск» не применяется",
         "общий путь «принять риск» применяется"),
        ("снятие — решением оператора об изменении инварианта либо "
         "правкой спеки",
         "снятие — решением агента"),
    ):
        mutated = _mutate(canon, old, new)
        lost = [anchor for anchor in INVARIANT_PRIORITY_ANCHORS
                if _flat(anchor) not in _flat(mutated)]
        assert lost, (old, new)

    # Panel P2-4: the skill is a carrier of the same clause — a paraphrase
    # there reddens the parity instead of drifting silently.
    critic = CRITIC_SKILL.read_text(encoding="utf-8")
    for anchor in INVARIANT_PRIORITY_ANCHORS:
        assert _flat(anchor) in _flat(critic), anchor
    drifted = _mutate(critic, "нарушение инварианта — P1 по определению",
                      "нарушение инварианта — P2 по умолчанию")
    assert _flat("нарушение инварианта — P1 по определению") not in _flat(drifted)
