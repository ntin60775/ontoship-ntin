"""assertion-diff: сохранность контракта спеки при вычистке.

Инструмент читает базис «до» из коммита и действующий текст из рабочего
дерева, извлекает утверждения контрактной зоны и применённых приписок и
сравнивает покрытие слов. Здесь три вещи: инструмент извлекает и
сравнивает (К5.1), сеяные пробы — потеря краснеет, переформулировка без
потери проходит (К5.2), строка выведения убирает клаузу из базиса, а
неприменимая строка — отказ контракта. Плюс нулевой скан хроники по
корпусу партий A и B (К5.5, К6.2) с сеяной негативной пробой, и
сохранность пометок вытеснения партии B (К6.4).
"""
from __future__ import annotations

import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
TOOL = REPO / "skills" / "to-tickets" / "assertion_diff.py"
VALIDATOR = REPO / "skills" / "to-tickets" / "validate_criteria.py"
ISO_DATE_RE = re.compile(r"\b20\d{2}-\d{2}-\d{2}\b")


def _validator():
    """Валидатор Г5 по пути: регекс процессного состояния — один носитель."""
    spec = importlib.util.spec_from_file_location("validate_criteria", VALIDATOR)
    module = importlib.util.module_from_spec(spec)
    sys.modules["validate_criteria"] = module
    spec.loader.exec_module(module)
    return module


_G5 = _validator()
PROCESS_STATE_RE = _G5.PROCESS_STATE_RE
QUOTED_RE = _G5.QUOTED_RE

# Партия A вычистки dry-contract (Г7): спеки с приписками.
BATCH_A = (
    "review-output",
    "deliver",
    "review-config",
    "standards-autoship",
    "formal-convergence",
    "evidence-verification",
    "critic-canon",
    "continue-removal",
    "review-loose-ends",
)

# Партия B вычистки dry-contract (Г7): оставшиеся закрытые спеки без приписок.
BATCH_B = (
    "bundle-references",
    "canon-section-in-bundles",
    "core-kb",
    "core-team-boundaries",
    "critic-consilium",
    "install-dry-run",
    "kb-scope",
    "onto-doc",
    "plan-gate-ask",
    "registry-source",
    "role-registry",
    "ship-isolation",
    "to-tickets-agent",
    "understanding-check",
    "workflow-skills",
)

# Вытесненные/архивные спеки: не переписываются, пометка сохраняется,
# в корпус нулевого скана не входят (Г7).
DISPLACED = ("entry-and-continuity", "review-slices", "dsh-adaptation",
             "harness-agnostic")
# Спека самого юнита: закрывается вместе с юнитом и с этого момента входит
# в корпус нулевого скана — иначе закрытая спека жила бы вне правила Г7.
SELF_UNIT = "dry-contract"
# Юниты, закрытые после партий A и B: их спеки входят в корпус
# нулевого скана тем же правилом.
LATER_CLOSED = ("delegation-presets", "delegation-roles", "core-roles-count", "pytest-corpus", "chairman-role", "upgrade-engine", "worker-route-high", "ask-question-readability", "plan-format", "upgrade-package-kinds", "orchestrator-role", "operator-text", "roles-layout-live-source", "cli-utf8", "norm-fixes", "layouts-panel-creation", "orchestrator-supervision", "utr-adoption", "post-merge-review", "invariant-marker-sources")
DISPLACEMENT_MARKS = ("> **Заменено.**", "> Superseded:")

BEFORE = """---
node_type: plan
title: проба
---

# проба

## Цель

Цель в базис не входит.

## Решения

| # | решение | принято | альтернатива |
|---|---|---|---|
| 1 | Проводник одноразовый, находки собираются в один отчёт | оператор, ask 2026-11-01 | общий список |

## Готово

- **Г1 — первый пункт.** Инструмент читает базис из коммита и действующий
  текст из рабочего дерева; потеря утверждения краснит прогон. —
  носитель: контрактный тест.
- **Г2 — второй пункт.** Строка выведения убирает клаузу из базиса, а
  неприменимая строка — отказ контракта. Доказательство: прогон пробы.

## Рамки

- Скоуп пробы: только контрактная зона.

## Ограничения

- Конвейер слияния блокируется меткой «красный-стоп», обхода нет.

## Ревизия 2026-11-02 — приписка

Приписка: подмена маршрута запрещена, стоп и вопрос оператору.

## Тикеты

- 01 проба.
"""

AFTER_LOSS = BEFORE.replace(
    "- **Г2 — второй пункт.** Строка выведения убирает клаузу из базиса, а\n"
    "  неприменимая строка — отказ контракта. Доказательство: прогон пробы.\n",
    "")

