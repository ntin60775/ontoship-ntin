"""The specialist-roles-flow transition package (specialist-roles-flow 01).

The package finds active consumer units that do not carry the new boundary
sections, tickets without «Граница» and interface tickets without a UI
scenario, prints their paths and exits 1. It never rewrites the spec, ticket
or scenario. A full engine run on a temporary consumer stops after the supply,
rejects uncommitted manual edits on ``--resume`` and resumes after the
commit; ``--abort`` after that commit does not roll the run back.

spec: docs/plans/specialist-roles-flow.md#Г8 — пакет kind migrate, активные
      юниты без разделов и тикеты без границы; поставка ядра идёт до пакета,
      ручные правки, коммит и apply --resume, --abort после коммита не
      откатывает
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
PACKAGE = REPO / "upgrade" / "packages" / "specialist-roles-flow"
SCRIPT = PACKAGE / "apply.sh"
MANIFEST = PACKAGE / "manifest.yaml"
ENGINE = REPO / "upgrade" / "engine"
PLUGIN_PACKAGE = REPO / "plugins" / "dsh-ontoship" / "package.json"

LEDGER = """\
schema: ontoship-ledger/1
base: v1.0.0
versions:
  - version: v1.0.0
    tag: v1.0.0
    packages: [specialist-roles-flow]
"""

INSTALL = """\
#!/usr/bin/env bash
set -euo pipefail
mkdir -p "$UPGRADE_CONSUMER/.agents/skills"
cp -R "$UPGRADE_PRODUCER/skills/." "$UPGRADE_CONSUMER/.agents/skills/"
"""

SPEC_OLD = """\
---
node_type: plan
title: alpha — старый активный юнит
status: active
unit: open
---

# alpha

## Цель

Старый юнит без разделов границ.

## Критерии готовности

- **Г1 — Проверка.** Доказательство.

## Рамки

- Старые рамки.

## Ограничения

- Ограничение.
"""

SPEC_DONE = SPEC_OLD.replace("unit: open", "unit: done").replace(
    "# alpha", "# beta").replace("Старый юнит без разделов границ.",
                                 "Закрытый юнит без разделов границ.")


def _boundary(surfaces: str) -> str:
    return (
        "## Граница\n\n"
        "- Ответственность: тикет юнита.\n"
        "- Разрешённые связи: только тесты.\n"
        "- Общие части: нет.\n"
        f"- Интерфейсные поверхности: {surfaces}.\n\n")


TICKET_OLD = """\
# 01 — старый тикет

Блокеры: нет.

## Демо-путь

Показываю артефакт.

## Критерии приёмки

| ID | проверяет | вид | артефакт | проверка | ожидание |
|---|---|---|---|---|---|
| К1.1 | Г1 | `spec` | `tickets/alpha/01-evidence/a.log` | `pytest tests/test_alpha.py::test_a` | падает на базовом коммите; exit 0 |
"""

TICKET_UI = """\
# 02 — интерфейсный тикет

Блокеры: нет.

""" + _boundary("`POST /api/run`") + """\
## Демо-путь

Показываю страницу.

## Критерии приёмки

| ID | проверяет | вид | артефакт | проверка | ожидание |
|---|---|---|---|---|---|
| К2.1 | Г1 | `spec` | `tickets/alpha/02-evidence/b.log` | `pytest tests/test_alpha.py::test_b` | падает на базовом коммите; exit 0 |
"""

UI_SCENARIO = """\
# UI-сценарий тикета 02 — интерфейсный тикет

## Окружение

Локальная страница.

## Пункты

| Пункт | Шаги | Ожидание | Недопустимо |
|---|---|---|---|
| 1 | Нажать кнопку | Ответ показан | Пустая страница |

## Принятые расхождения

