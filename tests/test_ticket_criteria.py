"""Form validator of acceptance criteria (formal-convergence 02).

The bundle file ``skills/to-tickets/validate_criteria.py`` checks the form
of the unit: the spec's «Готово» IDs, the criteria tables of the tickets,
coverage, blocker edges and demo paths (``--check``, record
``00-obligations.md``), and on ``--closure`` additionally the static
resolvability of pytest test-ids and the existence of non-empty artifacts
(record ``00-closure.md``). Clean — exit 0; violations — exit 1 with the
table ``| категория | место | утверждение |``; a contract refusal — named
stderr, exit 2, empty stdout. The ten violation categories are proven by
fixtures in a temporary directory, one per category, plus the clean case;
a missing pytest node is deferred on ``--check``, not red. The validator
checks form and resolvability, not truth: the expectation is proven by the
execution together with the read artifact.

spec: docs/plans/formal-convergence.md#Г4 — Г4: режимы --check и
      --closure, записи гейтов, коды выхода; Г5: десять категорий
      нарушений доказаны фикстурами
spec: docs/plans/formal-convergence.md#Г4 — валидатор проверяет
      форму и разрешимость, не истинность; фикстуры живут во временном
      каталоге, живые тикеты не трогаются
spec: docs/plans/dry-contract.md#Г5 — Г5: гигиена «Готово» — процессное
      состояние/дата и одна строка «Доказательство:» краснят
target: formal-convergence 02 demo — прогоны на фикстурах: чисто,
      категория нарушения, отказ контракта
"""
from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
BUNDLE = REPO / "skills" / "to-tickets"
VALIDATOR = BUNDLE / "validate_criteria.py"

SPEC = """# Спека игрушечного юнита

## Готово

- **Г1 — первый пункт.** Наблюдаемое состояние.
  Доказательство: pytest tests/test_unit.py::test_alpha.
- **Г2 — второй пункт.** Наблюдаемое состояние.
  Доказательство: pytest tests/test_unit.py::test_beta.

## Рамки

### Архитектурные границы

Группы изменений: одна. Владельцы ответственности: контракт юнита.
Разрешённые связи: только тесты. Общие части: нет.

### Интерфейсные поверхности

нет.
"""

TICKET_01 = """# Тикет 01 — альфа

Блокеры: нет.

## Граница

- Ответственность: альфа.
- Разрешённые связи: только тесты.
- Общие части: нет.
- Интерфейсные поверхности: нет.

## Демо-путь

Показываю артефакт и вывод проверки.

## Критерии приёмки

| ID | проверяет | вид | артефакт | проверка | ожидание |
|---|---|---|---|---|---|
| К1.1 | Г1 | `spec` | `tickets/unit/01-evidence/a.txt` | `pytest tests/test_unit.py::test_alpha` | падает на базовом коммите; exit 0 |
"""

TICKET_02 = """# Тикет 02 — бета

Блокеры: 01.

## Граница

- Ответственность: бета.
- Разрешённые связи: только тесты.
- Общие части: нет.
- Интерфейсные поверхности: нет.

## Демо-путь

Показываю артефакт и вывод проверки.

## Критерии приёмки

| ID | проверяет | вид | артефакт | проверка | ожидание |
|---|---|---|---|---|---|
| К2.1 | Г2 | `spec` | `tickets/unit/02-evidence/b.txt` | `probe tickets/unit/02-evidence/b.txt` | падает на базовом коммите; файл непуст |
"""


def _run(args: list[str], env: dict | None = None) -> subprocess.CompletedProcess:
    full_env = dict(os.environ)
    if env:
        full_env.update(env)
    return subprocess.run([sys.executable, str(VALIDATOR), *args],
                          capture_output=True, text=True, encoding="utf-8",
                          env=full_env)


@pytest.fixture()
def validator():
    """The validator module imported by path."""
    try:
        spec = importlib.util.spec_from_file_location("validate_criteria", VALIDATOR)
        module = importlib.util.module_from_spec(spec)
        sys.modules["validate_criteria"] = module
        spec.loader.exec_module(module)
        yield module
    finally:
        sys.modules.pop("validate_criteria", None)


