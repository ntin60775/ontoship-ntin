"""The criteria-class-runner transition package (criteria-class-and-runner 01).

The package only checks the consumer: it finds active units whose tickets
still carry five-field criteria tables and stops the update with their paths.
It never rewrites a ticket — the proof kind and the expectation phrases need
a meaningful choice by the ticket author.

spec: docs/plans/criteria-class-and-runner.md#Г5 — пакет migrate находит
      активные тикеты потребителя с пятипольными критериями. Он печатает
      пути и выходит с кодом 1. Новый тикет даёт код 0. Закрытые юниты он
      не проверяет
"""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PACKAGE = REPO / "upgrade" / "packages" / "criteria-class-runner"
SCRIPT = PACKAGE / "apply.sh"
MANIFEST = PACKAGE / "manifest.yaml"

UNIT_OPEN = """\
---
node_type: plan
title: alpha — активный юнит
status: active
unit: open
---

# alpha

## Критерии готовности

- **Г1 — Переход.** Доказательство.
"""

UNIT_DONE = """\
---
node_type: plan
title: beta — закрытый юнит
status: active
unit: done
---

# beta

## Критерии готовности

- **Г1 — Переход.** Доказательство.
"""

OLD_TICKET = """\
# 01 — старый тикет

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г1 | `tickets/alpha/01-evidence/a.log` | `pytest tests/test_alpha.py::test_a` | тест падает на базовом коммите; exit 0 |
"""

NEW_TICKET = """\
# 01 — новый тикет

## Критерии приёмки

| ID | проверяет | вид | артефакт | проверка | ожидание |
|---|---|---|---|---|---|
| К1.1 | Г1 | `spec` | `tickets/alpha/01-evidence/a.log` | `pytest tests/test_alpha.py::test_a` | тест падает на базовом коммите; exit 0 |
"""


def _consumer(root: Path) -> None:
    plans = root / "docs" / "plans"
    plans.mkdir(parents=True)
    (plans / "alpha.md").write_text(UNIT_OPEN, "utf-8")
    (plans / "beta.md").write_text(UNIT_DONE, "utf-8")
    for slug in ("alpha", "beta"):
        tickets = root / "tickets" / slug
        tickets.mkdir(parents=True)
        (tickets / "01-old.md").write_text(OLD_TICKET, "utf-8")


def _run(consumer: Path) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ, UPGRADE_PRODUCER=str(REPO),
               UPGRADE_CONSUMER=str(consumer))
    return subprocess.run(["bash", str(SCRIPT), "check", str(consumer)],
                          capture_output=True, text=True, encoding="utf-8",
                          env=env)


def test_package_detects_active_old_tickets(tmp_path: Path) -> None:
    """spec: docs/plans/criteria-class-and-runner.md#Г5 — Г5: активный
    пятипольный тикет даёт код 1 и путь. Новый тикет даёт код 0. Закрытый
    юнит не проверяется. Тикет пакет не переписывает."""
    consumer = tmp_path / "consumer"
    _consumer(consumer)
    old = consumer / "tickets" / "alpha" / "01-old.md"
    old_text = old.read_text("utf-8")
    manifest = MANIFEST.read_text("utf-8")
    for needle in ("id: criteria-class-runner", "kind: migrate",
                   "applies_when: []", "on_inapplicable: stop",
                   'apply.sh" check'):
        assert needle in manifest, needle

    result = _run(consumer)
    assert result.returncode == 1, result.stdout + result.stderr
    assert "tickets/alpha/01-old.md" in result.stdout
    assert "tickets/beta/01-old.md" not in result.stdout
    assert old.read_text("utf-8") == old_text

    # Закрытый юнит beta со старым тикетом остаётся, но не проверяется.
    old.write_text(NEW_TICKET, "utf-8")
    result = _run(consumer)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "tickets/alpha/01-old.md" not in result.stdout


def test_package_detects_crlf_active_ticket(tmp_path: Path) -> None:
    """spec: docs/plans/criteria-class-and-runner.md#Г5 — Г5: активный
    тикет с CRLF даёт код 1 и путь, а CR во frontmatter не скрывает
    `unit: open`."""
    consumer = tmp_path / "consumer"
    plans = consumer / "docs" / "plans"
    plans.mkdir(parents=True)
    (plans / "alpha.md").write_bytes(
        UNIT_OPEN.replace("\n", "\r\n").encode("utf-8"))
    tickets = consumer / "tickets" / "alpha"
    tickets.mkdir(parents=True)
    (tickets / "01-old.md").write_bytes(
        OLD_TICKET.replace("\n", "\r\n").encode("utf-8"))

    result = _run(consumer)
    assert result.returncode == 1, result.stdout + result.stderr
    assert "tickets/alpha/01-old.md" in result.stdout
