"""Closed specs and report rules under UTR (utr-adoption 03).

spec: docs/plans/utr-adoption.md#Г6 — закрытые спеки переписаны, отчёты
      не несут внутренних счётчиков и названий
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PLANS = REPO / "docs" / "plans"
ORCHESTRATOR = REPO / "skills" / "orchestrator" / "SKILL.md"
DELIVER = REPO / "skills" / "deliver" / "SKILL.md"

SPECS = {
    "operator-text": PLANS / "operator-text.md",
    "orchestrator-role": PLANS / "orchestrator-role.md",
    "deliver": PLANS / "deliver.md",
    "orchestrator-supervision": PLANS / "orchestrator-supervision.md",
    "upgrade-engine": PLANS / "upgrade-engine.md",
}

# Old speech and personal exceptions removed by the operator's decisions
# 13–16; each string sat in the closed contract before the rewrite.
OLD_FRAGMENTS = {
    "operator-text": (
        "Личный файл оператора не трогается",
        "Глобальный файл не трогается решением оператора",
        "общие требования к сообщению, форма вопроса и форма сообщения/статуса",
        "Текст сохраняет каждый пункт обеих форм",
        "Содержание обеих действующих форм сохраняется",
        "Не входит: личный файл оператора",
        "правило поставляется через `init`",
        "менять глобальный файл",
    ),
    "orchestrator-role": (
        "Сжатый отчёт называет тикет, что сделано, чем доказано (тесты, "
        "проверки, гейты, панель), число доработок, число запусков ролей "
        "и что дальше.",
        "отчёт называет число запусков ролей",
    ),
    "deliver": (
        "Вывод check, warning",
        "вывод check, warning",
        "Warning установщика",
        "warning установщика",
        "`check: ok` не отменяет warning",
        "норма отчёта о warning",
    ),
    "orchestrator-supervision": (
        "В сжатом отчёте оркестратора и evidence тикета фиксируются",
        "осмотры, поправки и перезапуски называются в сжатом отчёте "
        "оркестратора",
        "поля записи и исход в отчёте и evidence",
        "сжатый отчёт и evidence — носители полей",
        "поля записи для evals в существующем evidence и сжатом отчёте",
    ),
    "upgrade-engine": (
        "обязанность юнита принести запись в реестр версий и тег",
        "тег стоит до Г9",
        "тег ставится до живого догона: сначала выпуск, потом прогон "
        "на проекте",
    ),
}

ASK_PLAN = PLANS / "ask-question-readability.md"
OLD_ASK_MARKERS = (
    "Форма ask-вопроса",
    "Форма сообщения оператору",
    "Жанр ask-вопроса",
    "Жанр сообщения оператору",
)


def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def _criterion(text: str, number: int) -> str:
    match = re.search(
        rf"(?ms)^- \*\*Г{number}\b.*?(?=^- \*\*Г{number + 1}\b|\Z)", text)
    return match.group(0) if match else ""


def _report_rule(text: str) -> str:
    section = re.search(r"(?ms)^## Отчёт\n(.*?)(?=^## |\Z)", text)
    assert section, "no report section"
    return section.group(1).split("\n\n", 1)[0]


def _report_step(text: str, number: int) -> str:
    match = re.search(
        rf"(?ms)^{number}\. \*\*.*?(?=^\d+\. |\n## |\Z)", text)
    return match.group(0) if match else ""


def _report_rule_errors(rule: str) -> list[str]:
    tokens = ("число доработок", "число запусков ролей", "число осмотров",
              "`check`", "check: ok", "`warning`", "Warning", "warning",
              "`roles_check`", "профиль", "раскладка", "маршрут")
    return [token for token in tokens if token in rule]


def test_closed_specs_revised() -> None:
    """spec: docs/plans/utr-adoption.md#Г6 — старые фрагменты убраны из
    пяти закрытых спек, личный файл больше не исключение, deliver хранит
    предупреждение до «поставлено», пометки ask-плана сохранены."""
    for name, path in SPECS.items():
        flat = _flat(path.read_text("utf-8"))
        for old in OLD_FRAGMENTS[name]:
            assert _flat(old) not in flat, f"{name}: {old!r}"

    operator = _flat(SPECS["operator-text"].read_text("utf-8"))
    for anchor in (
            "Правка личного файла оператора разрешена оператором",
            "раздел УТР — личный экземпляр ядра",
            "skills/simplified-technical-russian/SKILL.md",
            "интерфейсные лимиты ask сохраняются"):
        assert anchor in operator, anchor

    role = _flat(SPECS["orchestrator-role"].read_text("utf-8"))
    assert "Метрики — число доработок и число запусков ролей — остаются в evidence и файле тикета." in role
    assert "Текст оператору — по правилу из AGENTS.md." in role

    supervision = _flat(
        SPECS["orchestrator-supervision"].read_text("utf-8"))
    assert "В evidence и файле тикета фиксируются" in supervision
    assert "Сжатый отчёт оркестратора метрик и внутренних названий не несёт." in supervision

    deliver = _flat(SPECS["deliver"].read_text("utf-8"))
    assert "до утверждения «поставлено»" in deliver
    assert "успешная проверка не отменяет предупреждение" in deliver
    assert "предупреждения установщика" in deliver

    engine = _flat(SPECS["upgrade-engine"].read_text("utf-8"))
    assert "тег ставит `release`" in engine
    assert "выпуск идёт после проверок юнита" in engine

    ask = ASK_PLAN.read_text("utf-8")
    for number in range(1, 5):
        block = _criterion(ask, number)
        assert "Заменено." in block, number
        assert "operator-text.md" in block, number
        assert "AGENTS.md" in block, number
    live_probe = _criterion(ask, 5)
    assert "Живая проба" in live_probe
    assert "Заменено." not in live_probe

    plan_gate = _flat(re.sub(
        r"(?m)^\s*>\s?", "",
        (PLANS / "plan-gate-ask.md").read_text("utf-8")))
    assert "До утверждения код не пишут и тикеты не нарезают." in plan_gate

    deliver_tests = _flat(
        (REPO / "tests" / "test_skill_deliver.py").read_text("utf-8"))
    assert "успешная проверка не отменяет предупреждение" in deliver_tests
    assert "Версия до и после, канал, предупреждения установщика" in deliver_tests

    orchestrator_tests = _flat(
        (REPO / "tests" / "test_skill_orchestrator.py").read_text("utf-8"))
    assert "Внутренние счётчики и названия в отчёт не входят" in orchestrator_tests
    assert "гейты, панель), число доработок, число запусков ролей" not in orchestrator_tests


def test_reports_hide_internal_metrics() -> None:
    """spec: docs/plans/utr-adoption.md#Г6 — правила и шаблоны отчётов не
    требуют внутренних счётчиков и названий; метрики остаются в evidence и
    файле тикета; негативные якоря лежат в тестах скиллов."""
    orchestrator = ORCHESTRATOR.read_text("utf-8")
    rule = _flat(_report_rule(orchestrator))
    assert _report_rule_errors(rule) == []
    assert "Внутренние счётчики и названия в отчёт не входят." in rule
    section = re.search(
        r"(?ms)^## Отчёт\n(.*?)(?=^## |\Z)", orchestrator).group(1)
    assert "Метрики фиксируются в evidence и файле тикета" in _flat(section)

    deliver = DELIVER.read_text("utf-8")
    for number in (3, 11):
        step = _flat(_report_step(deliver, number))
        assert step, number
        assert _report_rule_errors(step) == [], (number, step)
    assert "до утверждения «поставлено»" in _flat(_report_step(deliver, 3))
    assert "Профиль и раскладку зафиксируй для акта" in _flat(deliver)
    assert "Акт `upgrade` движка несёт `action` = `upgrade`, профиль, раскладку и результат `roles_check`" in _flat(deliver)

    orch_tests = (REPO / "tests" / "test_skill_orchestrator.py").read_text("utf-8")
    assert "def test_report_rule_hides_internal_metrics" in orch_tests
    assert "`check`, `warning`, `roles_check`, профиль" in orch_tests
    deliver_tests = (REPO / "tests" / "test_skill_deliver.py").read_text("utf-8")
    assert "def test_report_rule_hides_internal_labels" in deliver_tests
    assert "`check: ok` не отменяет warning" in deliver_tests