нет.
"""


def _consumer(root: Path, *, with_scenario: bool = False) -> Path:
    plans = root / "docs" / "plans"
    plans.mkdir(parents=True)
    (plans / "alpha.md").write_text(SPEC_OLD, "utf-8")
    (plans / "beta.md").write_text(SPEC_DONE, "utf-8")
    tickets = root / "tickets" / "alpha"
    tickets.mkdir(parents=True)
    (tickets / "01-old.md").write_text(TICKET_OLD, "utf-8")
    (tickets / "02-ui.md").write_text(TICKET_UI, "utf-8")
    (tickets / "00-projection-report.md").write_text(
        "# Запись гейта проекций\n", "utf-8")
    (tickets / "00-logic-report.md").write_text(
        "# Запись гейта логики\n", "utf-8")
    closed = root / "tickets" / "beta"
    closed.mkdir(parents=True)
    (closed / "01-closed.md").write_text(TICKET_OLD, "utf-8")
    if with_scenario:
        (tickets / "02-ui-scenario.md").write_text(UI_SCENARIO, "utf-8")
    return root


def _run(consumer: Path) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ, UPGRADE_PRODUCER=str(REPO),
               UPGRADE_CONSUMER=str(consumer))
    return subprocess.run(["bash", str(SCRIPT), "check", str(consumer)],
                          capture_output=True, text=True, encoding="utf-8",
                          env=env)


def _fix(consumer: Path) -> None:
    spec = consumer / "docs" / "plans" / "alpha.md"
    text = spec.read_text("utf-8")
    spec.write_text(text.replace(
        "## Рамки\n\n- Старые рамки.\n",
        "## Рамки\n\n### Архитектурные границы\n\n"
        "Группы изменений: одна. Владельцы ответственности: контракт юнита.\n"
        "Разрешённые связи: только тесты. Общие части: нет.\n\n"
        "### Интерфейсные поверхности\n\nнет.\n", 1), "utf-8")
    old = consumer / "tickets" / "alpha" / "01-old.md"
    text = old.read_text("utf-8")
    old.write_text(text.replace(
        "Блокеры: нет.\n\n",
        "Блокеры: нет.\n\n" + _boundary("нет"), 1), "utf-8")
    (consumer / "tickets" / "alpha" / "02-ui-scenario.md").write_text(
        UI_SCENARIO, "utf-8")


def test_package_transition(tmp_path: Path) -> None:
    """spec: docs/plans/specialist-roles-flow.md#Г8 — пакет находит старый
    активный юнит, тикет без границы и интерфейсный тикет без сценария,
    печатает пути и даёт код 1; исправленный юнит даёт 0; закрытый юнит не
    проверяется; спеки, тикеты и сценарии не изменены."""
    assert PACKAGE.is_dir(), "пакет specialist-roles-flow отсутствует"
    manifest = MANIFEST.read_text("utf-8")
    for needle in ("id: specialist-roles-flow", "kind: migrate",
                   "applies_when: []", "on_inapplicable: stop",
                   'apply.sh" check', "evidence: upgrade/packages/"
                   "specialist-roles-flow/apply.sh"):
        assert needle in manifest, needle

    consumer = _consumer(tmp_path / "consumer")
    before = {path: path.read_bytes()
              for path in consumer.rglob("*") if path.is_file()}

    result = _run(consumer)
    assert result.returncode == 1, result.stdout + result.stderr
    assert "docs/plans/alpha.md" in result.stdout
    assert "tickets/alpha/01-old.md" in result.stdout
    assert "tickets/alpha/02-ui.md" in result.stdout
    assert "00-projection-report.md" not in result.stdout
    assert "00-logic-report.md" not in result.stdout
    assert "beta" not in result.stdout
    for phrase in ("ручные правки", "закоммитьте", "upgrade apply --resume",
                   "--abort"):
        assert phrase in result.stderr.lower(), (phrase, result.stderr)
    after = {path: path.read_bytes()
             for path in consumer.rglob("*") if path.is_file()}
    assert after == before

    fixed = _consumer(tmp_path / "fixed", with_scenario=True)
    _fix(fixed)
    before_fixed = {path: path.read_bytes()
                    for path in fixed.rglob("*") if path.is_file()}
    result = _run(fixed)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "docs/plans/alpha.md" not in result.stdout
    assert "00-" not in result.stdout
    after_fixed = {path: path.read_bytes()
                   for path in fixed.rglob("*") if path.is_file()}
    assert after_fixed == before_fixed
    assert (fixed / "tickets" / "alpha" / "02-ui-scenario.md").is_file()

    closed = tmp_path / "closed"
    _consumer(closed)
    (closed / "docs" / "plans" / "alpha.md").unlink()
    result = _run(closed)
    assert result.returncode == 0, result.stdout + result.stderr


def test_unreadable_plan_is_reported(tmp_path: Path) -> None:
    """spec: docs/plans/specialist-roles-flow.md#Г8 — нечитаемый файл
    плана не пропускается как неактивный: путь в выводе и код 1."""
    if not hasattr(os, "geteuid") or os.geteuid() == 0:
        pytest.skip("root читает файл без прав доступа")
    consumer = _consumer(tmp_path / "consumer")
    plan = consumer / "docs" / "plans" / "alpha.md"
    plan.chmod(0)
    try:
        result = _run(consumer)
    finally:
        plan.chmod(0o644)
    assert result.returncode == 1, result.stdout + result.stderr
    assert "docs/plans/alpha.md" in result.stdout


@pytest.mark.parametrize("label", (
    "- Интерфейсные поверхности",
    "* интерфейсные поверхности",
    "ИНТЕРФЕЙСНЫЕ ПОВЕРХНОСТИ",
))
def test_interface_field_bullet_and_case(tmp_path: Path, label: str) -> None:
    """spec: docs/plans/specialist-roles-flow.md#Г8 — поле «Интерфейсные
    поверхности» ищется как строка с необязательным буллитом и без учёта
    регистра, как в валидаторе критериев."""
    consumer = _consumer(tmp_path / "consumer", with_scenario=True)
    _fix(consumer)
    ticket = consumer / "tickets" / "alpha" / "01-old.md"
    text = ticket.read_text("utf-8")
    old = "- Интерфейсные поверхности: нет."
    assert old in text
    ticket.write_text(text.replace(old, f"{label}: нет."), "utf-8")
    result = _run(consumer)
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("value", (
    "нет.",
    "нет. Продукт без интерфейса.",
    "Нет",
    "НЕТ",
))
def test_absent_surfaces_forms(tmp_path: Path, value: str) -> None:
    """spec: docs/plans/specialist-roles-flow.md#Г8 — значение «нет» с
    хвостом и в любом регистре означает отсутствие поверхностей, как в
    `_surfaces_absent` валидатора."""
    consumer = _consumer(tmp_path / "consumer", with_scenario=True)
    _fix(consumer)
    ticket = consumer / "tickets" / "alpha" / "01-old.md"
    text = ticket.read_text("utf-8")
    old = "- Интерфейсные поверхности: нет."
    assert old in text
    ticket.write_text(
        text.replace(old, f"- Интерфейсные поверхности: {value}"), "utf-8")
    result = _run(consumer)
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.fixture(scope="session")
def binary(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Build the engine once; no Go toolchain is a named skip."""
    if shutil.which("go") is None:
        pytest.skip("go-toolchain: go отсутствует в PATH, бинарь не собран")
    target = tmp_path_factory.mktemp("upgrade-bin") / "upgrade"
    subprocess.run(["go", "build", "-o", str(target), "."], cwd=ENGINE,
                   check=True, capture_output=True)
    return target


