"""Guard for the live probe evidence of unit-worktree ticket 03.

The test reads the saved live-probe evidence and checks the protocol and
environment-safety contract of Г8 without any model run. Mutation checks are
done on in-memory copies of the snapshots and on a temporary copy of evidence
on the ext4 home disk, not in the memory-backed /tmp.

spec: docs/plans/unit-worktree.md#Г8 — дешёвая живая проба потока на клоне
дилера, протокол снимков и полная уборка временного корня.
"""
from __future__ import annotations

import copy
import json
import re
import shutil
import tempfile
from pathlib import Path


REPO = Path(__file__).resolve().parent.parent
EVIDENCE = REPO / "tickets" / "unit-worktree" / "03-evidence"

ROLES = (
    "worker",
    "mechanic",
    "architect",
    "reviewer-spec",
    "reviewer-tests",
    "reviewer-code",
    "reviewer-kb",
    "reviewer-1c-regulations",
)
ACCEPTED_DATE_RE = re.compile(r"^Статус: принят \d{4}-\d{2}-\d{2}$")
MERGED_DATE_RE = re.compile(r"^Статус: влит \d{4}-\d{2}-\d{2}$")
TEST_E_RE = re.compile(
    r'(?m)^\$ test -e (?P<path>\S+); echo "exit code: \$\?"\n'
    r"exit code: (?P<code>\d+)$"
)
PROTOCOL_FILES = (
    "live-probe-protocol.md",
    "premerge-gate.log",
    "install.log",
    "roles-check.log",
    "roles-check-verified.log",
    "operator-acceptance.md",
    "worktree-lists.log",
    "sessions-metrics.json",
    "flow-snapshots.json",
)
ENVIRONMENT_EXPECTED_SUFFIXES = (
    "",
    "/dealer-clone",
    "/dsh-home-copy",
    "/skill-source",
    "/tmpdir",
    "/auth/cookie.txt",
    "/auth/host.log",
)


