"""Shared checks for the UTR report-rule tests (utr-adoption ticket 03).

The report rule and the final deliver message must not require internal
counters or names. Known exceptions: the evidence and ticket-file carrier,
the prohibition itself, and the internal ``roles_check`` report.
"""
from __future__ import annotations

import re

REPORT_MENTION = re.compile(
    r"отч[её]т|финальн|сообщени|назовите оператору", re.IGNORECASE)
PROHIBITION = re.compile(r"не входят|не несёт|не несет", re.IGNORECASE)
EXCEPTION = re.compile(
    r"evidence|файл[а-яё]*\s+тикета|вызови\s+`?roles_check", re.IGNORECASE)
INTERNAL = re.compile(
    r"(?<![\w-])check\b"
    r"|(?<![\w-])warning\b"
    r"|roles_check"
    r"|\bпрофил[а-яё]*"
    r"|\bрасклад[а-яё]*"
    r"|\bмаршрут[а-яё]*"
    r"|\bчисл[а-яё]*\b"
    r"|\bсч[её]тчик[а-яё]*",
    re.IGNORECASE)


def report_clauses(text: str) -> list[str]:
    """Clauses that speak about a report or a final message."""
    return [clause for clause in all_clauses(text)
            if REPORT_MENTION.search(clause)]


def all_clauses(text: str) -> list[str]:
    flat = re.sub(r"\s+", " ", text)
    return re.split(r"(?<=[.!?;])\s+", flat)


def report_rule_errors(text: str, *, require_mention: bool = True) -> list[str]:
    """Internal counters and names found in a report rule requirement."""
    clauses = report_clauses(text) if require_mention else all_clauses(text)
    errors: list[str] = []
    for clause in clauses:
        if PROHIBITION.search(clause) or EXCEPTION.search(clause):
            continue
        match = INTERNAL.search(clause)
        if match:
            errors.append(f"{match.group(0)!r} в {clause!r}")
    return errors