@pytest.fixture()
def producer(tmp_path: Path) -> Path:
    """A producer checkout whose ledger names the real package."""
    root = tmp_path / "producer"
    (root / "upgrade" / "packages").mkdir(parents=True)
    (root / "upgrade" / "ledger.yaml").write_text(LEDGER, "utf-8")
    (root / "skills" / "init").mkdir(parents=True)
    shutil.copy(REPO / "skills" / "init" / "roles.py",
                root / "skills" / "init" / "roles.py")
    (root / "skills" / "demo").mkdir()
    (root / "skills" / "demo" / "SKILL.md").write_text("# demo\n", "utf-8")
    (root / "scripts").mkdir()
    (root / "scripts" / "install.sh").write_text(INSTALL, "utf-8")
    (root / "scripts" / "install.sh").chmod(0o755)
    (root / "plugins" / "dsh-ontoship").mkdir(parents=True)
    shutil.copy(PLUGIN_PACKAGE,
                root / "plugins" / "dsh-ontoship" / "package.json")
    (root / "upgrade" / "packages" / "specialist-roles-flow").symlink_to(
        PACKAGE)
    subprocess.run(["git", "-C", str(root), "init", "-q"], check=True,
                   capture_output=True)
    return root


def _git(directory: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(directory), *args], check=True,
                   capture_output=True)