def _unit(tmp_path: Path) -> dict:
    """Чистый юнит: спека с Г1/Г2, два тикета, критерии покрывают оба."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    spec = tmp_path / "spec.md"
    spec.write_text(SPEC, "utf-8")
    tickets = tmp_path / "tickets" / "unit"
    tickets.mkdir(parents=True)
    (tickets / "01-alpha.md").write_text(TICKET_01, "utf-8")
    (tickets / "02-beta.md").write_text(TICKET_02, "utf-8")
    return {"spec": spec, "tickets": tickets, "root": tmp_path}


def _close(unit: dict) -> None:
    """Тест-узел и артефакты существуют и непусты: юнит закрыт машинно."""
    root = unit["root"]
    (root / "tests").mkdir(exist_ok=True)
    (root / "tests" / "test_unit.py").write_text(
        "def test_alpha():\n    assert True\n", "utf-8")
    for rel in ("tickets/unit/01-evidence/a.txt", "tickets/unit/02-evidence/b.txt"):
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("доказательство\n", "utf-8")


def _args(unit: dict, mode: str, out: Path | None = None) -> list[str]:
    args = [mode, "--spec", str(unit["spec"]),
            "--tickets", str(unit["tickets"]), "--root", str(unit["root"])]
    if out is not None:
        args += ["--out", str(out)]
    return args


def _report(unit: dict, mode: str) -> str:
    name = "00-obligations.md" if mode == "--check" else "00-closure.md"
    return (unit["tickets"] / name).read_text("utf-8")


def _edit(path: Path, old: str, new: str) -> None:
    text = path.read_text("utf-8")
    assert old in text, f"fixture mutation target missing: {old!r}"
    path.write_text(text.replace(old, new), "utf-8")


def _mut_coverage(unit: dict) -> None:
    _edit(unit["spec"], "## Рамки", "- **Г3 — третий пункт.** Текст.\n\n## Рамки")


def _mut_orphan(unit: dict) -> None:
    _edit(unit["tickets"] / "02-beta.md", "| К2.1 | Г2 |", "| К2.1 | Г2, Г99 |")


def _mut_form(unit: dict) -> None:
    _edit(unit["tickets"] / "01-alpha.md",
          "`pytest tests/test_unit.py::test_alpha`", "`run`")


def _mut_cycle(unit: dict) -> None:
    _edit(unit["tickets"] / "01-alpha.md", "Блокеры: нет.", "Блокеры: 02.")


def _mut_blocker(unit: dict) -> None:
    _edit(unit["tickets"] / "01-alpha.md", "Блокеры: нет.", "Блокеры: 99.")


def _mut_expect(unit: dict) -> None:
    _edit(unit["tickets"] / "01-alpha.md",
          "падает на базовом коммите; exit 0", "")


def _mut_artifact(unit: dict) -> None:
    _edit(unit["tickets"] / "01-alpha.md", "`tickets/unit/01-evidence/a.txt`", "")


def _mut_artifact_path(unit: dict) -> None:
    _edit(unit["tickets"] / "01-alpha.md",
          "`tickets/unit/01-evidence/a.txt`", "`tickets/unit/a.txt`")


def _mut_demo(unit: dict) -> None:
    _edit(unit["tickets"] / "01-alpha.md", "Показываю артефакт и вывод проверки.", "")


def _mut_closure_artifact(unit: dict) -> None:
    (unit["root"] / "tickets/unit/01-evidence/a.txt").unlink()


def _mut_closure_node(unit: dict) -> None:
    (unit["root"] / "tests" / "test_unit.py").unlink()


def test_run_form_in_check_and_closure(tmp_path: Path):
    """spec: docs/plans/criteria-class-and-runner.md#Г1 — форма run
    принимается на --check и --closure, не требует тест-узел, пустая
    команда и отсутствующий артефакт дают свои категории."""
    unit = _unit(tmp_path)
    command = "`run bash run_e2e.sh main tests/e2e/test_x.py`"
    _edit(unit["tickets"] / "01-alpha.md",
          "`pytest tests/test_unit.py::test_alpha`", command)
    result = _run(_args(unit, "--check"))
    assert result.returncode == 0, _report(unit, "--check")
    assert "нарушений нет" in _report(unit, "--check")

    for rel in ("tickets/unit/01-evidence/a.txt",
                "tickets/unit/02-evidence/b.txt"):
        path = unit["root"] / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("доказательство\n", "utf-8")
    result = _run(_args(unit, "--closure"))
    assert result.returncode == 0, _report(unit, "--closure")
    assert "| тест-ид |" not in _report(unit, "--closure")

    (unit["root"] / "tickets/unit/01-evidence/a.txt").unlink()
    result = _run(_args(unit, "--closure"))
    assert result.returncode == 1
    report = _report(unit, "--closure")
    assert "| закрытие |" in report
    assert "| тест-ид |" not in report

    _edit(unit["tickets"] / "01-alpha.md", command, "`run`")
    result = _run(_args(unit, "--check"))
    assert result.returncode == 1
    assert "| форма |" in _report(unit, "--check")


def test_proof_kind_and_expectation_consistency(tmp_path: Path, validator):
    """spec: docs/plans/criteria-class-and-runner.md#Г2 — шесть полей,
    четыре вида, пустой и неизвестный вид, фразы ожидания, регистр и
    пробелы, invariant без мутационной пробы и старый формат."""
    unit = _unit(tmp_path)
    result = _run(_args(unit, "--check"))
    assert result.returncode == 0, _report(unit, "--check")

    empty = tmp_path / "empty"
    empty.mkdir()
    unit = _unit(empty)
    _edit(unit["tickets"] / "01-alpha.md",
          "| К1.1 | Г1 | `spec` |", "| К1.1 | Г1 |  |")
    assert _run(_args(unit, "--check")).returncode == 1
    assert "| вид |" in _report(unit, "--check")

    unknown = tmp_path / "unknown"
    unknown.mkdir()
    unit = _unit(unknown)
    _edit(unit["tickets"] / "01-alpha.md",
          "| К1.1 | Г1 | `spec` |", "| К1.1 | Г1 | `unknown` |")
    assert _run(_args(unit, "--check")).returncode == 1
    assert "неизвестный вид" in _report(unit, "--check")

    for name, kind, expectation in (
            ("target", "target", "падает на базовом коммите; exit 0"),
            ("invariant", "invariant",
             "зелёный на базе; падает на мутационной пробе"),
            ("strengthen", "strengthen",
             "зелёный регресс; падает на мутации ожидания")):
        root = tmp_path / name
        root.mkdir()
        unit = _unit(root)
        ticket = unit["tickets"] / "01-alpha.md"
        _edit(ticket, "| Г1 | `spec` |", f"| Г1 | `{kind}` |")
        _edit(ticket, "падает на базовом коммите; exit 0", expectation)
        result = _run(_args(unit, "--check"))
        assert result.returncode == 0, name + "\n" + _report(unit, "--check")

    no_mutation = tmp_path / "no-mutation"
    no_mutation.mkdir()
    unit = _unit(no_mutation)
    ticket = unit["tickets"] / "01-alpha.md"
    _edit(ticket, "| Г1 | `spec` |", "| Г1 | `invariant` |")
    _edit(ticket, "падает на базовом коммите; exit 0",
          "зелёный на базе; exit 0")
    result = _run(_args(unit, "--check"))
    assert result.returncode == 1
    report = _report(unit, "--check")
    assert "| вид |" in report
    assert "падает на мутационной пробе" in report

    case = tmp_path / "case"
    case.mkdir()
    unit = _unit(case)
    _edit(unit["tickets"] / "01-alpha.md",
          "падает на базовом коммите; exit 0",
          "ПАДАЕТ   НА БАЗОВОМ КОММИТЕ; exit 0")
    result = _run(_args(unit, "--check"))
    assert result.returncode == 0, _report(unit, "--check")
    assert validator._norm_text("ПАДАЕТ\nНА   БАЗОВОМ") \
        == "падает на базовом"

    old = tmp_path / "old"
    old.mkdir()
    unit = _unit(old)
    ticket = unit["tickets"] / "01-alpha.md"
    old_text = TICKET_01.replace(
        "| ID | проверяет | вид | артефакт | проверка | ожидание |\n"
        "|---|---|---|---|---|---|",
        "| ID | проверяет | артефакт | проверка | ожидание |\n"
        "|---|---|---|---|---|").replace("| Г1 | `spec` |", "| Г1 |")
    ticket.write_text(old_text, "utf-8")
    result = _run(_args(unit, "--check"))
    assert result.returncode == 1
    report = _report(unit, "--check")
    assert "| форма |" in report
    assert "ячеек 5, ожидается 6" in report


def test_validator_is_a_stdlib_bundle_file():
    """spec: docs/plans/formal-convergence.md#Г4 — Г4: валидатор лежит
    в бандле to-tickets, только стандартная библиотека."""
    assert VALIDATOR.is_file(), "the criteria validator is missing from the bundle"
    source = VALIDATOR.read_text("utf-8")
    for line in source.splitlines():
        if line.startswith(("import ", "from ")):
            module = line.split()[1].split(".")[0]
            assert module in sys.stdlib_module_names, f"non-stdlib import {module!r}"


@pytest.mark.parametrize("mode,mutate,category", [
    pytest.param("--check", _mut_coverage, "покрытие", id="покрытие"),
    pytest.param("--check", _mut_orphan, "сирота", id="сирота"),
    pytest.param("--check", _mut_form, "форма", id="форма"),
    pytest.param("--check", _mut_cycle, "ребро", id="ребро"),
    pytest.param("--check", _mut_blocker, "блокер", id="блокер"),
    pytest.param("--check", _mut_expect, "ожидание", id="ожидание"),
    pytest.param("--check", _mut_artifact, "артефакт", id="артефакт"),
    pytest.param("--check", _mut_artifact_path, "артефакт", id="артефакт-путь"),
    pytest.param("--check", _mut_demo, "демо-путь", id="демо-путь"),
    pytest.param("--closure", _mut_closure_artifact, "закрытие", id="закрытие"),
    pytest.param("--closure", _mut_closure_node, "тест-ид", id="тест-ид"),
    pytest.param("--check", None, None, id="чистый-check"),
    pytest.param("--closure", None, None, id="чистый-closure"),
])
def test_violation_categories(tmp_path: Path, mode: str, mutate, category):
    """spec: docs/plans/formal-convergence.md#Г5 — Г5: каждая из десяти
    категорий ловится своей фикстурой; чистый кейс не даёт нарушений."""
    unit = _unit(tmp_path)
    if mode == "--closure":
        _close(unit)
    if mutate is not None:
        mutate(unit)
    result = _run(_args(unit, mode))
    report = _report(unit, mode)
    if category is None:
        assert result.returncode == 0, report
        assert "нарушений нет" in report
    else:
        assert result.returncode == 1, report
        assert f"| {category} |" in report
        assert category in result.stdout


def test_check_clean_writes_obligations(tmp_path: Path):
    """spec: docs/plans/formal-convergence.md#Г4 — Г4: --check на чистом
    юните пишет 00-obligations.md: «нарушений нет», матрица покрытия."""
    unit = _unit(tmp_path)
    out = tmp_path / "gate"
    result = _run(_args(unit, "--check", out))
    assert result.returncode == 0, result.stderr
    report = (out / "00-obligations.md").read_text("utf-8")
    assert "нарушений нет" in report
    assert "| Г1 | К1.1 |" in report
    assert "| Г2 | К2.1 |" in report
    assert "нарушений нет" in result.stdout


def test_deferred_test_node_does_not_redden_check(tmp_path: Path, validator):
    """spec: docs/plans/formal-convergence.md#Г4 — Г4: отсутствующий
    тест-узел назван отложенным в записи, --check не краснеет."""
    unit = _unit(tmp_path)  # тест-узел не создан
    code = validator.main(_args(unit, "--check"))
    assert code == 0
    report = _report(unit, "--check")
    assert "нарушений нет" in report
    assert "отложено: К1.1 → pytest tests/test_unit.py::test_alpha" in report


def test_closure_without_artifact_names_zakrytie(tmp_path: Path):
    """spec: docs/plans/formal-convergence.md#Г9 — машинное закрытие
    требует непустой артефакт: без него --closure красен категорией закрытие."""
    unit = _unit(tmp_path)
    _close(unit)
    _mut_closure_artifact(unit)
    result = _run(_args(unit, "--closure"))
    assert result.returncode == 1
    report = _report(unit, "--closure")
    assert "| закрытие |" in report
    assert "tickets/unit/01-evidence/a.txt" in report


def test_closure_without_test_node_names_test_id(tmp_path: Path):
    """spec: docs/plans/formal-convergence.md#Г4 — статическая
    разрешимость тест-ида: без def <тест>( --closure красен категорией тест-ид."""
    unit = _unit(tmp_path)
    _close(unit)
    _mut_closure_node(unit)
    result = _run(_args(unit, "--closure"))
    assert result.returncode == 1
    report = _report(unit, "--closure")
    assert "| тест-ид |" in report
    assert "pytest tests/test_unit.py::test_alpha" in report


def test_closure_full_fixture_writes_closure_table(tmp_path: Path):
    """spec: docs/plans/formal-convergence.md#Г9 — Г9: закрытая фикстура
    даёт 00-closure.md с таблицей «пункт → критерий → артефакт», exit 0."""
    unit = _unit(tmp_path)
    _close(unit)
    result = _run(_args(unit, "--closure"))
    assert result.returncode == 0, result.stderr
    report = _report(unit, "--closure")
    assert "нарушений нет" in report
    assert "| пункт | критерий | артефакт |" in report
    assert "| Г1 | К1.1 | tickets/unit/01-evidence/a.txt |" in report
    assert "| Г2 | К2.1 | tickets/unit/02-evidence/b.txt |" in report


def test_contract_refusals_exit_2(tmp_path: Path):
    """spec: docs/plans/formal-convergence.md#Г4 — Г4: отказ контракта —
    именованный отказ: stderr, exit 2, stdout пустой."""
    unit = _unit(tmp_path)
    missing_spec = _run(["--check", "--spec", str(tmp_path / "absent.md"),
                         "--tickets", str(unit["tickets"])])
    assert missing_spec.returncode == 2
    assert missing_spec.stdout == ""
    assert missing_spec.stderr.strip()

    missing_tickets = _run(["--check", "--spec", str(unit["spec"]),
                            "--tickets", str(tmp_path / "absent")])
    assert missing_tickets.returncode == 2
    assert missing_tickets.stdout == ""
    assert "каталог тикетов" in missing_tickets.stderr

    unknown_mode = _run(["--bogus", "--spec", str(unit["spec"]),
                         "--tickets", str(unit["tickets"])])
    assert unknown_mode.returncode == 2
    assert unknown_mode.stdout == ""


def test_process_state_in_gotovo_reds(tmp_path: Path):
    """spec: docs/plans/dry-contract.md#Г5 — Г5: процессное состояние и
    дата в пункте «Готово» краснят категорией «гигиена»; дата краснит и без
    процессной фразы; пункт несёт ровно одну строку «Доказательство:» —
    ноль и две краснят. Чистый юнит зелёный."""
    unit = _unit(tmp_path)
    clean = _run(_args(unit, "--check"))
    assert clean.returncode == 0, _report(unit, "--check")

    _edit(unit["spec"], "Наблюдаемое состояние.",
          "Исполнение впереди, тикеты приняты 2026-12-08.")
    result = _run(_args(unit, "--check"))
    assert result.returncode == 1, result.stdout
    report = _report(unit, "--check")
    assert "| гигиена |" in report
    assert "2026-12-08" in report
    assert "Исполнение впереди, приняты" in report

    dates = tmp_path / "date"
    dates.mkdir()
    unit = _unit(dates)
    _edit(unit["spec"], "Наблюдаемое состояние.", "Пункт закрыт 2026-12-08.")
    result = _run(_args(unit, "--check"))
    assert result.returncode == 1, result.stdout
    report = _report(unit, "--check")
    assert "дата в пункте «Критерии готовности»: 2026-12-08" in report
    assert "процессное состояние" not in report

    zero = tmp_path / "proof-zero"
    zero.mkdir()
    unit = _unit(zero)
    _edit(unit["spec"],
          "  Доказательство: pytest tests/test_unit.py::test_alpha.\n", "")
    result = _run(_args(unit, "--check"))
    assert result.returncode == 1, result.stdout
    assert "строк «Доказательство:» — 0" in _report(unit, "--check")

    doubled = tmp_path / "proof-two"
    doubled.mkdir()
    unit = _unit(doubled)
    _edit(unit["spec"],
          "  Доказательство: pytest tests/test_unit.py::test_beta.",
          "  Доказательство: pytest tests/test_unit.py::test_beta.\n"
          "  Доказательство: pytest tests/test_unit.py::test_alpha.")
    result = _run(_args(unit, "--check"))
    assert result.returncode == 1, result.stdout
    assert "строк «Доказательство:» — 2" in _report(unit, "--check")


def test_blank_line_inside_gotovo_item_keeps_proof(tmp_path: Path):
    """target: 01 review P2 — пустая строка внутри пункта «Готово» не рвёт
    пункт: строка «Доказательство:» с отступом остаётся его частью, гигиена
    не даёт ложного нуля."""
    unit = _unit(tmp_path)
    _edit(unit["spec"],
          "Наблюдаемое состояние.\n"
          "  Доказательство: pytest tests/test_unit.py::test_alpha.",
          "Наблюдаемое состояние.\n\n"
          "  Доказательство: pytest tests/test_unit.py::test_alpha.")
    result = _run(_args(unit, "--check"))
    assert result.returncode == 0, _report(unit, "--check")


def test_blockers_word_with_comment_is_no_edge(tmp_path: Path):
    """spec: docs/plans/formal-convergence.md#Г4 — рёбра объявляет
    строка «Блокеры:»: слово «нет» с комментарием — отсутствие рёбер
    (реальный формат тикета 01 юнита formal-convergence)."""
    unit = _unit(tmp_path)
    _edit(unit["tickets"] / "01-alpha.md", "Блокеры: нет.",
          "Блокеры: нет (базовый коммит).")
    result = _run(_args(unit, "--check"))
    assert result.returncode == 0, result.stdout
    assert "нарушений нет" in _report(unit, "--check")


def test_output_is_utf8_in_the_c_locale(tmp_path: Path):
    """target: cli-utf8 — вывод валидатора в UTF-8 независимо от локали:
    кириллица не крашит прогон в C-локали без PYTHONUTF8."""
    unit = _unit(tmp_path)
    result = _run(_args(unit, "--check"),
                  env={"LC_ALL": "C", "PYTHONUTF8": "0",
                       "PYTHONIOENCODING": "ascii"})
    assert result.returncode == 0, result.stderr
    assert "нарушений нет" in result.stdout


def test_criteria_validator_accepts_both_section_names(tmp_path: Path):
    """spec: docs/plans/plan-format.md#Г1 — Г1: имя проверяемой спеки —
    «Критерии готовности»; парсер критериев узнаёт оба имени, старые
    фикстуры сохраняют «Готово»."""
    for name, heading in (("old", "## Готово"),
                          ("new", "## Критерии готовности")):
        root = tmp_path / name
        root.mkdir()
        unit = _unit(root)
        spec_text = unit["spec"].read_text("utf-8")
        assert "## Готово" in spec_text
        unit["spec"].write_text(spec_text.replace("## Готово", heading, 1),
                                "utf-8")
        result = _run(_args(unit, "--check"))
        assert result.returncode == 0, result.stdout + result.stderr
        assert "нет пунктов" not in result.stdout


def test_spec_item_without_id_reddens_form(tmp_path: Path):
    """spec: docs/plans/formal-convergence.md#Г4 — Г4: пункт «Готово» без
    ID не выпадает молча, а даёт нарушение формы; упоминание Г<n> в
    продолжении пункта ID не подменяет."""
    unit = _unit(tmp_path)
    _edit(unit["spec"], "## Рамки",
          "- **пункт без ID.** Смотри Г2 выше.\n\n## Рамки")
    result = _run(_args(unit, "--check"))
    assert result.returncode == 1
    report = _report(unit, "--check")
    assert "| форма |" in report
    assert "пункт «Критерии готовности» без ID" in report


def test_foreign_slug_artifact_reddens_artifact(tmp_path: Path):
    """spec: docs/plans/formal-convergence.md#Г4 — Г4: evidence чужого
    юнита не закрывает критерий."""
    unit = _unit(tmp_path)
    _edit(unit["tickets"] / "01-alpha.md",
          "`tickets/unit/01-evidence/a.txt`",
          "`tickets/other/01-evidence/a.txt`")
    result = _run(_args(unit, "--check"))
    assert result.returncode == 1
    assert "| артефакт |" in _report(unit, "--check")


def test_named_output_fails_closure_evidence(tmp_path: Path):
    """spec: docs/plans/formal-convergence.md#Г9 — Г9: машинное закрытие
    требует evidence-файл, названный вывод её не заменяет."""
    unit = _unit(tmp_path)
    _close(unit)
    _edit(unit["tickets"] / "01-alpha.md",
          "`tickets/unit/01-evidence/a.txt`", "`вывод pytest`")
    result = _run(_args(unit, "--closure"))
    assert result.returncode == 1
    assert "| закрытие |" in _report(unit, "--closure")


def test_malformed_criterion_id_reddens_form(tmp_path: Path):
    """spec: docs/plans/formal-convergence.md#Г4 — Г4: строка таблицы с
    кривым ID критерия — нарушение формы, а не молчаливый пропуск."""
    unit = _unit(tmp_path)
    _edit(unit["tickets"] / "01-alpha.md", "| К1.1 | Г1 |", "| К1 | Г1 |")
    result = _run(_args(unit, "--check"))
    assert result.returncode == 1
    assert "| форма |" in _report(unit, "--check")


def test_duplicate_ticket_numbers_are_refused(tmp_path: Path):
    """spec: docs/plans/delegation-presets.md#Г4 — Г4: два файла с одним
    номером тикета (001 и 01 — один номер) краснят форму, а не молча
    схлопываются в один тикет."""
    unit = _unit(tmp_path)
    duplicate = TICKET_01.replace("# Тикет 01 — альфа", "# Тикет 001 — дубль альфы")
    (unit["tickets"] / "001-alpha.md").write_text(duplicate, "utf-8")
    result = _run(_args(unit, "--check"))
    assert result.returncode == 1, result.stdout
    report = _report(unit, "--check")
    assert "| форма |" in report
    assert "дубль номера тикета" in report
    assert "001-alpha.md" in report
    assert "01-alpha.md" in report


# --- ticket boundary and separate UI scenario (specialist-roles-flow 01) ---

UI_SCENARIO = """\
# UI-сценарий тикета 01 — альфа

## Окружение

Локальная страница.

## Пункты

| Пункт | Шаги | Ожидание | Недопустимо |
|---|---|---|---|
| 1 | Нажать кнопку | Ответ показан | Пустая страница |

## Принятые расхождения

нет.
"""


def _interface_unit(tmp_path: Path) -> dict:
    """A unit whose ticket names an interface surface."""
    unit = _unit(tmp_path)
    _edit(unit["spec"], "### Интерфейсные поверхности\n\nнет.",
          "### Интерфейсные поверхности\n\n- `POST /api/run`.")
    _edit(unit["tickets"] / "01-alpha.md",
          "- Интерфейсные поверхности: нет.",
          "- Интерфейсные поверхности: `POST /api/run`.")
    return unit


def test_boundary_sections_and_ui_scenario(tmp_path: Path):
    """spec: docs/plans/specialist-roles-flow.md#Г1 — валидатор требует
    разделы «Архитектурные границы» и «Интерфейсные поверхности» в спеке
    и раздел «Граница» в тикете; при непустых интерфейсных поверхностях
    требует `NN-ui-scenario.md` с разделами «Окружение», «Пункты» и
    «Принятые расхождения» и колонками «Пункт», «Шаги», «Ожидание»,
    «Недопустимо»; при значении «нет» сценарий не требуется и не
    допускается; `NN-ui-scenario.md` не считается тикетом и не даёт дубль
    номера; шесть полей, вид и формы проверок сохранены."""
    clean = _unit(tmp_path / "clean")
    result = _run(_args(clean, "--check"))
    assert result.returncode == 0, _report(clean, "--check")
    assert "нарушений нет" in _report(clean, "--check")

    missing_architecture = _unit(tmp_path / "missing-architecture")
    _edit(missing_architecture["spec"],
          "### Архитектурные границы", "### Границы")
    result = _run(_args(missing_architecture, "--check"))
    assert result.returncode == 1, result.stdout
    report = _report(missing_architecture, "--check")
    assert "| граница |" in report
    assert "Архитектурные границы" in report

    missing_surfaces = _unit(tmp_path / "missing-surfaces")
    _edit(missing_surfaces["spec"],
          "### Интерфейсные поверхности\n\nнет.", "")
    result = _run(_args(missing_surfaces, "--check"))
    assert result.returncode == 1, result.stdout
    report = _report(missing_surfaces, "--check")
    assert "| граница |" in report
    assert "Интерфейсные поверхности" in report

    missing_boundary = _unit(tmp_path / "missing-boundary")
    _edit(missing_boundary["tickets"] / "01-alpha.md",
          "## Граница", "## Рамки")
    result = _run(_args(missing_boundary, "--check"))
    assert result.returncode == 1, result.stdout
    report = _report(missing_boundary, "--check")
    assert "| граница |" in report
    assert "Граница" in report

    heading_tail = _unit(tmp_path / "heading-tail")
    _edit(heading_tail["tickets"] / "01-alpha.md",
          "## Граница", "## Граница лишняя")
    result = _run(_args(heading_tail, "--check"))
    assert result.returncode == 1, result.stdout
    assert "нет раздела «Граница»" in _report(heading_tail, "--check")

    interface = _interface_unit(tmp_path / "interface")
    result = _run(_args(interface, "--check"))
    assert result.returncode == 1, result.stdout
    report = _report(interface, "--check")
    assert "| граница |" in report
    assert "01-ui-scenario.md" in report

    scenario = interface["tickets"] / "01-ui-scenario.md"
    scenario.write_text(UI_SCENARIO, "utf-8")
    result = _run(_args(interface, "--check"))
    assert result.returncode == 0, _report(interface, "--check")
    report = _report(interface, "--check")
    assert "нарушений нет" in report
    assert "дубль номера тикета" not in report

    for heading in ("## Окружение", "## Пункты", "## Принятые расхождения"):
        scenario.write_text(UI_SCENARIO.replace(heading, "## Заголовок"),
                            "utf-8")
        result = _run(_args(interface, "--check"))
        assert result.returncode == 1, (heading, result.stdout)
        assert heading[3:] in _report(interface, "--check")

    for column in ("Пункт", "Шаги", "Ожидание", "Недопустимо"):
        scenario.write_text(
            UI_SCENARIO.replace(f"| {column} |", "| Колонка |", 1), "utf-8")
        result = _run(_args(interface, "--check"))
        assert result.returncode == 1, (column, result.stdout)
        assert column in _report(interface, "--check")

    scenario.write_text(UI_SCENARIO, "utf-8")

    unexpected = _unit(tmp_path / "unexpected")
    (unexpected["tickets"] / "01-ui-scenario.md").write_text(
        UI_SCENARIO, "utf-8")
    result = _run(_args(unexpected, "--check"))
    assert result.returncode == 1, result.stdout
    report = _report(unexpected, "--check")
    assert "| граница |" in report
    assert "неинтерфейсного" in report

    fields = _unit(tmp_path / "fields")
    _edit(fields["tickets"] / "01-alpha.md",
          "| ID | проверяет | вид | артефакт | проверка | ожидание |\n"
          "|---|---|---|---|---|---|",
          "| ID | проверяет | артефакт | проверка | ожидание |\n"
          "|---|---|---|---|---|")
    _edit(fields["tickets"] / "01-alpha.md", "| Г1 | `spec` |", "| Г1 |")
    result = _run(_args(fields, "--check"))
    assert result.returncode == 1, result.stdout
    report = _report(fields, "--check")
    assert "| форма |" in report
    assert "ячеек 5, ожидается 6" in report

    kind = _unit(tmp_path / "kind")
    _edit(kind["tickets"] / "01-alpha.md",
          "| К1.1 | Г1 | `spec` |", "| К1.1 | Г1 | `unknown` |")
    result = _run(_args(kind, "--check"))
    assert result.returncode == 1, result.stdout
    report = _report(kind, "--check")
    assert "| вид |" in report
    assert "неизвестный вид" in report

    form = _unit(tmp_path / "form")
    _edit(form["tickets"] / "01-alpha.md",
          "`pytest tests/test_unit.py::test_alpha`", "`run`")
    result = _run(_args(form, "--check"))
    assert result.returncode == 1, result.stdout
    assert "| форма |" in _report(form, "--check")


@pytest.mark.parametrize("value", (
    "нет.", "нет. Продукт без интерфейса.", "Нет", "НЕТ",
))
def test_surfaces_absent_forms(validator, value: str):
    """spec: docs/plans/specialist-roles-flow.md#Г1 — значение «нет»
    с хвостом-комментарием и в любом регистре означает отсутствие
    поверхностей."""
    assert validator._surfaces_absent(value)


def test_interface_surfaces_is_anchored_and_case_insensitive(validator):
    """spec: docs/plans/specialist-roles-flow.md#Г1 — поле «Интерфейсные
    поверхности» — строка с необязательным буллитом; текстовое упоминание
    в середине строки полем не считается."""
    for line in (
        "- Интерфейсные поверхности: `POST /api/run`",
        "* интерфейсные поверхности: нет.",
        "ИНТЕРФЕЙСНЫЕ ПОВЕРХНОСТИ: нет.",
    ):
        assert validator._interface_surfaces(line) is not None, line
    assert validator._interface_surfaces(
        "Примечание: Интерфейсные поверхности: нет.") is None