AFTER_REFORMULATED = """---
node_type: plan
title: проба
---

# проба

## Цель

Цель в базис не входит.

## Решения

| # | решение | кто | альтернатива |
|---|---|---|---|
| 1 | Находки собираются в один отчёт: проводник одноразовый | оператор | общий список |

## Готово

- **Г1 — первый пункт.** Действующий текст читается из рабочего дерева, а
  базис — из коммита.
- **Г1, продолжение.** Потеря утверждения краснит прогон. Носитель:
  контрактный тест.
- **Г2 — второй пункт.** Неприменимая строка выведения — отказ контракта;
  строка выведения убирает клаузу из базиса.

## Рамки

- Только контрактная зона — скоуп пробы.

## Ограничения

- Подмена маршрута запрещена, стоп и вопрос оператору.
- Конвейер слияния блокируется меткой «красный-стоп»: обхода нет.
"""

# Та же переформулировка без уникальной клаузы: контроль для выведения —
# без строки выведения это потеря, со строкой — сохранность.
AFTER_SUBTRACTED = AFTER_REFORMULATED.replace(
    "- Конвейер слияния блокируется меткой «красный-стоп»: обхода нет.\n", "")


def _git(args: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True,
                          text=True, encoding="utf-8")


def _repo_with_base(tmp_path: Path, text: str) -> Path:
    """Репозиторий с одним коммитом базиса: `git show HEAD:спека` работает."""
    spec = tmp_path / "docs" / "plans" / "probe.md"
    spec.parent.mkdir(parents=True)
    spec.write_text(text, "utf-8")
    assert _git(["init", "-q"], tmp_path).returncode == 0
    assert _git(["add", "-A"], tmp_path).returncode == 0
    assert _git(["-c", "user.name=t", "-c", "user.email=t@e",
                 "commit", "-qm", "base"], tmp_path).returncode == 0
    return tmp_path


def _run(repo: Path, *args: str, seed: str = "") -> subprocess.CompletedProcess:
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    if seed:
        env["PYTHONHASHSEED"] = seed
    return subprocess.run(
        [sys.executable, str(TOOL), "--before", "HEAD", *args],
        cwd=repo, capture_output=True, text=True, encoding="utf-8", env=env)


@pytest.fixture()
def tool():
    """Инструмент, импортированный по пути (как движок и валидатор)."""
    spec = importlib.util.spec_from_file_location("assertion_diff", TOOL)
    module = importlib.util.module_from_spec(spec)
    sys.modules["assertion_diff"] = module
    try:
        spec.loader.exec_module(module)
        yield module
    finally:
        sys.modules.pop("assertion_diff", None)


def test_extract_and_compare_contract(tool, tmp_path):
    """spec: docs/plans/dry-contract.md#Г7 (К5.1) — инструмент извлекает
    утверждения контрактной зоны с приписками и сравнивает базис до с
    действующим текстом; на базе красный (файла инструмента нет)."""
    units = tool.extract_units(BEFORE)
    texts = [unit.text for unit in units]
    assert any("Проводник одноразовый" in text for text in texts), texts
    assert any(text.startswith("Г1") or "первый пункт" in text for text in texts)
    assert any("красный-стоп" in text for text in texts)
    # Приписка — применённая клауза: в базисе; «Цель» и «Тикеты» — нет.
    assert any("подмена маршрута запрещена" in text for text in texts)
    assert not any("Цель в базис" in text for text in texts)
    assert not any("01 проба" in text for text in texts)
    # Придатки и даты в единицу не входят.
    assert not any("носитель:" in text.lower() for text in texts)
    assert not any(ISO_DATE_RE.search(text) for text in texts)

    repo = _repo_with_base(tmp_path, BEFORE)
    (repo / "docs" / "plans" / "probe.md").write_text(AFTER_REFORMULATED, "utf-8")
    green = _run(repo, "docs/plans/probe.md")
    assert green.returncode == 0, green.stdout + green.stderr
    assert "потери утверждений: нет" in green.stdout


def test_contract_section_reads_both_names(tool):
    """spec: docs/plans/plan-format.md#Г1 — Г1: assertion-diff узнаёт раздел
    под обоими именами — «Критерии готовности» и старым «Готово»."""
    new = tool.extract_units(
        BEFORE.replace("## Готово", "## Критерии готовности", 1))
    texts = [unit.text for unit in new]
    assert any(text.startswith("Г1") and "первый пункт" in text
               for text in texts), texts
    assert any(text.startswith("Г2") and "второй пункт" in text
               for text in texts), texts


