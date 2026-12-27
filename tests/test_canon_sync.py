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
  list and forbids the retired flow phrases;
- ``boundaries`` — the canon-only «Границы» section: the core method,
  functional self-sufficiency on DSH plus host requirements (DSH
  primitives, the live model catalog) and the `logika` prerequisite as a
  profile prerequisite, not a core bundle;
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
spec: docs/plans/post-merge-review.md#Г3 — канон и зеркало методов несут
согласованный порядок: автоприёмка до слияния, шаг после слияния до
статуса, сброс целевой ветки к `base` с защитой от чужих коммитов
invariant: docs/decisions/ontoship-core.md#границы — самодостаточность
ядра на DSH и хост-требованиях, пререквизит `logika`; canon-only набор
«Границ»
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
    "без маршрута в активной раскладке — остановка прохода и вопрос оператору",
    "без пропуска и подмены",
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
    # issue 23: the dry aggregate stays internal; the operator gets a message
    # by the single operator-text rule in the root AGENTS.md.
    "агрегат остаётся внутренним",
    "Текст оператору — по правилу из AGENTS.md.",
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
    # panel-routes 2026-12-15: the run roster names the route and effort of
    # every role that started; the panel report and the ticket file carry it,
    # otherwise runs cannot be compared on history.
    "Строка прогона называет маршрут и уровень каждой стартовавшей",
    "пишется в файл тикета как `Панель: …`",
)