def _new_consumer(root: Path) -> Path:
    consumer = _consumer(root / "consumer")
    _git(consumer, "init", "-q")
    _git(consumer, "config", "user.email", "test@example.com")
    _git(consumer, "config", "user.name", "test")
    _git(consumer, "add", "-A")
    _git(consumer, "commit", "-qm", "consumer: старый активный юнит")
    return consumer


def _run_engine(binary: Path, producer: Path, *args: str
                ) -> subprocess.CompletedProcess[str]:
    return subprocess.run([str(binary), *args], cwd=producer,
                          capture_output=True, text=True, encoding="utf-8")


def _resume_briefs(binary: Path, producer: Path,
                   consumer: Path) -> subprocess.CompletedProcess[str]:
    result = _run_engine(binary, producer, "apply", "--consumer", str(consumer))
    for _ in range(9):
        if result.returncode != 4:
            return result
        result = _run_engine(binary, producer, "apply", "--consumer",
                             str(consumer), "--resume")
    raise AssertionError(f"briefs do not end: {result.stdout}")


def test_apply_stops_and_resumes(binary: Path, producer: Path,
                                 tmp_path: Path) -> None:
    """spec: docs/plans/specialist-roles-flow.md#Г8 — полный прогон движка:
    apply останавливается после поставки, ручная правка без коммита
    отвергается --resume, после коммита --resume проходит, --abort после
    коммита не откатывает; сообщение называет порядок."""
    assert PACKAGE.is_dir(), "пакет specialist-roles-flow отсутствует"
    consumer = _new_consumer(tmp_path)

    stopped = _resume_briefs(binary, producer, consumer)
    assert stopped.returncode == 2, (stopped.stdout, stopped.stderr)
    assert "docs/plans/alpha.md" in stopped.stdout
    for phrase in ("ручные правки", "закоммитьте", "upgrade apply --resume"):
        assert phrase in stopped.stderr.lower(), (phrase, stopped.stderr)
    assert (consumer / ".agents" / "skills" / "demo" / "SKILL.md").is_file()
    assert "upgrade: поставка ядра и init" in subprocess.run(
        ["git", "-C", str(consumer), "log", "--oneline"],
        capture_output=True, text=True, check=True).stdout
    journal = json.loads(
        (consumer / ".agents" / "upgrade" / "journal.json").read_text("utf-8"))
    assert any(entry["id"] == "specialist-roles-flow"
               and entry["verdict"] == "applicable"
               for entry in journal["packages"])

    _fix(consumer)
    dirty = _run_engine(binary, producer, "apply", "--consumer", str(consumer),
                        "--resume")
    assert dirty.returncode == 2, (dirty.stdout, dirty.stderr)
    assert "чужие правки в дереве потребителя" in dirty.stderr

    _git(consumer, "add", "-A")
    _git(consumer, "commit", "-qm", "consumer: ручные разделы и сценарий")
    manual_head = subprocess.run(
        ["git", "-C", str(consumer), "rev-parse", "HEAD"],
        capture_output=True, text=True, check=True).stdout.strip()

    aborted = _run_engine(binary, producer, "apply", "--consumer",
                          str(consumer), "--abort")
    assert aborted.returncode == 2, (aborted.stdout, aborted.stderr)
    assert "голова потребителя" in aborted.stderr
    assert "--abort остановлен" in aborted.stderr
    assert (consumer / "tickets" / "alpha" / "02-ui-scenario.md").is_file()
    assert subprocess.run(
        ["git", "-C", str(consumer), "rev-parse", "HEAD"],
        capture_output=True, text=True, check=True).stdout.strip() == manual_head

    resumed = _run_engine(binary, producer, "apply", "--consumer",
                          str(consumer), "--resume")
    assert resumed.returncode == 0, (resumed.stdout, resumed.stderr)
    assert (consumer / "tickets" / "alpha" / "02-ui-scenario.md").is_file()
    stamp = json.loads(
        (consumer / ".agents" / "ontoship.json").read_text("utf-8"))
    assert stamp["version"] == "v1.0.0"
    assert "specialist-roles-flow" in stamp["packages"]

    repeat = _run_engine(binary, producer, "apply", "--consumer",
                         str(consumer))
    assert repeat.returncode == 0, (repeat.stdout, repeat.stderr)
    assert "no-op" in repeat.stdout