def test_seeded_loss_reddens_and_reformulation_passes(tmp_path):
    """spec: docs/plans/dry-contract.md#Г7 (К5.2) — сеяная негативная проба:
    потеря утверждения краснеет; позитивная: переформулировка без потери
    проходит."""
    repo = _repo_with_base(tmp_path, BEFORE)
    spec = repo / "docs" / "plans" / "probe.md"

    spec.write_text(AFTER_LOSS, "utf-8")
    red = _run(repo, "docs/plans/probe.md")
    assert red.returncode == 1, red.stdout + red.stderr
    assert "Г2" in red.stdout and "второй пункт" in red.stdout
    assert "потери утверждений: есть" in red.stdout

    spec.write_text(AFTER_REFORMULATED, "utf-8")
    green = _run(repo, "docs/plans/probe.md")
    assert green.returncode == 0, green.stdout + green.stderr


def test_subtract_drops_a_clause_and_unused_rule_is_a_contract_error(tmp_path):
    """spec: docs/plans/dry-contract.md#Г7 — суперсесированная клауза
    выводится из базиса строкой выведения; строка, не совпавшая ни с одной
    единицей, — отказ контракта (молчаливое выведение ослабляло бы базис)."""
    repo = _repo_with_base(tmp_path, BEFORE)
    spec = repo / "docs" / "plans" / "probe.md"
    spec.write_text(AFTER_SUBTRACTED, "utf-8")
    control = _run(repo, "docs/plans/probe.md")
    assert control.returncode == 1, "без выведения клауза должна краснеть"
    rules = repo / "subtract.txt"
    rules.write_text("docs/plans/probe.md :: text :: "
                     "меткой «красный-стоп»\n", "utf-8")
    green = _run(repo, "--subtract", "subtract.txt", "docs/plans/probe.md")
    assert green.returncode == 0, green.stdout + green.stderr

    rules.write_text("docs/plans/probe.md :: text :: такой клаузы нет\n",
                     "utf-8")
    refused = _run(repo, "--subtract", "subtract.txt", "docs/plans/probe.md")
    assert refused.returncode == 2, refused.stdout + refused.stderr
    assert "не совпало" in refused.stderr

    # Правило, адресованное спеке вне аргументов, — тоже отказ: опечатка
    # пути иначе молча ослабляла бы базис.
    rules.write_text("docs/plans/other.md :: text :: Потеря утверждения\n",
                     "utf-8")
    typo = _run(repo, "--subtract", "subtract.txt", "docs/plans/probe.md")
    assert typo.returncode == 2, typo.stdout + typo.stderr
    assert "нет в аргументах" in typo.stderr


def test_threshold_out_of_range_is_refused(tmp_path):
    """spec: docs/plans/dry-contract.md#Г7 — порог покрытия вне (0, 1] —
    отказ контракта: ноль гасил бы проверку молча."""
    repo = _repo_with_base(tmp_path, BEFORE)
    refused = _run(repo, "--threshold", "0", "docs/plans/probe.md")
    assert refused.returncode == 2, refused.stdout + refused.stderr
    assert "порог покрытия вне" in refused.stderr


def test_loss_report_is_deterministic(tmp_path):
    """spec: docs/plans/dry-contract.md#Г7 — отчёт потери не зависит от
    PYTHONHASHSEED: порядок «потерянных слов» задан, а не взят из set."""
    repo = _repo_with_base(tmp_path, BEFORE)
    spec = repo / "docs" / "plans" / "probe.md"
    spec.write_text(AFTER_LOSS, "utf-8")
    first = repo / "first.md"
    second = repo / "second.md"
    assert _run(repo, "--report", "first.md",
                "docs/plans/probe.md", seed="1").returncode == 1
    assert _run(repo, "--report", "second.md",
                "docs/plans/probe.md", seed="2").returncode == 1
    assert first.read_text("utf-8") == second.read_text("utf-8")


def _body(text: str) -> str:
    """Тело документа без frontmatter."""
    if text.startswith("---"):
        return text.split("---", 2)[2]
    return text


def _gotovo(body: str) -> str:
    match = re.search(r"^## (?:Критерии готовности|Готово)\n(.*?)(?=^## )",
                      body, re.MULTILINE | re.DOTALL)
    return match.group(1) if match else ""


def test_batch_a_has_no_chronicle():
    """spec: docs/plans/dry-contract.md#Г7 (К5.5) — нулевой скан хроники по
    партии A: ни дат в прозе, ни разделов «Ревизия»/«Тикеты», ни процессных
    состояний в «Готово»; предикат — один на оба скана."""
    for slug in BATCH_A:
        text = (REPO / "docs" / "plans" / f"{slug}.md").read_text("utf-8")
        problems = _chronicle_violations(text)
        assert problems == [], f"{slug}: {problems}"