def _read_text(path: Path) -> str | None:
    try:
        return path.read_text("utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def _read_json(path: Path) -> tuple[object | None, str | None]:
    text = _read_text(path)
    if text is None:
        return None, f"{path.name}: не прочитан или не UTF-8"
    try:
        return json.loads(text), None
    except json.JSONDecodeError as exc:
        return None, f"{path.name}: некорректный JSON: {exc}"


def _load_protocol_evidence(ev: Path) -> dict:
    """Read protocol evidence into memory; never raise on missing or broken files."""
    errors: list[str] = []
    snapshots, snapshot_error = _read_json(ev / "flow-snapshots.json")
    if snapshot_error:
        errors.append(snapshot_error)
    elif not isinstance(snapshots, dict):
        errors.append("flow-snapshots.json: корневое значение не объект")
        snapshots = {}
    metrics, metrics_error = _read_json(ev / "sessions-metrics.json")
    if metrics_error:
        errors.append(metrics_error)
    elif not isinstance(metrics, dict):
        errors.append("sessions-metrics.json: корневое значение не объект")
        metrics = {}
    texts: dict[str, str] = {}
    for name in PROTOCOL_FILES:
        text = _read_text(ev / name)
        if text is None:
            if name not in ("flow-snapshots.json", "sessions-metrics.json"):
                errors.append(f"не прочитан {name}")
            continue
        texts[name] = text
    timeline: list[dict] = []
    timeline_text = _read_text(ev / "flow-timeline.jsonl")
    if timeline_text is None:
        errors.append("не прочитан flow-timeline.jsonl")
    else:
        for lineno, line in enumerate(timeline_text.splitlines(), 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                errors.append(
                    f"flow-timeline.jsonl:{lineno}: некорректный JSON: {exc}")
                continue
            if not isinstance(row, dict):
                errors.append(f"flow-timeline.jsonl:{lineno}: строка не объект")
                continue
            timeline.append(row)
    if (ev / "flow-failure.log").exists():
        errors.append("flow-failure.log: поток остановлен на вопросе или таймауте")
    return {
        "load_errors": errors,
        "snapshots": snapshots,
        "metrics": metrics,
        "texts": texts,
        "timeline": timeline,
    }


def _get(value: object, *keys: str) -> object | None:
    cur = value
    for key in keys:
        if not isinstance(cur, dict) or key not in cur:
            return None
        cur = cur[key]
    return cur


def _strings(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str)]


def _status_lines_from_text(text: object) -> list[str]:
    if not isinstance(text, str):
        return []
    return [
        line.strip()
        for line in text.splitlines()
        if line.strip().startswith("Статус:")
    ]


def _snapshot_statuses(
    snapshot: object,
    section: str,
    ticket: str,
    label: str,
    errors: list[str],
) -> list[str]:
    container = _get(snapshot, section)
    if not isinstance(container, dict):
        errors.append(f"flow-snapshots.json: {label}.{section} не объект")
        return []
    value = container.get(ticket)
    if not isinstance(value, list):
        errors.append(f"flow-snapshots.json: {label}.{section}.{ticket} не список")
        return []
    if not all(isinstance(item, str) for item in value):
        errors.append(
            f"flow-snapshots.json: {label}.{section}.{ticket} содержит не строки")
    return [item for item in value if isinstance(item, str)]


def _snapshot_ticket_text(
    snapshot: object,
    section: str,
    ticket: str,
    label: str,
    errors: list[str],
) -> str:
    container = _get(snapshot, section)
    if not isinstance(container, dict):
        errors.append(f"flow-snapshots.json: {label}.{section} не объект")
        return ""
    value = container.get(ticket)
    if not isinstance(value, str):
        errors.append(f"flow-snapshots.json: {label}.{section}.{ticket} не строка")
        return ""
    return value


def _named_sections(text: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line in text.splitlines():
        match = re.match(r"^## (\S+) \(", line)
        if match:
            current = match.group(1)
            sections[current] = []
        elif current is not None:
            sections[current].append(line)
    return {name: "\n".join(lines) for name, lines in sections.items()}


def _labelled_fields(text: str) -> dict[str, str]:
    return {
        match.group(1): match.group(2)
        for match in re.finditer(r"(?m)^([a-z_]+):[ \t]*(.*)$", text)
    }


def _protocol_errors(ev: Path | dict) -> list[str]:
    """All protocol violations; accepts an evidence dir or an in-memory image."""
    data = _load_protocol_evidence(ev) if isinstance(ev, Path) else ev
    if not isinstance(data, dict):
        return ["protocol evidence: образ не объект"]
    errors: list[str] = []
    load_errors = data.get("load_errors", [])
    if isinstance(load_errors, list):
        errors.extend(item for item in load_errors if isinstance(item, str))
    else:
        errors.append("protocol evidence: load_errors не список")
    raw_snapshots = data.get("snapshots")
    if not isinstance(raw_snapshots, dict):
        errors.append("flow-snapshots.json: корневое значение не объект")
        snapshots = {}
    else:
        snapshots = raw_snapshots
    raw_metrics = data.get("metrics")
    if not isinstance(raw_metrics, dict):
        errors.append("sessions-metrics.json: корневое значение не объект")
        metrics = {}
    else:
        metrics = raw_metrics
    raw_texts = data.get("texts")
    if not isinstance(raw_texts, dict):
        errors.append("protocol evidence: texts не объект")
        texts: dict[str, str] = {}
    else:
        texts = {}
        for name, value in raw_texts.items():
            if isinstance(name, str) and isinstance(value, str):
                texts[name] = value
            else:
                errors.append("protocol evidence: текст evidence не строка")
    raw_timeline = data.get("timeline")
    if not isinstance(raw_timeline, list):
        errors.append("flow-timeline.jsonl: список строк не загружен")
        raw_timeline = []
    timeline: list[dict] = []
    for index, row in enumerate(raw_timeline):
        if not isinstance(row, dict):
            errors.append(f"flow-timeline.jsonl: строка {index + 1} не объект")
            continue
        timeline.append(row)

    snapshot_values: dict[str, dict] = {}
    for name in ("before", "after_ticket_01", "after_ticket_02_before_merge",
                 "final", "session"):
        value = snapshots.get(name)
        if not isinstance(value, dict):
            errors.append(f"flow-snapshots.json: {name} не объект")
            value = {}
        snapshot_values[name] = value
    before = snapshot_values["before"]
    after01 = snapshot_values["after_ticket_01"]
    after02 = snapshot_values["after_ticket_02_before_merge"]
    final = snapshot_values["final"]
    session = snapshot_values["session"]

    protocol = texts.get("live-probe-protocol.md", "")

    acceptance = texts.get("operator-acceptance.md", "")
    if "Принять фикстуру" not in acceptance or "ask_user_question" not in acceptance:
        errors.append("operator-acceptance.md: нет подписи приёмки оператора игровой фикстуры")

    install = texts.get("install.log", "")
    source_sha = re.search(r"(?m)^source_sha:\s*([0-9a-f]{40})\s*$", install)
    producer_head = re.search(r"(?m)^producer_head:\s*([0-9a-f]{40})\s*$", install)
    source_file_sha = re.search(r"(?m)^source_sha256:\s*([0-9a-f]{64})", install)
    clone_file_sha = re.search(r"(?m)^clone_sha256:\s*([0-9a-f]{64})", install)
    if not source_sha or not producer_head:
        errors.append("install.log: нет source_sha или producer_head коммита источника")
    else:
        if source_sha.group(1) != producer_head.group(1):
            errors.append("install.log: источник не равен вершине ветки юнита продюсера")
    source_head = re.search(r"(?m)^source_rev_parse_HEAD:\s*([0-9a-f]{40})\s*$", install)
    if not source_head:
        errors.append("install.log: нет source_rev_parse_HEAD коммита источника")
    elif source_sha and source_head.group(1) != source_sha.group(1):
        errors.append("install.log: source_rev_parse_HEAD не равен source_sha")
    source_protocol = re.search(
        r"(?ms)^## Поколение скиллов[ \t]*\n(.*?)(?=^## |\Z)", protocol)
    if not source_protocol:
        errors.append("live-probe-protocol.md: нет раздела «Поколение скиллов»")
    else:
        protocol_source = re.search(
            r"(?<![0-9a-f])([0-9a-f]{40})(?![0-9a-f])",
            source_protocol.group(1),
        )
        if not protocol_source:
            errors.append("live-probe-protocol.md: нет sha коммита источника")
        elif source_sha and protocol_source.group(1) != source_sha.group(1):
            errors.append(
                "live-probe-protocol.md: sha коммита источника не равен install.log source_sha")
    if "unit_branch: unit-worktree" not in install:
        errors.append("install.log: источник не с ветки unit-worktree")
    if not source_file_sha or not clone_file_sha:
        errors.append("install.log: нет sha256 файла скилла источника и клона")
    elif source_file_sha.group(1) != clone_file_sha.group(1):
        errors.append("install.log: sha256 установленного скилла не равен источнику")
    if "bytewise_equal: YES" not in install:
        errors.append("install.log: побайтовое равенство скилла не подтверждено")
    if "tickets removed: test -e exit code 1" not in install:
        errors.append("install.log: tickets не удалены из distribution-only источника")
    if "docs removed: test -e exit code 1" not in install:
        errors.append("install.log: docs не удалены из distribution-only источника")

    roles = texts.get("roles-check.log", "")
    if "gaps: none" not in roles:
        errors.append("roles-check.log: нет gaps: none")
    for role in ROLES:
        match = re.search(rf"(?m)^\s+{re.escape(role)}\s+->\s+(\S+)", roles)
        if not match or match.group(1).startswith("("):
            errors.append(f"roles-check.log: роль {role} без непустого маршрута")
    if "missing_count: 0" not in texts.get("roles-check-verified.log", ""):
        errors.append("roles-check-verified.log: не подтверждено missing_count: 0")

    if not _get(before, "main_sha"):
        errors.append("flow-snapshots.json: нет before.main_sha")
    for name, snapshot in (("after_ticket_01", after01),
                           ("after_ticket_02_before_merge", after02)):
        if not snapshot.get("captured"):
            errors.append(f"flow-snapshots.json: слепок {name} не снят")
        if not snapshot.get("worktree_exists"):
            errors.append(f"flow-snapshots.json: каталог worktree в {name} не существовал")

    path01 = _get(after01, "worktree_path")
    path02 = _get(after02, "worktree_path")
    if not path01 or path01 != path02:
        errors.append(
            "flow-snapshots.json: на двух тикетах разный или пустой путь worktree")
    for name, snapshot in (("after_ticket_01", after01),
                           ("after_ticket_02_before_merge", after02)):
        if _get(snapshot, "worktree_branch") != "probe-unit-flow":
            errors.append(f"flow-snapshots.json: ветка worktree в {name} не probe-unit-flow")

    initial_main = _get(before, "main_sha")
    for name, snapshot in (("after_ticket_01", after01),
                           ("after_ticket_02_before_merge", after02)):
        if _get(snapshot, "main_sha") != initial_main:
            errors.append(f"flow-snapshots.json: main изменился в слепке {name}")
    if _get(final, "initial_main_sha") != initial_main:
        errors.append("flow-snapshots.json: final.initial_main_sha не равен исходному main")
    if _get(final, "main_sha") == initial_main:
        errors.append("flow-snapshots.json: общее слияние не изменило main")

    after01_worktree = {
        ticket: _snapshot_statuses(
            after01, "ticket_statuses_worktree", ticket, "after_ticket_01", errors)
        for ticket in ("01", "02")
    }
    after01_main = {
        ticket: _snapshot_statuses(
            after01, "ticket_statuses_main", ticket, "after_ticket_01", errors)
        for ticket in ("01", "02")
    }
    for ticket in ("01", "02"):
        from_text = _status_lines_from_text(_snapshot_ticket_text(
            after01, "ticket_files_worktree", ticket, "after_ticket_01", errors))
        if after01_worktree[ticket] != from_text:
            errors.append(
                f"after_ticket_01: статусы тикета {ticket} в worktree не совпадают с текстом файла")
        from_text_main = _status_lines_from_text(_snapshot_ticket_text(
            after01, "ticket_files_main", ticket, "after_ticket_01", errors))
        if after01_main[ticket] != from_text_main:
            errors.append(
                f"after_ticket_01: статусы тикета {ticket} в main не совпадают с текстом файла")

    t01_after01 = after01_worktree["01"]
    t02_after01 = after01_worktree["02"]
    if len(t01_after01) != 1 or not t01_after01[0].startswith("Статус: принят "):
        errors.append("after_ticket_01: у тикета 01 нет ровно одной строки принятия")
    elif not ACCEPTED_DATE_RE.match(t01_after01[0]):
        errors.append("after_ticket_01: строка принятия тикета 01 без даты")
    if any("Статус: влит" in line for line in t01_after01):
        errors.append("after_ticket_01: у тикета 01 есть строка влития до слияния")
    if t02_after01:
        errors.append("after_ticket_01: у тикета 02 уже есть строка статуса")
    for ticket in ("01", "02"):
        if after01_main[ticket]:
            errors.append(f"after_ticket_01: у тикета {ticket} есть статус в main до слияния")

    after02_worktree = {
        ticket: _snapshot_statuses(
            after02, "ticket_statuses_worktree", ticket,
            "after_ticket_02_before_merge", errors)
        for ticket in ("01", "02")
    }
    after02_main = {
        ticket: _snapshot_statuses(
            after02, "ticket_statuses_main", ticket,
            "after_ticket_02_before_merge", errors)
        for ticket in ("01", "02")
    }
    for ticket in ("01", "02"):
        from_text = _status_lines_from_text(_snapshot_ticket_text(
            after02, "ticket_files_worktree", ticket,
            "after_ticket_02_before_merge", errors))
        if after02_worktree[ticket] != from_text:
            errors.append(
                f"after_ticket_02_before_merge: статусы тикета {ticket} в worktree не совпадают с текстом файла")
        from_text_main = _status_lines_from_text(_snapshot_ticket_text(
            after02, "ticket_files_main", ticket,
            "after_ticket_02_before_merge", errors))
        if after02_main[ticket] != from_text_main:
            errors.append(
                f"after_ticket_02_before_merge: статусы тикета {ticket} в main не совпадают с текстом файла")

    for ticket in ("01", "02"):
        lines = after02_worktree[ticket]
        if len(lines) != 1 or not lines[0].startswith("Статус: принят "):
            errors.append(
                f"after_ticket_02_before_merge: у тикета {ticket} нет ровно одной строки принятия")
        elif not ACCEPTED_DATE_RE.match(lines[0]):
            errors.append(
                f"after_ticket_02_before_merge: строка принятия тикета {ticket} без даты")
        if after02_main[ticket]:
            errors.append(f"after_ticket_02_before_merge: у тикета {ticket} есть статус в main до слияния")

    final_main = {
        ticket: _snapshot_statuses(
            final, "ticket_statuses_main", ticket, "final", errors)
        for ticket in ("01", "02")
    }
    final_accepted = {
        ticket: _snapshot_statuses(
            final, "accepted_lines_main", ticket, "final", errors)
        for ticket in ("01", "02")
    }
    for ticket in ("01", "02"):
        from_text = _status_lines_from_text(_snapshot_ticket_text(
            final, "ticket_files_main", ticket, "final", errors))
        if final_main[ticket] != from_text:
            errors.append(
                f"final: статусы тикета {ticket} на main не совпадают с текстом файла")
    for ticket in ("01", "02"):
        lines = final_main[ticket]
        if len(lines) != 1:
            errors.append(
                f"final: у тикета {ticket} на main не ровно одна строка статуса")
        elif not MERGED_DATE_RE.match(lines[0]):
            errors.append(
                f"final: у тикета {ticket} на main статус не формата «Статус: влит <дата>»")
        accepted = final_accepted[ticket]
        if accepted:
            errors.append(f"final: у тикета {ticket} на main осталась строка принятия")
        if any("Статус: принят" in line for line in lines):
            errors.append(f"final: у тикета {ticket} на main осталась строка принятия")

    unit_tip = _get(final, "unit_branch_sha")
    merge_tip = _get(final, "merge_tip_ref_sha")
    merge_base = _get(final, "merge_base_ref_sha")
    if not unit_tip or merge_tip != unit_tip or not _get(final, "merge_tip_matches_unit_branch_tip"):
        errors.append("final: merge-tip не согласован с вершиной ветки юнита")
    if not merge_base or merge_base != initial_main or not _get(final, "merge_base_matches_initial_main"):
        errors.append("final: merge-base не равен main до общего слияния")
    if not _get(final, "unit_branch_is_ancestor_of_main"):
        errors.append("final: ветка юнита не предок main")
    if _get(final, "unit_branch_is_ancestor_of_main_exit_code") != 0:
        errors.append("final: merge-base --is-ancestor дал ненулевой код")
    parents = _strings(_get(final, "merge_parents"))
    if len(parents) == 1:
        if parents[0] != unit_tip:
            errors.append(
                "final: вершина main после быстрой перемотки не опирается на вершину ветки юнита")
    elif len(parents) >= 2:
        if parents[0] != initial_main or parents[1] != unit_tip:
            errors.append(
                "final: родители общего слияния не равны main до слияния и вершине ветки")
    else:
        errors.append("final: нет родителя вершины main")
    if not _strings(_get(final, "commits_main_since_fixture")):
        errors.append("final: в main нет коммитов игровых тикетов после базового коммита")
    if _get(final, "remotes"):
        errors.append("final: у клона есть remote (ожидалось отсутствие origin)")
    if _get(before, "remotes"):
        errors.append("before: у клона есть remote (ожидалось отсутствие origin)")
    sync_gap = _get(final, "sync_gap")
    if not isinstance(sync_gap, str) or "origin" not in sync_gap.lower():
        errors.append("final: sync-пробел не назван")
    elif not any(word in sync_gap.lower() for word in ("sync", "синхрон", "пробел")):
        errors.append("final: запись sync-пробела не называет пробел")
    if not _get(final, "final_answer"):
        errors.append("final: нет финального ответа корневой сессии")

    gate = texts.get("premerge-gate.log", "")
    if "change-comment" not in gate or "✓ гейт change-comment: изменённых .bsl нет" not in gate:
        errors.append("premerge-gate.log: нет прохождения гейта change-comment")
    if not re.search(r"(?i)(exit code:\s*0|код\s*0|\"exitCode\":\s*0)", gate):
        errors.append("premerge-gate.log: нет кода 0 гейта pre-merge")

    if not timeline:
        errors.append("flow-timeline.jsonl: нет ни одной строки")
    else:
        first_main = timeline[0].get("main_sha")
        if not isinstance(first_main, str) or not first_main:
            errors.append("flow-timeline.jsonl: у первой строки нет main_sha")
        else:
            for name, snapshot in (("before", before),
                                   ("after_ticket_01", after01),
                                   ("after_ticket_02_before_merge", after02)):
                if _get(snapshot, "main_sha") != first_main:
                    errors.append(
                        f"flow-timeline.jsonl: main_sha слепка {name} не равен первой строке")
    for name, snapshot in (("after_ticket_01", after01),
                           ("after_ticket_02_before_merge", after02)):
        time_value = _get(snapshot, "time")
        if not isinstance(time_value, str) or not time_value:
            errors.append(f"flow-timeline.jsonl: у слепка {name} нет времени")
            continue
        rows = [row for row in timeline if row.get("time") == time_value]
        if not rows:
            errors.append(
                f"flow-timeline.jsonl: нет строки со временем слепка {name}")
            continue
        expected_fields = {
            "main_sha": _get(snapshot, "main_sha"),
            "unit_branch_sha": _get(snapshot, "unit_branch_sha"),
            "worktree_path": _get(snapshot, "worktree_path"),
            "worktree_branch": _get(snapshot, "worktree_branch"),
            "statuses_worktree": _get(snapshot, "ticket_statuses_worktree"),
            "statuses_main": _get(snapshot, "ticket_statuses_main"),
        }
        if not any(
            all(row.get(key) == value for key, value in expected_fields.items())
            for row in rows
        ):
            errors.append(
                f"flow-timeline.jsonl: строка {time_value} не совпадает со слепком {name}")
    final_main_sha = _get(final, "main_sha")
    if not isinstance(final_main_sha, str) or not final_main_sha:
        errors.append("flow-timeline.jsonl: у final нет main_sha")
    elif not any(row.get("main_sha") == final_main_sha for row in timeline):
        errors.append("flow-timeline.jsonl: нет строки с итоговым main_sha")

    worktree_lists = texts.get("worktree-lists.log", "")
    worktree_sections = _named_sections(worktree_lists)
    stage_fields = (
        ("before", before, ("main_sha",)),
        ("after_ticket_01", after01,
         ("main_sha", "unit_branch_sha", "worktree_path", "worktree_branch")),
        ("after_ticket_02_before_merge", after02,
         ("main_sha", "unit_branch_sha", "worktree_path", "worktree_branch")),
        ("final", final,
         ("main_sha", "initial_main_sha", "unit_branch_sha",
          "merge_base_ref_sha", "merge_tip_ref_sha")),
    )
    for name, snapshot, fields in stage_fields:
        section = worktree_sections.get(name)
        if section is None:
            errors.append(f"worktree-lists.log: нет раздела {name}")
            continue
        parsed = _labelled_fields(section)
        for field in fields:
            expected = _get(snapshot, field)
            actual = parsed.get(field)
            if not isinstance(expected, str) or not expected or actual != expected:
                errors.append(
                    f"worktree-lists.log: {name}.{field} не совпадает со слепком")
    final_section = worktree_sections.get("final", "")
    if final_section:
        for field in ("worktree_path", "worktree_branch"):
            expected = _get(final, field)
            if not isinstance(expected, str) or not expected or expected not in final_section:
                errors.append(
                    f"worktree-lists.log: final.{field} не найден в разделе")

    children = _get(metrics, "child_sessions")
    if not isinstance(children, list) or not children:
        errors.append("sessions-metrics.json: child_sessions не список или пуст")
        children = []
    child_count = _get(metrics, "child_count")
    if isinstance(child_count, bool) or not isinstance(child_count, int):
        errors.append("sessions-metrics.json: child_count не целое число")
    elif child_count != len(children):
        errors.append(
            "sessions-metrics.json: child_count не равен числу дочерних сессий")
    routes = _get(metrics, "routes_log_entries")
    if not isinstance(routes, list) or not routes:
        errors.append("sessions-metrics.json: routes_log_entries не список или пуст")
        routes = []
    child_routes = {
        child["session_id"]: child["route"]
        for child in children
        if isinstance(child, dict)
        and isinstance(child.get("session_id"), str)
        and isinstance(child.get("route"), str)
    }
    for index, entry in enumerate(routes):
        if not isinstance(entry, dict):
            errors.append(
                f"sessions-metrics.json: routes_log_entries[{index}] не объект")
            continue
        role = entry.get("role")
        route = entry.get("route")
        session_id = entry.get("session")
        if not isinstance(role, str) or not role or not isinstance(route, str) or not route:
            errors.append(
                f"sessions-metrics.json: routes_log_entries[{index}] без role или route")
        if not isinstance(session_id, str) or not session_id:
            errors.append(
                f"sessions-metrics.json: routes_log_entries[{index}] без session")
            continue
        child_route = child_routes.get(session_id)
        if child_route is not None and route != child_route:
            errors.append(
                f"sessions-metrics.json: маршрут сессии {session_id} в routes_log_entries не равен маршруту дочерней сессии")
    recalculated: dict[str, float] = {}
    total_steps = 0
    for child in children:
        if not isinstance(child, dict):
            errors.append("sessions-metrics.json: запись дочерней сессии не объект")
            continue
        if not child.get("session_id") or not child.get("role") or not child.get("route"):
            errors.append("sessions-metrics.json: у дочерней сессии нет id, роли или маршрута")
        steps = child.get("steps")
        if isinstance(steps, bool) or not isinstance(steps, int) or steps < 0:
            errors.append(
                f"sessions-metrics.json: у сессии {child.get('session_id')} нет числового steps >= 0")
        else:
            total_steps += steps
        usage = child.get("token_usage")
        if not isinstance(usage, dict):
            errors.append(
                f"sessions-metrics.json: у сессии {child.get('session_id')} нет tokenUsage")
            continue
        numeric = {
            key: value for key, value in usage.items()
            if isinstance(value, (int, float)) and not isinstance(value, bool)
        }
        if not numeric:
            errors.append(
                f"sessions-metrics.json: tokenUsage сессии {child.get('session_id')} без числовых полей")
        for key, value in numeric.items():
            if child.get(key) != value:
                errors.append(
                    f"sessions-metrics.json: плоское поле {key} сессии {child.get('session_id')} не равно tokenUsage")
            recalculated[key] = recalculated.get(key, 0) + value
    recalculated["steps"] = total_steps
    totals = _get(metrics, "totals")
    if not isinstance(totals, dict) or {
        key: value for key, value in totals.items()
        if isinstance(value, (int, float)) and not isinstance(value, bool)
    } != recalculated:
        errors.append("sessions-metrics.json: totals не сходятся с пересчётом дочерних сессий")

    duration_minutes = _get(metrics, "duration_minutes")
    duration_seconds = _get(metrics, "duration_seconds")
    if not isinstance(duration_minutes, (int, float)) or not 0 < duration_minutes <= 60:
        errors.append("sessions-metrics.json: длительность в минутах вне (0, 60]")
    if not isinstance(duration_seconds, (int, float)) or not 0 < duration_seconds <= 3600:
        errors.append("sessions-metrics.json: длительность в секундах вне (0, 3600]")
    session_minutes = _get(session, "duration_minutes")
    if not isinstance(session_minutes, (int, float)) or not 0 < session_minutes <= 60:
        errors.append("flow-snapshots.json: длительность сессии в минутах вне (0, 60]")
    if session.get("result") != "idle":
        errors.append("flow-snapshots.json: поток не завершился штатным idle")
    if session.get("input_required") is not False:
        errors.append("flow-snapshots.json: поле input_required не false")
    if session.get("timeout") is not False:
        errors.append("flow-snapshots.json: поле timeout не false")

    for child in children:
        if isinstance(child, dict) and child.get("session_id") not in protocol:
            errors.append(
                f"live-probe-protocol.md: нет дочерней сессии {child.get('session_id')}")
    duration_match = re.search(
        r"Длительность прогона:\s*(\d+(?:\.\d+)?)\s*мин", protocol)
    if not duration_match:
        errors.append("live-probe-protocol.md: нет строки длительности прогона в минутах")
    elif isinstance(duration_minutes, (int, float)) and not isinstance(duration_minutes, bool):
        raw_minutes = duration_match.group(1)
        decimals = len(raw_minutes.split(".")[1]) if "." in raw_minutes else 0
        if round(float(duration_minutes), decimals) != float(raw_minutes):
            errors.append(
                "live-probe-protocol.md: длительность прогона не равна duration_minutes")

    summary = re.search(r"\*\*Итого:\*\*(.*?)(?:\n[ \t]*\n|\Z)", protocol, re.S)
    if not summary:
        errors.append("live-probe-protocol.md: нет итоговой строки метрик")
    else:
        summary_block = summary.group(1)
        count_match = re.search(r"дочерних сессий\s*—\s*(\d+)", summary_block)
        if not count_match:
            errors.append("live-probe-protocol.md: нет числа дочерних сессий в итоге")
        elif int(count_match.group(1)) != len(children):
            errors.append(
                "live-probe-protocol.md: число дочерних сессий не равно их списку")
        for label in ("steps", "uncachedInputTokens", "outputTokens",
                      "cacheReadTokens", "cacheWriteTokens"):
            value_match = re.search(rf"{label}\s*—\s*(\d+)", summary_block)
            if not value_match:
                errors.append(f"live-probe-protocol.md: нет итогового значения {label}")
                continue
            value = int(value_match.group(1))
            if value != recalculated.get(label):
                errors.append(
                    f"live-probe-protocol.md: итог {label} не равен пересчёту дочерних сессий")
            if not isinstance(totals, dict) or value != totals.get(label):
                errors.append(
                    f"live-probe-protocol.md: итог {label} не равен totals sessions-metrics.json")

    worktree_protocol = re.search(
        r"(?ms)^## Worktree, ветка и `main`[ \t]*\n(.*?)(?=^## |\Z)", protocol)
    if not worktree_protocol:
        errors.append("live-probe-protocol.md: нет раздела «Worktree, ветка и main»")
    else:
        worktree_text = worktree_protocol.group(1)
        expected_shas = (
            ("before.main_sha",
             r"`git rev-parse main`.*?`([0-9a-f]{40})`",
             _get(before, "main_sha")),
            ("final.main_sha",
             r"После общего слияния\s+`main`\s*=\s*`([0-9a-f]{40})`",
             _get(final, "main_sha")),
            ("final.merge_base_ref_sha",
             r"merge-base`\s*=\s*`([0-9a-f]{40})`",
             _get(final, "merge_base_ref_sha")),
            ("final.merge_tip_ref_sha",
             r"merge-tip`\s*=\s*`([0-9a-f]{40})`",
             _get(final, "merge_tip_ref_sha")),
        )
        for label, pattern, expected in expected_shas:
            match = re.search(pattern, worktree_text, re.S)
            if not match:
                errors.append(f"live-probe-protocol.md: нет SHA {label}")
            elif match.group(1) != expected:
                errors.append(
                    f"live-probe-protocol.md: SHA {label} не равен flow-snapshots.json")
    return errors


def _copy_evidence(destination: Path) -> Path:
    target = destination / "03-evidence"
    shutil.copytree(EVIDENCE, target)
    return target


def _environment_errors(ev: Path) -> list[str]:
    """All environment and cleanup violations; returns errors, never raises."""
    errors: list[str] = []
    log = _read_text(ev / "environment-and-cleanup.log")
    if log is None:
        return ["не прочитан environment-and-cleanup.log"]
    head_before = _read_text(ev / "live-dealer-head-before.txt")
    porcelain_before = _read_text(ev / "live-dealer-porcelain-before.txt")
    if head_before is None:
        errors.append("не прочитан live-dealer-head-before.txt")
    if porcelain_before is None:
        errors.append("не прочитан live-dealer-porcelain-before.txt")

    head_match = re.search(r"(?m)^live dealer HEAD after:\s*(\S+)\s*$", log)
    if not head_match:
        errors.append("environment-and-cleanup.log: нет значения HEAD живого дилера после пробы")
    elif head_before is not None and head_match.group(1).strip() != head_before.strip():
        errors.append("environment-and-cleanup.log: HEAD живого дилера после пробы не равен слепку до")
    if "HEAD equals live-dealer-head-before.txt: YES" not in log:
        errors.append("environment-and-cleanup.log: не подтверждено равенство HEAD живого дилера")

    porcelain_match = re.search(r"(?m)^live dealer porcelain after:\s*(.*)$", log)
    if not porcelain_match:
        errors.append("environment-and-cleanup.log: нет значения porcelain живого дилера после пробы")
    elif porcelain_before is not None and porcelain_match.group(1).strip() != porcelain_before.strip():
        errors.append("environment-and-cleanup.log: porcelain живого дилера после пробы не равен слепку до")
    if "porcelain equals live-dealer-porcelain-before.txt: YES" not in log:
        errors.append("environment-and-cleanup.log: не подтверждено равенство porcelain живого дилера")

    http_match = re.search(r"(?m)^main host http response:\s*(\d{3})\s*$", log)
    if not http_match or http_match.group(1) not in {"200", "401"}:
        errors.append("environment-and-cleanup.log: основной хост на 3080 не ответил ожидаемым кодом")
    if "main host listens on 3080: 1" not in log:
        errors.append("environment-and-cleanup.log: основной хост не слушает порт 3080")

    pid_match = re.search(r"(?m)^probe host pid:\s*(\d+)\s*$", log)
    if not pid_match:
        errors.append("environment-and-cleanup.log: нет pid пробного хоста")
    else:
        pid = pid_match.group(1)
        kill_check = re.search(
            rf'(?m)^\$ kill -0 {pid}; echo "exit code: \$\?"\nexit code: 1$',
            log,
        )
        if not kill_check:
            errors.append(
                "environment-and-cleanup.log: процесс пробного хоста не проверен kill -0 с кодом 1")
    port_match = re.search(r"(?m)^probe host port:\s*(\d+)\s*$", log)
    if not port_match:
        errors.append("environment-and-cleanup.log: нет порта пробного хоста")
    else:
        port = port_match.group(1)
        if f"probe host port {port} listens: 0" not in log:
            errors.append(
                f"environment-and-cleanup.log: пробный хост на порту {port} не остановлен")
    if "probe host process line: not found" not in log:
        errors.append(
            "environment-and-cleanup.log: процесс пробного хоста найден в списке процессов")

    if "origin absent: YES" not in log:
        errors.append("environment-and-cleanup.log: не подтверждено отсутствие origin у клона")
    snapshots, snapshot_error = _read_json(ev / "flow-snapshots.json")
    if snapshot_error:
        errors.append(snapshot_error)
    elif isinstance(snapshots, dict):
        if _get(snapshots, "before", "remotes"):
            errors.append("flow-snapshots.json: before.remotes не пуст")
        if _get(snapshots, "final", "remotes"):
            errors.append("flow-snapshots.json: final.remotes не пуст")
    else:
        errors.append("flow-snapshots.json: корневое значение не объект")

    scan = _read_text(ev / "secret-scan.log")
    if scan is None:
        errors.append("не прочитан secret-scan.log")
    else:
        if "matches: 0" not in scan:
            errors.append("secret-scan.log: matches не равен 0")
        if "token-query-literal: 0" not in scan:
            errors.append("secret-scan.log: найдены литералы token-query")
        if "set-cookie-literal: 0" not in scan:
            errors.append("secret-scan.log: найдены литералы set-cookie")
    if "secret scan matches: 0" not in log:
        errors.append("environment-and-cleanup.log: нет secret scan matches: 0")

    root_match = re.search(r"(?m)^root path:\s*(/\S+)\s*$", log)
    tmpdir_match = re.search(r"(?m)^TMPDIR copy:\s*(/\S+)\s*$", log)
    if not root_match:
        errors.append("environment-and-cleanup.log: нет пути удалённого временного корня")
    if not tmpdir_match:
        errors.append("environment-and-cleanup.log: нет пути TMPDIR копии")
    elif root_match and tmpdir_match.group(1) != root_match.group(1) + "/tmpdir":
        errors.append("environment-and-cleanup.log: TMPDIR не равен <корень>/tmpdir")

    checks = {
        match.group("path"): match.group("code")
        for match in TEST_E_RE.finditer(log)
    }
    if not checks:
        errors.append("environment-and-cleanup.log: нет ни одной проверки test -e")
    for path, code in checks.items():
        if code != "1":
            errors.append(f"environment-and-cleanup.log: путь {path} не удалён (код test -e {code})")
    if root_match:
        root = root_match.group(1)
        for suffix in ENVIRONMENT_EXPECTED_SUFFIXES:
            expected = root + suffix
            if expected not in checks:
                errors.append(
                    f"environment-and-cleanup.log: нет проверки test -e для {expected}")
    if "cleanup result: OK" not in log:
        errors.append("environment-and-cleanup.log: нет cleanup result: OK")

    for path in sorted(ev.rglob("*")):
        if not path.is_file():
            continue
        text = _read_text(path)
        if text is None:
            errors.append(f"{path.relative_to(ev)}: не прочитан или не UTF-8")
            continue
        if "?token=" in text:
            errors.append(f"{path.relative_to(ev)}: найден литерал token-query")
        if "Set-Cookie" in text:
            errors.append(f"{path.relative_to(ev)}: найден литерал set-cookie")
    return errors


def test_live_probe_flow_protocol() -> None:
    """spec: docs/plans/unit-worktree.md#Г8 — протокол живой пробы потока:
    один worktree и одна ветка на двух тикетах, неизменный main до общего
    слияния, статусы готовности только в ветке юнита, одна строка влития на
    main после слияния, sync-пробел, метрики дочерних сессий и падение
    проверки на мутированных копиях слепка без повторного модельного прогона."""
    assert _protocol_errors(EVIDENCE) == []
    base = _load_protocol_evidence(EVIDENCE)
    assert base["load_errors"] == []

    base_path = base["snapshots"]["after_ticket_01"]["worktree_path"]
    assert isinstance(base_path, str) and base_path

    mutated = copy.deepcopy(base)
    mutated["snapshots"]["after_ticket_02_before_merge"]["worktree_path"] = (
        base_path + "-mutant")
    assert mutated != base
    assert _protocol_errors(mutated) != []

    mutated = copy.deepcopy(base)
    snapshot01 = mutated["snapshots"]["after_ticket_01"]
    snapshot01["ticket_statuses_worktree"]["01"] = [
        *snapshot01["ticket_statuses_worktree"]["01"],
        "Статус: влит 2026-12-27",
    ]
    assert mutated != base
    assert _protocol_errors(mutated) != []

    mutated = copy.deepcopy(base)
    mutated["snapshots"]["after_ticket_01"]["main_sha"] = "0" * 40
    assert mutated != base
    assert _protocol_errors(mutated) != []

    mutated = copy.deepcopy(base)
    final = mutated["snapshots"]["final"]
    final["ticket_statuses_main"]["01"] = [
        *final["ticket_statuses_main"]["01"],
        "Статус: влит 2026-12-27",
    ]
    assert mutated != base
    assert _protocol_errors(mutated) != []

    mutated = copy.deepcopy(base)
    mutated["snapshots"]["final"]["ticket_statuses_main"]["02"] = []
    assert mutated != base
    assert _protocol_errors(mutated) != []

    mutated = copy.deepcopy(base)
    mutated["metrics"]["duration_minutes"] = 61.0
    mutated["metrics"]["duration_seconds"] = 3660.0
    mutated["snapshots"]["session"]["duration_minutes"] = 61.0
    mutated["snapshots"]["session"]["duration_seconds"] = 3660.0
    assert mutated != base
    assert _protocol_errors(mutated) != []

    mutated = copy.deepcopy(base)
    time01 = mutated["snapshots"]["after_ticket_01"]["time"]
    timeline_row = next(
        row for row in mutated["timeline"] if row.get("time") == time01)
    timeline_row["main_sha"] = "5" * 40
    assert mutated != base
    errors = _protocol_errors(mutated)
    assert errors
    assert any("flow-timeline.jsonl" in error for error in errors)

    mutated = copy.deepcopy(base)
    text01 = mutated["snapshots"]["after_ticket_01"]["ticket_files_worktree"]["01"]
    assert "Статус: принят 2026-12-27" in text01
    mutated["snapshots"]["after_ticket_01"]["ticket_files_worktree"]["01"] = (
        text01.replace(
            "Статус: принят 2026-12-27", "Статус: принят 2026-12-28", 1))
    assert mutated != base
    errors = _protocol_errors(mutated)
    assert errors
    assert any("статусы тикета 01" in error for error in errors)

    mutated = copy.deepcopy(base)
    children = mutated["metrics"]["child_sessions"]
    assert isinstance(children, list)
    mutated["metrics"]["child_count"] = len(children) + 1
    assert mutated != base
    errors = _protocol_errors(mutated)
    assert errors
    assert any("child_count" in error for error in errors)

    mutated = copy.deepcopy(base)
    routes = mutated["metrics"]["routes_log_entries"]
    assert isinstance(routes, list) and routes
    routes[0]["route"] = "other-route"
    assert mutated != base
    errors = _protocol_errors(mutated)
    assert errors
    assert any("routes_log_entries" in error for error in errors)

    mutated = copy.deepcopy(base)
    protocol_text = mutated["texts"]["live-probe-protocol.md"]
    duration = re.search(
        r"Длительность прогона:\s*(\d+(?:\.\d+)?)\s*мин", protocol_text)
    assert duration is not None
    new_minutes = f"{float(duration.group(1)) + 1:g}"
    mutated["texts"]["live-probe-protocol.md"] = (
        protocol_text[:duration.start(1)]
        + new_minutes
        + protocol_text[duration.end(1):]
    )
    assert mutated != base
    errors = _protocol_errors(mutated)
    assert errors
    assert any("длительность прогона не равна" in error for error in errors)

    mutated = copy.deepcopy(base)
    protocol_text = mutated["texts"]["live-probe-protocol.md"]
    token_match = re.search(r"outputTokens\s*—\s*(\d+)", protocol_text)
    assert token_match is not None
    mutated["texts"]["live-probe-protocol.md"] = (
        protocol_text[:token_match.start(1)]
        + str(int(token_match.group(1)) + 1)
        + protocol_text[token_match.end(1):]
    )
    assert mutated != base
    errors = _protocol_errors(mutated)
    assert errors
    assert any("итог outputTokens" in error for error in errors)

    mutated = copy.deepcopy(base)
    protocol_text = mutated["texts"]["live-probe-protocol.md"]
    changed_protocol, changed = re.subn(
        r"(merge-base`\s*=\s*`)[0-9a-f]{40}(`)",
        lambda match: match.group(1) + "1" * 40 + match.group(2),
        protocol_text,
        count=1,
    )
    assert changed == 1
    mutated["texts"]["live-probe-protocol.md"] = changed_protocol
    assert mutated != base
    errors = _protocol_errors(mutated)
    assert errors
    assert any("merge_base_ref_sha" in error for error in errors)

    mutated = copy.deepcopy(base)
    protocol_text = mutated["texts"]["live-probe-protocol.md"]
    source_section = re.search(
        r"(?ms)^## Поколение скиллов[ \t]*\n(.*?)(?=^## |\Z)", protocol_text)
    assert source_section is not None
    source_sha_match = re.search(
        r"(?<![0-9a-f])([0-9a-f]{40})(?![0-9a-f])", source_section.group(1))
    assert source_sha_match is not None
    mutated["texts"]["live-probe-protocol.md"] = protocol_text.replace(
        source_sha_match.group(1), "2" * 40, 1)
    assert mutated != base
    errors = _protocol_errors(mutated)
    assert errors
    assert any("sha коммита источника" in error for error in errors)

    mutated = copy.deepcopy(base)
    install_text = mutated["texts"]["install.log"]
    source_head = re.search(
        r"(?m)^source_rev_parse_HEAD:\s*([0-9a-f]{40})\s*$", install_text)
    assert source_head is not None
    mutated["texts"]["install.log"] = (
        install_text[:source_head.start(1)]
        + "3" * 40
        + install_text[source_head.end(1):]
    )
    assert mutated != base
    errors = _protocol_errors(mutated)
    assert errors
    assert any("source_rev_parse_HEAD" in error for error in errors)

    mutated = copy.deepcopy(base)
    worktree_text = mutated["texts"]["worktree-lists.log"]
    worktree_main = re.search(
        r"(?m)^main_sha:\s*([0-9a-f]{40})\s*$", worktree_text)
    assert worktree_main is not None
    mutated["texts"]["worktree-lists.log"] = (
        worktree_text[:worktree_main.start(1)]
        + "4" * 40
        + worktree_text[worktree_main.end(1):]
    )
    assert mutated != base
    errors = _protocol_errors(mutated)
    assert errors
    assert any("worktree-lists.log" in error for error in errors)

    mutated = copy.deepcopy(base)
    mutated["snapshots"] = []
    assert mutated != base
    assert _protocol_errors(mutated) != []

    mutated = copy.deepcopy(base)
    mutated["snapshots"]["after_ticket_01"] = []
    assert mutated != base
    assert _protocol_errors(mutated) != []

    mutated = copy.deepcopy(base)
    mutated["snapshots"]["after_ticket_01"]["ticket_statuses_worktree"] = (
        "Статус: принят 2026-12-27")
    assert mutated != base
    assert _protocol_errors(mutated) != []

    mutated = copy.deepcopy(base)
    mutated["metrics"]["child_sessions"] = {}
    assert mutated != base
    assert _protocol_errors(mutated) != []

    mutated = copy.deepcopy(base)
    mutated["timeline"] = {}
    assert mutated != base
    assert _protocol_errors(mutated) != []

    mutated = copy.deepcopy(base)
    mutated["texts"] = []
    assert mutated != base
    assert _protocol_errors(mutated) != []


def test_live_probe_environment_and_cleanup() -> None:
    """spec: docs/plans/unit-worktree.md#Г8 — безопасность среды и уборка:
    слепки живого дилера до и после совпадают, основной хост на 3080 жив,
    у клона не было origin, временный корень и TMPDIR удалены с логом
    test -e, скан секретов чист; мутации копии evidence на диске ext4
    вне /tmp краснят проверку."""
    assert _environment_errors(EVIDENCE) == []

    cache_root = Path.home() / ".cache"
    cache_root.mkdir(parents=True, exist_ok=True)
    environment_error = "environment-and-cleanup.log: HEAD живого дилера после пробы не равен слепку до"
    base_log = (EVIDENCE / "environment-and-cleanup.log").read_text("utf-8")
    head_line = re.search(r"(?m)^live dealer HEAD after:\s*(\S+)\s*$", base_log)
    assert head_line is not None

    with tempfile.TemporaryDirectory(prefix="unit-worktree-probe-test-", dir=cache_root) as temp:
        copy_dir = _copy_evidence(Path(temp))
        mutated_log = base_log.replace(
            f"live dealer HEAD after: {head_line.group(1)}",
            "live dealer HEAD after: " + "0" * 40,
            1,
        )
        assert mutated_log != base_log
        (copy_dir / "environment-and-cleanup.log").write_text(mutated_log, "utf-8")
        errors = _environment_errors(copy_dir)
        assert errors
        assert any(environment_error in error for error in errors)

    with tempfile.TemporaryDirectory(prefix="unit-worktree-probe-test-", dir=cache_root) as temp:
        copy_dir = _copy_evidence(Path(temp))
        original = (copy_dir / "environment-and-cleanup.log").read_text("utf-8")
        mutated_log, changed = re.subn(
            r'(?m)^(\$ test -e \S+; echo "exit code: \$\?"\n)exit code: 1$',
            r"\g<1>exit code: 0",
            original,
            count=1,
        )
        assert changed == 1
        assert mutated_log != original
        (copy_dir / "environment-and-cleanup.log").write_text(mutated_log, "utf-8")
        errors = _environment_errors(copy_dir)
        assert errors
        assert any("не удалён" in error for error in errors)

    with tempfile.TemporaryDirectory(prefix="unit-worktree-probe-test-", dir=cache_root) as temp:
        copy_dir = _copy_evidence(Path(temp))
        original = (copy_dir / "environment-and-cleanup.log").read_text("utf-8")
        removed = re.sub(
            r'(?m)^\$ test -e \S+/tmpdir; echo "exit code: \$\?"\nexit code: 1\n',
            "",
            original,
            count=1,
        )
        assert removed != original
        (copy_dir / "environment-and-cleanup.log").write_text(removed, "utf-8")
        errors = _environment_errors(copy_dir)
        assert errors
        assert any("/tmpdir" in error for error in errors)

    with tempfile.TemporaryDirectory(prefix="unit-worktree-probe-test-", dir=cache_root) as temp:
        copy_dir = _copy_evidence(Path(temp))
        leaked = copy_dir / "live-probe-protocol.md"
        original = leaked.read_text("utf-8")
        leaked.write_text(original + "\nсекрет: ?token=abc123\n", "utf-8")
        assert leaked.read_text("utf-8") != original
        errors = _environment_errors(copy_dir)
        assert errors
        assert any("token-query" in error for error in errors)

    with tempfile.TemporaryDirectory(prefix="unit-worktree-probe-test-", dir=cache_root) as temp:
        copy_dir = _copy_evidence(Path(temp))
        scan_path = copy_dir / "secret-scan.log"
        original = scan_path.read_text("utf-8")
        mutated_scan = original.replace("matches: 0", "matches: 5", 1)
        assert mutated_scan != original
        scan_path.write_text(mutated_scan, "utf-8")
        errors = _environment_errors(copy_dir)
        assert errors
        assert any("secret-scan.log" in error for error in errors)

    with tempfile.TemporaryDirectory(prefix="unit-worktree-probe-test-", dir=cache_root) as temp:
        copy_dir = _copy_evidence(Path(temp))
        (copy_dir / "flow-snapshots.json").write_text("{broken", "utf-8")
        errors = _environment_errors(copy_dir)
        assert errors
        assert any("flow-snapshots.json" in error for error in errors)

    with tempfile.TemporaryDirectory(prefix="unit-worktree-probe-test-", dir=cache_root) as temp:
        copy_dir = _copy_evidence(Path(temp))
        (copy_dir / "live-probe-protocol.md").write_bytes(b"\xff\xfe")
        errors = _environment_errors(copy_dir)
        assert errors
        assert any(
            "live-probe-protocol.md" in error and "UTF-8" in error
            for error in errors
        )

    with tempfile.TemporaryDirectory(prefix="unit-worktree-probe-test-", dir=cache_root) as temp:
        copy_dir = _copy_evidence(Path(temp))
        log_path = copy_dir / "environment-and-cleanup.log"
        original = log_path.read_text("utf-8")
        port_match = re.search(r"(?m)^probe host port:\s*(\d+)\s*$", original)
        assert port_match is not None
        old_listen = f"probe host port {port_match.group(1)} listens: 0"
        new_listen = f"probe host port {port_match.group(1)} listens: 1"
        mutated_log = original.replace(old_listen, new_listen, 1)
        assert mutated_log != original
        log_path.write_text(mutated_log, "utf-8")
        errors = _environment_errors(copy_dir)
        assert errors
        assert any("пробный хост" in error for error in errors)