ONTODOC_CARRIERS = (
    REPO / "docs/reference/harnesses.md",
    REPO / "skills/onto-doc/references/ontodoc-run.md",
)
ONTODOC_ANCHORS = (
    "fan-out `spawn_role` (spawn, не `subagent_fork`)",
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
MANUAL_GATES = ("Гейты ручные: план-гейт, нарезка, подтверждение ревью и финишная приёмка")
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
# their return. The chain description, the team-role paragraph and the
# methodContract check left the core; the canon-only «Границы» section now
# carries the self-sufficiency norm alone (BOUNDARIES_ANCHORS).
METHOD_ANCHORS = (
    "Факты — работа агента; решения — работа оператора",
    # operator-text Г2: один полный текст в корневом AGENTS.md, канон и
    # зеркало несут только строку-указатель; паритет держит тот же набор
    # METHOD_ANCHORS.
    "Текст оператору — по правилу из AGENTS.md.",
    "Никаких якорей `file:line` — они гниют",
    "`to-tickets` **вызывает агент**",
    "один прогон ревью (панель специалистов параллельно, один отчёт)",
    MANUAL_GATES,
    GATE_EXCLUSIVITY,
    AUTO_ACCEPT,
    "запись гейта проекций",
    "без записи нарезка не идёт",
    "один прогон — консилиум: каждая проекция на своём маршруте, "
    "председатель сводит, независимость держится входом",
    "механические гейты пака",
    "канон > стандарты проекта > пак команды > пак стека > базовый документ",
    "Язык и форма — по УТР; остальная цепочка приоритетов норм сохраняется.",
    "каждый пункт «Критерии готовности» спеки закрыт критерием",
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

# unit-worktree ticket 02 (Г3, Г4, Г6): the canon and the method mirror
# carry the unit merge/post-merge order, the rollback guard, the unit
# refinement limit and the report rule with one wording. The ship and
# orchestrator contract tests read the same carriers.
POST_MERGE_ANCHORS = (
    "автоприёмка идёт до слияния; целевая ветка не меняется до автоприёмки",
    "слияние идёт без принудительного merge-коммита",
    "работает в основном checkout",
    "команда шага идёт с рабочим каталогом основного checkout",
    "нет чистого основного checkout — остановка и вопрос оператору",
    "шаг после слияния объявлен только гейтом `stage: post-merge` "
    "хотя бы одного установленного пака",
    "без объявления шага после слияния фаза не исполняется",
    "любое объявление `stage: post-merge` включает шаг",
    "гейты фазы идут по всем установленным пакам последовательно",
    "пак без гейтов вообще — именованный пробел",
    "`base` шага юнита — коммит `main` из ссылки "
    "`refs/ontoship/review/<unit>/merge-base`",
    "шаг после слияния исполняется до записи `статус: влит`, до "
    "синхронизации; worktree и ветка юнита остаются",
    "зелёный шаг разрешает статус и синхронизацию",
    "красный шаг возвращает `main` сбросом к значению `merge-base` "
    "текущей попытки",
    "перед сбросом проход сверяет последний коммит `main`",
    "коммит должен совпадать с зафиксированным результатом слияния "
    "этой попытки",
    "проход проверяет `merge-base` предком и пустой вывод "
    "`git status --porcelain`",
    "проверка идёт в основном checkout",
    "расхождение или грязь — остановка и вопрос оператору; "
    "чужие коммиты не удаляются",
    "после прерывания между слиянием и записью статуса следующий проход "
    "видит `merge-tip` предком `main`",
    "останавливается с вопросом, без повторного слияния",
    "worktree и ветка юнита остаются: сброс не сносит их",
    "на `pre-merge` гейт получает `ontoship_unit` = `slug` юнита и "
    "`ontoship_ticket` = номер `nn` текущего тикета",
    "на шаге `post-merge` юнита `ontoship_unit` = `slug` юнита",
    "`ontoship_ticket` = пустую строку `\"\"` как признак шага уровня юнита",
    "`ontoship_review_base` берётся из ссылки `merge-base` текущей попытки",
    "`ontoship_review_tip` берётся из ссылки `merge-tip` текущей попытки",
    "красный шаг после слияния — красный гейт и отдельный раунд доработки "
    "юнита",
    "раунд идёт новой сессией воркера в ветку юнита без снятия строк "
    "статуса готовности тикетов",
    "раунд доработки юнита не расходует счётчик трёх доработок на тикет",
    "раундов доработки юнита — не больше трёх за один запуск оркестратора",
    "`main` на `merge-base`",
    "ветка и worktree юнита с коммитами и строками статуса готовности "
    "сохранены",
    "`unit:` остаётся `open`",
    "ручной `ship` без воркера останавливается и задаёт вопрос оператору",
    "ссылки обзора при красном шаге остаются",
    "неподтверждённое завершение процесса шага и изменившаяся целевая "
    "ветка останавливают проход без сброса и задают вопрос оператору",
    "отчёт и файл тикета называют имена шагов, код выхода, причину "
    "красного шага",
    "цикл юнита закрыт только после общего слияния, зелёного шага, "
    "записи статусов и синхронизации или названного sync-пробела",
)
METHOD_ANCHORS += POST_MERGE_ANCHORS

# unit-worktree ticket 02 (Г3, Г4, Г6): ticket review refs, the unit merge
# refs, the single unit review question, the answer «нет» branch and the
# closure order live in four carriers with one wording.
REVIEW_REF_ANCHORS = (
    "ссылки обзора создаются для каждого тикета независимо от объявления проекта",
    "refs/ontoship/review/<unit>/<ticket>/base",
    "refs/ontoship/review/<unit>/<ticket>/tip",
    "`base` — коммит ветки юнита на старте этого тикета",
    "`tip` — коммит приёмки этого тикета",
    "слияние отдельного тикета в `main` снято",
    "после приёмки тикета строка статуса готовности "
    "(литерал `статус: принят <дата>`) коммитится в файл тикета "
    "в ветку юнита",
    "ссылки локальные и в удалённый репозиторий не отправляются",
    "обзор идёт в том же клоне",
    "отчёт и файл тикета называют диапазон `git diff <base>..<tip>`",
    "проект называет путь артефакта в выводе шага",
    "ядро переносит путь в отчёт",
    "отсутствие проектного артефакта обзора — пробел отчёта",
    "перед каждым общим слиянием юнита проход записывает две ссылки",
    "`refs/ontoship/review/<unit>/merge-base` указывает на последний коммит "
    "`main`",
    "`refs/ontoship/review/<unit>/merge-tip` указывает на вершину ветки "
    "юнита",
    "повторное общее слияние после доработки перезаписывает обе ссылки",
    "порядок завершения юнита: общее слияние юнита → шаг `post-merge` → "
    "статусы влития → синхронизация",
    "статусы влития — ровно одна строка `статус: влит <дата>` без хэша",
    "затем идёт синхронизация с `origin` или запись sync-пробела",
    "вопрос «вливать юнит?» задаётся один раз перед общим слиянием юнита",
    "флаг `review_before_merge: true` действует в любом установленном паке",
    "флаг действует в любом режиме ведения тикетов",
    "слияние идёт только после ответа «да»",
    "ответ «нет» останавливает проход без счётчика и сохраняет коммиты "
    "и строки статуса готовности",
    "доработка после «нет» идёт только по явной команде оператора",
    "оператор называет номер тикета",
    "проход снимает строку статуса этого тикета отдельным коммитом в "
    "ветку юнита",
    "затем идёт обычная петля с новой сессией воркера и приёмкой",
    "после неё проход снова доходит до рубежа общего слияния юнита",
    "режим после отказа ревью с новой сессией воркера сохраняется для "
    "раундов доработки тикета внутри ветки юнита",
    "мерж тикета он не возвращает",
    "ссылки обзора при отказе ревью остаются",
    "ожидание ответа не ограничено",
    "прерывание оставляет worktree, ветку юнита и ссылки",
    "следующий проход находит существующий worktree юнита штатным "
    "состоянием и работает по пути",
    "закрытие юнита ведёт основная сессия",
    "после успешной записи `unit: done`",
    "удаляет все ссылки `refs/ontoship/review/<unit>/*`",
    "`git update-ref -d` по списку из `git for-each-ref`",
    "называет число удалённых в отчёте",
    "очистка идемпотентна",
    "закрытие юнита идёт после общего слияния, шага `post-merge`, статусов "
    "влития и синхронизации",
    "выполняет его проход по команде оператора `release`",
    "шаги закрытия: запись `unit: done` и `00-closure.md` от "
    "`validate_criteria.py --closure`",
    "затем проход очищает `refs/ontoship/review/<unit>/*` после записи "
    "`unit: done`",
    "затем снимается замок `git worktree unlock`, worktree и ветка юнита "
    "сносятся",
)
METHOD_ANCHORS += REVIEW_REF_ANCHORS

# post-merge-review ticket 03 (Г9): the canon, the method mirror and the three
# revised closed specs name the four manual gates, the post-merge step,
# auto-acceptance before merge and the three refinement causes.
CLOSED_CONTRACT_CARRIERS = (
    REPO / "docs/plans/orchestrator-role.md",
    REPO / "docs/plans/orchestrator-supervision.md",
    REPO / "docs/plans/standards-autoship.md",
)
CLOSED_CONTRACT_CARRIERS_ALL = METHOD_CARRIERS + CLOSED_CONTRACT_CARRIERS
FOUR_MANUAL_GATES = "план-гейт, нарезка, подтверждение ревью и финишная приёмка"
THREE_CAUSES = "красный прогон, красный гейт и P1/P2 панели"
CLOSED_CONTRACT_ANCHORS = (
    FOUR_MANUAL_GATES,
    "шаг после слияния",
    "автоприёмка идёт до слияния",
    THREE_CAUSES,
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

# The canon-only «Границы» section: the core method, functional
# self-sufficiency on DSH plus host requirements and the `logika`
# prerequisite. The mirror carries the «Три фазы» section alone, so these
# anchors are required in the canon only.
BOUNDARIES_CARRIERS = (
    REPO / "docs/decisions/ontoship-core.md",
)
BOUNDARIES_ANCHORS = (
    "## Границы",
    "OntoShip core — метод",
    "функциональная самодостаточность",
    "ядро доводит тикет до main без внешних бандлов ведения",
    "Самодостаточность = DSH плюс хост-требования",
    "примитивы DSH",
    "живой каталог моделей — требование хоста",
    "пререквизит профиля, не бандл ядра",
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

# post-merge-review ticket 01 (Г1, Г2): both pack contract carriers and the
# pack skill name the phase/time fields, gate environment and empty-phase rule.
PACK_PHASE_CARRIERS = (
    REPO / "docs/reference/pack-contract.md",
    REPO / "skills/pack/references/pack-contract.md",
    REPO / "skills/pack/SKILL.md",
)
PACK_PHASE_ANCHORS = (
    "необязательное булево `review_before_merge`",
    "`stage` (`pre-merge` по умолчанию или `post-merge`)",
    "`timeout_s` — целое положительное, по умолчанию 600",
    "верхней границы нет",
    "ONTOSHIP_UNIT",
    "ONTOSHIP_TICKET",
    "ONTOSHIP_REVIEW_BASE",
    "ONTOSHIP_REVIEW_TIP",
    "на `pre-merge` гейт получает `ONTOSHIP_UNIT` = `slug` юнита и "
    "`ONTOSHIP_TICKET` = номер `NN` текущего тикета",
    "`ONTOSHIP_TICKET` = пустую строку `\"\"` как признак шага уровня юнита",
    "пустая фаза при наличии гейтов в другой фазе",
    "пак без гейтов: <имена>",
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
    "контрактная зона (цель, критерии готовности, рамки, ограничения, "
    "контекст). Зона записей «Решения» — номер, решение, кто. Хроника не "
    "пишется, даты решений — git",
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
            "ANCHORS / BOUNDARIES_ANCHORS / "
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
    план-гейт, нарезка, подтверждение ревью и финишная приёмка —
    единственные ручные гейты; команда ship из перечня ручных гейтов
    ушла, автоприёмка тикета названа; снятый
    поток (критик после нарезки, «автоматических цепочек нет») не
    возвращается."""
    errors = _gate_shape_errors(carrier.read_text(encoding="utf-8"))
    assert errors == [], f"{_carrier_name(carrier)}: {errors}"


def test_gate_shape_can_fail() -> None:
    """invariant: docs/decisions/ontoship-core.md#три фазы — the gate-shape
    check reddens on a returned ship command in the manual list, a lost final
    acceptance, a lost exclusivity clause, a lost auto-acceptance and a
    resurrected retired phrase; probes mutate the canon text in memory."""
    canon = METHOD_CARRIERS[0].read_text(encoding="utf-8")
    assert _gate_shape_errors(canon) == []

    returned = _mutate(
        canon, MANUAL_GATES,
        "Гейты ручные: план-гейт, нарезка, подтверждение ревью, "
        "финишная приёмка и команда ship")
    assert returned != canon, "the mutation must change the gate list"
    assert any("команда ship" in error
               for error in _gate_shape_errors(returned))

    no_final = _mutate(canon, "и финишная приёмка", "и приёмка тикета")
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

    # critic-consilium: the retired slice wording must not return.
    slices_back = canon + "\n\nСмысловые срезы на flash-пуле.\n"
    assert any("retired flow phrase" in error and "смысловые срезы" in error
               for error in _gate_shape_errors(slices_back))
    model_back = canon + "\n\nМодель под срез выбирает основная сессия.\n"
    assert any("retired flow phrase" in error and "модель под срез" in error
               for error in _gate_shape_errors(model_back))


def test_boundaries_anchors_can_fail() -> None:
    """invariant: docs/decisions/ontoship-core.md#границы — the canon-only
    boundaries check reddens when the canon loses the self-sufficiency
    definition, a host requirement or the `logika` prerequisite; probes
    mutate the canon text in memory."""
    canon = BOUNDARIES_CARRIERS[0].read_text(encoding="utf-8")
    flat = _flat(canon)
    assert all(_flat(anchor) in flat for anchor in BOUNDARIES_ANCHORS)
    for old, new in (
        ("функциональная самодостаточность", "самодостаточность по договору"),
        ("ядро доводит тикет до main без внешних бандлов ведения",
         "ядро работает вместе с бандлом ведения"),
        ("Самодостаточность = DSH плюс хост-требования",
         "Самодостаточность = DSH"),
        ("живой каталог моделей — требование хоста",
         "живой каталог моделей — зависимость"),
        ("примитивы DSH", "механизмы хоста"),
        ("пререквизит профиля, не бандл ядра", "бандл ядра"),
        ("## Границы", "## Пределы"),
    ):
        mutated = _mutate(canon, old, new)
        lost = [anchor for anchor in BOUNDARIES_ANCHORS
                if _flat(anchor) not in _flat(mutated)]
        assert lost, (old, new)


@pytest.mark.parametrize("carrier", METHOD_CARRIERS, ids=_carrier_name)
def test_triviality_override_in_canon_and_mirror(carrier: Path) -> None:
    """spec: docs/decisions/ontoship-core.md#три фазы — решение 23
    (юнит team-profiles, носитель нормы — канон):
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
    panel_rule = ("Роль без маршрута в активной раскладке — остановка "
                  "прохода и вопрос оператору, без пропуска и подмены.")
    ship = seed("ship.md", panel_rule)
    panel = seed("panel.md", panel_rule)
    mutated_text = ship.read_text("utf-8").replace(
        "без пропуска и подмены", "с пропуском роли")
    assert mutated_text != ship.read_text("utf-8"), \
        "the mutation must remove the anchor"
    ship.write_text(mutated_text, "utf-8")
    missing = _missing_carriers("без пропуска и подмены",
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


def test_pack_phase_contract_anchors(tmp_path: Path) -> None:
    """spec: docs/plans/post-merge-review.md#Г1 — оба носителя контракта
    пака и скилл pack называют поля, фазы, время, окружение и правило
    пустой фазы; компаратор краснеет при потере якоря в одном носителе."""
    for anchor in PACK_PHASE_ANCHORS:
        missing = _missing_carriers(anchor, PACK_PHASE_CARRIERS)
        assert not missing, (
            f"anchor «{anchor}» missing from: {', '.join(missing)}")

    for index, carrier in enumerate(PACK_PHASE_CARRIERS):
        text = carrier.read_text(encoding="utf-8")
        seed = tmp_path / f"pack-phase-{index}.md"
        for anchor in PACK_PHASE_ANCHORS:
            mutated = _mutate(text, anchor, "мутация", count=0)
            seed.write_text(mutated, "utf-8")
            assert _missing_carriers(anchor, (seed,)) == [seed.as_posix()], (
                carrier, anchor)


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


def _closed_contract_errors(text: str) -> list[str]:
    """Missing closed-contract anchors of one carrier."""
    flat = _flat(text)
    return [f"closed contract lost {anchor!r}"
            for anchor in CLOSED_CONTRACT_ANCHORS
            if _flat(anchor) not in flat]


def test_manual_gates_and_closed_specs_contract() -> None:
    """spec: docs/plans/post-merge-review.md#Г9 — канон, зеркало методов и
    закрытые спеки называют четыре ручных гейта, шаг после слияния,
    автоприёмку до слияния и три причины доработок; мутационная проба
    ловит возврат старого перечня без подтверждения ревью."""
    for carrier in CLOSED_CONTRACT_CARRIERS_ALL:
        errors = _closed_contract_errors(carrier.read_text(encoding="utf-8"))
        assert errors == [], (_carrier_name(carrier), errors)

    canon = METHOD_CARRIERS[0].read_text(encoding="utf-8")
    old_gates = _mutate(canon, FOUR_MANUAL_GATES,
                        "план-гейт, нарезка и финишная приёмка", count=0)
    assert _closed_contract_errors(old_gates) != [],         "the returned three-gate list must redden the closed contract"

    no_step = _mutate(canon, "шаг после слияния", "шаг проверки", count=0)
    assert _closed_contract_errors(no_step) != []

    late_auto = _mutate(canon, "автоприёмка идёт до слияния",
                        "автоприёмка идёт после слияния", count=0)
    assert _closed_contract_errors(late_auto) != []

    no_causes = _mutate(canon, THREE_CAUSES, "только красный гейт", count=0)
    assert _closed_contract_errors(no_causes) != []

    for carrier in CLOSED_CONTRACT_CARRIERS:
        text = carrier.read_text(encoding="utf-8")
        old = _mutate(text, FOUR_MANUAL_GATES,
                      "план-гейт, нарезка и финишная приёмка", count=0)
        assert _closed_contract_errors(old) != [], _carrier_name(carrier)


def test_criteria_kind_rule_and_closed_spec() -> None:
    """spec: docs/plans/criteria-class-and-runner.md#Г3 — Г3: канон и
    зеркало методов называют требования видов, чек-лист ревью несёт
    фразу о красноте, а `formal-convergence` получает шесть полей."""
    canon = (REPO / "docs/decisions/ontoship-core.md").read_text("utf-8")
    phases = (REPO / "skills/ship/references/method-phases.md").read_text(
        "utf-8")
    for name, text in (("канон", canon), ("фазы методов", phases)):
        flat = _flat(text)
        for anchor in (
                "критерий нового поведения и `target` падают на базовом "
                "коммите",
                "`invariant` зелёный на базе и падает на мутационной пробе",
                "`strengthen` зелёный на базе и падает на мутации ожидания",
                "вид доказательства не подменяет цель теста"):
            assert _flat(anchor) in flat, (name, anchor)

    for path in (REPO / "skills/ship/references/review-panel.md",
                 REPO / "docs/reference/review-roles.md"):
        flat = _flat(path.read_text("utf-8"))
        assert _flat(
            "обещанная краснота на базе показана для критериев нового "
            "поведения и target-тестов; инвариантные и укрепляющие тесты "
            "показывают падение на мутационной пробе") in flat, path
        assert _flat(
            "для `strengthen` мутационная проба означает мутацию ожидания"
        ) in flat, path
        assert _flat(
            "обещанная краснота на базовом коммите показана, тест умеет "
            "падать") not in flat, path

    formal = _flat(
        (REPO / "docs/plans/formal-convergence.md").read_text("utf-8"))
    assert _flat(
        "полями `ID`, `проверяет`, `вид`, `артефакт`, `проверка`, "
        "`ожидание`") in formal
    assert _flat(
        "поле `вид` имеет значения `spec`, `invariant`, `target`, "
        "`strengthen`") in formal
    assert _flat("`run <команда>`") in formal


# --- flow roles and phase order (specialist-roles-flow 01) ---

FLOW_ROLES_BUNDLE = REPO / "skills/ship/references/flow-roles.md"
FLOW_ROLES_KB = REPO / "docs/reference/flow-roles.md"
SPECIALIST_ROLE_CARRIERS = (
    *METHOD_CARRIERS,
    FLOW_ROLES_BUNDLE,
    FLOW_ROLES_KB,
)
SPECIALIST_ROLE_ANCHORS = (
    "списки `CORE_ROLES` и `PANEL_ROLES` не меняются",
    "роль `architect` — роль метода, не архитектор проекта из пака",
    "маршрут `architect` обязателен на старте юнита",
    "маршрут `ui-tester` проверяется только при наличии `NN-ui-scenario.md`",
)
BOUNDARY_SPEC_CARRIERS = (
    *METHOD_CARRIERS,
    REPO / "skills/grilling/SKILL.md",
    FLOW_ROLES_BUNDLE,
    FLOW_ROLES_KB,
)
BOUNDARY_SPEC_ANCHORS = (
    "«Архитектурные границы» называет группы изменений",
    "владельцев ответственности",
    "разрешённые связи",
    "общие части",
    "раздел «Интерфейсные поверхности» называет поверхности или прямо "
    "фиксирует их отсутствие",
)
BOUNDARY_TICKET_CARRIERS = (
    *METHOD_CARRIERS,
    REPO / "skills/to-tickets/SKILL.md",
    FLOW_ROLES_BUNDLE,
    FLOW_ROLES_KB,
)
BOUNDARY_TICKET_ANCHORS = (
    "раздел «Граница» называет ответственность, разрешённые связи, общие "
    "части и интерфейсные поверхности",
    "UI-сценарий создаётся только для тикета с непустыми интерфейсными "
    "поверхностями",
)
ORDER_CARRIERS = (
    *METHOD_CARRIERS,
    REPO / "skills/ship/SKILL.md",
    REPO / "skills/orchestrator/SKILL.md",
    REPO / "docs/reference/review-roles.md",
    REPO / "docs/reference/testing.md",
    FLOW_ROLES_BUNDLE,
    FLOW_ROLES_KB,
)
ORDER_ANCHORS = (
    "UI-проход идёт после базового прогона тестов и до панели ревью",
    "панель ревью идёт до проверок dev/prod и механических гейтов",
    "протокол UI-прохода — `NN-evidence/ui-pass.md`",
    "без протокола UI-прохода UI-тикет не принимается",
    "правка после панели, меняющая пункт UI-сценария, запускает "
    "перепроверку этого пункта до merge",
)
UNIT_TICKET_REF_CARRIERS = (
    REPO / "skills/ship/SKILL.md",
    REPO / "skills/orchestrator/SKILL.md",
    *METHOD_CARRIERS,
)
UNIT_TICKET_REF_ANCHORS = (
    "`base` — коммит ветки юнита на старте этого тикета",
    "`tip` — коммит приёмки этого тикета",
    "Слияние отдельного тикета в `main` снято.",
    "После приёмки тикета строка статуса готовности "
    "(литерал `Статус: принят <дата>`) коммитится в файл тикета "
    "в ветку юнита.",
    "панель ревью идёт до проверок dev/prod и механических гейтов "
    "`pre-merge`",
)


def _unit_ticket_ref_errors(text: str) -> list[str]:
    flat = _flat(text)
    return [anchor for anchor in UNIT_TICKET_REF_ANCHORS
            if _flat(anchor) not in flat]


def test_unit_worktree_order_and_ticket_refs(tmp_path: Path) -> None:
    """spec: docs/plans/unit-worktree.md#Г3 — канонный порядок
    ORDER_ANCHORS сохранён во всех носителях: UI до панели, панель до
    проверок dev/prod и механических гейтов `pre-merge`; определения
    base и tip тикета сведены к началу тикета на ветке юнита и коммиту
    его приёмки; слияние отдельного тикета в `main` снято; строка
    статуса готовности коммитится в ветку юнита."""
    for carrier in UNIT_TICKET_REF_CARRIERS:
        text = carrier.read_text("utf-8")
        assert _unit_ticket_ref_errors(text) == [], (
            carrier, _unit_ticket_ref_errors(text))

    order_errors = _specialist_errors(ORDER_ANCHORS, ORDER_CARRIERS)
    assert order_errors == [], order_errors

    ship = (REPO / "skills/ship/SKILL.md").read_text("utf-8")
    gates_before_panel = _mutate(
        ship,
        "панель ревью идёт до проверок dev/prod и механических гейтов",
        "проверки dev/prod и механические гейты идут до панели ревью")
    seed = tmp_path / "ship-gates-first.md"
    seed.write_text(gates_before_panel, "utf-8")
    assert _missing_carriers(
        "панель ревью идёт до проверок dev/prod и механических гейтов",
        (seed,)) == [seed.as_posix()]

    canon = METHOD_CARRIERS[0].read_text("utf-8")
    per_ticket_merge = _mutate(
        canon,
        "Слияние отдельного тикета в `main` снято.",
        "Ветка тикета сливается в `main` после каждого тикета.")
    assert _unit_ticket_ref_errors(per_ticket_merge) != []

    for carrier in UNIT_TICKET_REF_CARRIERS:
        text = carrier.read_text("utf-8")
        stopped = _mutate(
            text,
            "После приёмки тикета строка статуса готовности "
            "(литерал `Статус: принят <дата>`) коммитится в файл тикета "
            "в ветку юнита.",
            "После приёмки тикета строка статуса готовности остаётся "
            "в основном checkout.")
        assert _unit_ticket_ref_errors(stopped) != [], carrier
INIT_FLOW_ANCHORS = (
    "роли ядра и роли паков",
    "роли потока `architect` и `ui-tester`",
    "проверяют оркестратор при старте юнита и `ship` при старте прохода",
)
CLOSED_ORDER_CARRIERS = (
    REPO / "docs/plans/orchestrator-role.md",
    REPO / "docs/plans/delegation-roles.md",
    REPO / "docs/plans/orchestrator-rework-sessions.md",
)
CLOSED_REVISION_ANCHORS = {
    "docs/plans/orchestrator-role.md": (
        "панель ревью идёт до проверок dev/prod и механических гейтов",
        "UI-проход идёт после базового прогона тестов и до панели ревью",
        "маршрут `architect`",
        "`ui-tester`",
        "`NN-ui-scenario.md`",
        "`NN-evidence/ui-pass.md`",
    ),
    "docs/plans/delegation-roles.md": (
        "роли потока `architect` и `ui-tester`",
        "не входят в `CORE_ROLES` и `PANEL_ROLES`",
        "маршрут `architect` обязателен на старте юнита",
        "маршрут `ui-tester` проверяется только при наличии `NN-ui-scenario.md`",
    ),
    "docs/plans/orchestrator-rework-sessions.md": (
        "дефект UI-прохода входит в источник «проверки оркестратора»",
        "в записи пачки вместо `expect_exit` — пункт протокола",
        "в счётчике — красный гейт",
    ),
}


def _specialist_errors(anchors: tuple[str, ...],
                       carriers: tuple[Path, ...]) -> list[str]:
    absent = [_carrier_name(carrier) for carrier in carriers
              if not carrier.is_file()]
    if absent:
        return [f"carriers missing: {', '.join(absent)}"]
    errors: list[str] = []
    for anchor in anchors:
        missing = _missing_carriers(anchor, carriers)
        if missing:
            errors.append(
                f"anchor «{anchor}» missing from: {', '.join(missing)}")
    return errors


def test_specialist_roles_carriers() -> None:
    """spec: docs/plans/specialist-roles-flow.md#Г7 — канон, методная
    секция, grilling, to-tickets, ship, orchestrator, init, справочники
    ролей и доказательств и закрытые спеки описывают один порядок:
    границы спеки и тикета, роли потока вне CORE_ROLES, маршруты,
    UI-проход после базового прогона тестов и до панели, панель до
    проверок dev/prod и механических гейтов, протокол UI-прохода и
    перепроверка пункта после панели. Ревизия закрытых спек на месте;
    история решений не переписана."""
    errors = []
    errors.extend(_specialist_errors(
        SPECIALIST_ROLE_ANCHORS, SPECIALIST_ROLE_CARRIERS))
    errors.extend(_specialist_errors(
        BOUNDARY_SPEC_ANCHORS, BOUNDARY_SPEC_CARRIERS))
    errors.extend(_specialist_errors(
        BOUNDARY_TICKET_ANCHORS, BOUNDARY_TICKET_CARRIERS))
    errors.extend(_specialist_errors(ORDER_ANCHORS, ORDER_CARRIERS))
    errors.extend(_specialist_errors(
        INIT_FLOW_ANCHORS, (REPO / "skills/init/SKILL.md",)))
    for path in CLOSED_ORDER_CARRIERS:
        name = _carrier_name(path)
        missing = [anchor for anchor in CLOSED_REVISION_ANCHORS[name]
                   if _flat(anchor) not in _flat(path.read_text("utf-8"))]
        if missing:
            errors.append(f"closed spec {name} misses: {missing}")
    assert errors == []

    old_order = _flat("воркер → механик → разбор отчёта → проверки и гейты → "
                      "панель (один прогон)")
    assert old_order not in _flat(
        (REPO / "docs/plans/orchestrator-role.md").read_text("utf-8"))


# --- spawn-fresh-layout: явная ревизия восьми закрытых спек ---

CLOSED_SPAWN_SPECS = (
    "delegation-presets.md",
    "delegation-roles.md",
    "layouts-panel-creation.md",
    "orchestrator-rework-sessions.md",
    "orchestrator-role.md",
    "orchestrator-supervision.md",
    "upgrade-engine.md",
    "specialist-roles-flow.md",
)


def test_spawn_batch_revision_in_closed_specs() -> None:
    """spec: docs/plans/spawn-fresh-layout.md#Г5 — восемь закрытых спек
    сохраняют `unit: done`, их раздел «Решения» ссылается на план
    `spawn-fresh-layout.md`, а снятых инструментов пачек спавна в тексте
    нет."""
    errors: list[str] = []
    for name in CLOSED_SPAWN_SPECS:
        path = REPO / "docs" / "plans" / name
        text = path.read_text("utf-8")
        if "\nunit: done\n" not in "\n" + text:
            errors.append(f"{name}: unit: done is missing")
        decisions = re.search(
            r"^## Решения.*?(?=^## |\Z)", text,
            re.MULTILINE | re.DOTALL)
        if decisions is None or "](spawn-fresh-layout.md)" not in decisions.group(0):
            errors.append(f"{name}: «Решения» misses the spawn-fresh-layout link")
        for literal in ("spawn_batch_begin", "spawn_batch_end"):
            if literal in text:
                errors.append(f"{name}: keeps {literal}")
    assert errors == []