def _chronicle_violations(text: str) -> list[str]:
    """Нарушения жанра спеки: даты в прозе, разделы «Ревизия»/«Тикеты»,
    процессные состояния в «Готово»."""
    body = _body(text)
    problems: list[str] = []
    dates = ISO_DATE_RE.findall(body)
    if dates:
        problems.append(f"даты в прозе: {dates}")
    for pattern, label in ((r"^##\s+Ревизия", "раздел «Ревизия»"),
                           (r"^##\s+Тикеты", "раздел «Тикеты»")):
        if re.search(pattern, body, re.MULTILINE):
            problems.append(label)
    # Скобки-«ёлочки» — упоминание правила, а не строка доказательства:
    # тем же приёмом живёт валидатор Г5.
    prose = QUOTED_RE.sub("", _gotovo(body))
    states = PROCESS_STATE_RE.findall(prose)
    if states:
        problems.append(f"процессное состояние в «Готово»: {states}")
    return problems


def _cleanable_specs(root: Path) -> list[str]:
    """Закрытые спеки, которые вычищаются: unit: done минус вытесненные."""
    slugs: list[str] = []
    for path in sorted((root / "docs" / "plans").glob("*.md")):
        text = path.read_text("utf-8")
        front = text.split("---", 2)[1] if text.startswith("---") else ""
        if re.search(r"^unit:\s*done\s*$", front, re.MULTILINE) is None:
            continue
        if re.search(r"^status:\s*archived\s*$", front, re.MULTILINE):
            continue
        # Частичная пометка «Заменено» есть и у вычищенных спек партии A —
        # корпус режет только полный список вытесненных.
        if path.stem in DISPLACED:
            continue
        slugs.append(path.stem)
    return slugs


def test_cleanable_specs_have_no_chronicle():
    """spec: docs/plans/dry-contract.md#Г7 (К6.2) — общий нулевой скан по
    ВСЕМ вычищаемым спекам (партии A и B); вытесненные/архивные в корпус не
    входят и своим текстом скан не краснят."""
    corpus = _cleanable_specs(REPO)
    # Корпус — ровно обе партии плюс спека закрытого юнита: вытесненные в
    # него не попадают по build.
    assert set(corpus) == set(BATCH_A) | set(BATCH_B) | {SELF_UNIT} | set(LATER_CLOSED), corpus
    bad = {slug: _chronicle_violations(
               (REPO / "docs" / "plans" / f"{slug}.md").read_text("utf-8"))
           for slug in corpus}
    bad = {slug: problems for slug, problems in bad.items() if problems}
    assert bad == {}, bad


def test_chronicle_scan_reddens_on_seeded_prose(tmp_path):
    """spec: docs/plans/dry-contract.md#Г7 (К6.2) — негативная проба скана:
    посев даты, раздела «Ревизия» и процессного состояния в «Готово» краснит
    тот же предикат, что читает корпус; чистая спека проходит."""
    plans = tmp_path / "docs" / "plans"
    plans.mkdir(parents=True)
    clean = plans / "clean.md"
    clean.write_text("""---
unit: done
---

# clean

## Готово

- **Г1.** Пункт без хроники.
""", "utf-8")
    assert _chronicle_violations(clean.read_text("utf-8")) == []

    seeded = plans / "seeded.md"
    seeded.write_text("""---
unit: done
---

# seeded

История правки 2026-12-08 в прозе.

## Готово

- **Г1.** Нарезка пройдена, исполнение впереди.

## Тикеты

- 01 проба.

## Ревизия 2026-12-08

Приписка.
""", "utf-8")
    problems = _chronicle_violations(seeded.read_text("utf-8"))
    categories = [problem.split(":")[0] for problem in problems]
    assert categories == ["даты в прозе", "раздел «Ревизия»",
                          "раздел «Тикеты»",
                          "процессное состояние в «Готово»"], problems


def test_displaced_specs_keep_marks_and_stay_out_of_corpus():
    """spec: docs/plans/dry-contract.md#Г7 (К6.4) — пометка вытеснения на
    месте у обеих вытесненных спек; в корпус вычистки они не входят по
    построению `_cleanable_specs` (там же проверка корпуса)."""
    for slug in DISPLACED:
        text = (REPO / "docs" / "plans" / f"{slug}.md").read_text("utf-8")
        assert any(mark in text for mark in DISPLACEMENT_MARKS), slug
