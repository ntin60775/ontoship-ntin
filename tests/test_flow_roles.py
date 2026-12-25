"""Contracts of the flow roles `architect` and `ui-tester`.

The role reference is the bundle file ``skills/ship/references/flow-roles.md``
and its KB mirror ``docs/reference/flow-roles.md``: input, output, stops,
authority limits, the term «протокол UI-прохода» and the difference between
the method role and the project architect. The init skill checks the core and
pack roles; the flow roles are checked by the orchestrator and ship.

spec: docs/plans/specialist-roles-flow.md#Г6 — роли не входят в CORE_ROLES и
      PANEL_ROLES; обе описаны в бандл-справочнике и KB-зеркале; init не
      требует новых маршрутов, роли потока проверяют оркестратор и ship
spec: docs/plans/specialist-roles-flow.md#Г7 — носители синхронизированы:
      init проверяет роли ядра и паков, роли потока — оркестратор и ship
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BUNDLE = REPO / "skills" / "ship" / "references" / "flow-roles.md"
KB = REPO / "docs" / "reference" / "flow-roles.md"
KB_INDEX = REPO / "docs" / "reference" / "README.md"
INIT = REPO / "skills" / "init" / "SKILL.md"
BUNDLE_CARRIER = "skills/ship/references/flow-roles.md"
NAMING_PHRASE = "Носитель методной секции в бандле"

ARCHITECT_PHRASES = (
    "роль `architect` — роль метода, не архитектор проекта из пака",
    "вход: тикет, диапазон diff, исходные границы, вопрос или находка "
    "ревью и путь worktree",
    "выход: решение в утверждённых границах или эскалация оператору",
    "`nn-evidence/architect-decision.md`",
    "споре о границе",
    "сомнении ревью о смешении ответственности",
    "выходе правки за границу тикета",
    "на обычном тикете без спора архитектор не вызывается",
    "остановки: нет маршрута `architect`",
    "нет раздела «граница» у тикета",
    "нет решения архитектора по возникшему спору",
    "архитектор решает технические споры внутри утверждённых границ",
    "не пишет код и не заменяет критика и ревью-панель",
    "новую публичную границу, исключение из неё и смену инварианта "
    "утверждает оператор",
)
UI_PHRASES = (
    "вход: тикет, ui-сценарий, окружение, диапазон diff и каталог evidence",
    "выход: протокол ui-прохода `nn-evidence/ui-pass.md`",
    "фактическими действиями, наблюдениями, расхождениями, артефактами и "
    "вердиктом по каждому пункту",
    "при наличии `nn-ui-scenario.md`",
    "после базового прогона автоматических тестов и до панели ревью",
    "без сценария ui-проход не создаётся",
    "нет ui-сценария у интерфейсного тикета",
    "нет маршрута `ui-tester`",
    "нет канала ввода и кадра экрана для стека",
    "нет протокола ui-прохода — ui-тикет не принимается",
    "реальный клиент",
    "координатные мышь и клавиатура",
    "осмотр по изображению экрана",
    "запрещены селекторы, api, сеть и боевые данные",
    "`browser_run_code_unsafe` только с `page.mouse` и `page.keyboard`",
    "`browser_take_screenshot`",
    "ui-тестер не заменяет автотесты",
)
ROUTE_PHRASES = (
    "списки `core_roles` и `panel_roles` не меняются",
    "роли не входят в `core_roles` и `panel_roles`",
    "маршрут `architect` обязателен на старте юнита в оркестраторе и на "
    "старте прохода `ship`",
    "маршрут `ui-tester` проверяется только при наличии `nn-ui-scenario.md`",
    "оператор добавляет роли через панель раскладок",
    "`init` новые маршруты не требует",
)


def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", text).lower()


def _missing(text: str, phrases: tuple[str, ...]) -> list[str]:
    flat = _flat(text)
    return [phrase for phrase in phrases if _flat(phrase) not in flat]


def test_role_reference_and_init_check() -> None:
    """spec: docs/plans/specialist-roles-flow.md#Г6 — бандл-справочник и
    KB-зеркало описывают роли `architect` и `ui-tester`, их вход, выход,
    остановки, границы полномочий, термин «протокол UI-прохода» и различие
    роли метода и архитектора проекта; KB-страница связана из индекса и
    называет бандл первоисточником; `init` проверяет роли ядра и паков, а
    роли потока проверяют оркестратор и ship."""
    assert BUNDLE.is_file(), "the flow-roles bundle reference is missing"
    assert KB.is_file(), "the flow-roles KB mirror is missing"

    for carrier in (BUNDLE, KB):
        text = carrier.read_text("utf-8")
        assert _missing(text, ARCHITECT_PHRASES) == [], carrier
        assert _missing(text, UI_PHRASES) == [], carrier
        assert _missing(text, ROUTE_PHRASES) == [], carrier

    bundle_text = BUNDLE.read_text("utf-8")
    assert "файл бандла — первоисточник" in _flat(bundle_text)
    assert "docs/reference/flow-roles.md" in bundle_text

    kb_text = KB.read_text("utf-8")
    flat_kb = _flat(kb_text)
    assert NAMING_PHRASE.lower() in flat_kb
    assert BUNDLE_CARRIER in kb_text
    frontmatter = kb_text.split("---", 2)[1]
    for field in ("node_type: reference", "title:", "service:",
                  "status: active", "updated:", "links:",
                  "part_of: [README.md]"):
        assert field in frontmatter, field

    index = KB_INDEX.read_text("utf-8")
    assert "[flow-roles.md](flow-roles.md)" in index
    assert "flow-roles.md" in index.split("relates_to:", 1)[-1].split("]", 1)[0]

    init_text = INIT.read_text("utf-8")
    flat_init = _flat(init_text)
    assert "роли ядра и роли паков" in flat_init
    assert "роли потока `architect` и `ui-tester`" in flat_init
    assert "проверяют оркестратор при старте юнита и `ship` при старте прохода" \
        in flat_init
