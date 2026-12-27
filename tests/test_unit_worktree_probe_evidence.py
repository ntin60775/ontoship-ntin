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
    except OSError:
        return None


def _read_json(path: Path) -> tuple[object | None, str | None]:
    try:
        return json.loads(path.read_text("utf-8")), None
    except OSError as exc:
        return None, f"{path.name}: {exc}"
    except json.JSONDecodeError as exc:
        return None, f"{path.name}: некорректный JSON: {exc}"


def _load_protocol_evidence(ev: Path) -> dict:
    """Read protocol evidence into memory; never raise on missing or broken files."""
    errors: list[str] = []
    snapshots, snapshot_error = _read_json(ev / "flow-snapshots.json")
    if snapshot_error:
        errors.append(snapshot_error)
    metrics, metrics_error = _read_json(ev / "sessions-metrics.json")
    if metrics_error:
        errors.append(metrics_error)
    texts: dict[str, str] = {}
    for name in PROTOCOL_FILES:
        text = _read_text(ev / name)
        if text is None:
            if name not in ("flow-snapshots.json", "sessions-metrics.json"):
                errors.append(f"не прочитан {name}")
            continue
        texts[name] = text
    if (ev / "flow-failure.log").exists():
        errors.append("flow-failure.log: поток остановлен на вопросе или таймауте")
    return {
        "load_errors": errors,
        "snapshots": snapshots if isinstance(snapshots, dict) else {},
        "metrics": metrics if isinstance(metrics, dict) else {},
        "texts": texts,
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


def _statuses(snapshot: object, section: str, ticket: str) -> list[str]:
    return _strings(_get(snapshot, section, ticket))


def _protocol_errors(ev: Path | dict) -> list[str]:
    """All protocol violations; accepts an evidence dir or an in-memory image."""
    data = _load_protocol_evidence(ev) if isinstance(ev, Path) else ev
    errors = list(data.get("load_errors", []))
    snapshots = data.get("snapshots") or {}
    metrics = data.get("metrics") or {}
    texts = data.get("texts") or {}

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

    before = _get(snapshots, "before") or {}
    after01 = _get(snapshots, "after_ticket_01") or {}
    after02 = _get(snapshots, "after_ticket_02_before_merge") or {}
    final = _get(snapshots, "final") or {}
    session = _get(snapshots, "session") or {}

    if not _get(before, "main_sha"):
        errors.append("flow-snapshots.json: нет before.main_sha")
    for name, snapshot in (("after_ticket_01", after01),
                           ("after_ticket_02_before_merge", after02)):
        if not isinstance(snapshot, dict) or not snapshot.get("captured"):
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

    t01_after01 = _statuses(after01, "ticket_statuses_worktree", "01")
    t02_after01 = _statuses(after01, "ticket_statuses_worktree", "02")
    if len(t01_after01) != 1 or not t01_after01[0].startswith("Статус: принят "):
        errors.append("after_ticket_01: у тикета 01 нет ровно одной строки принятия")
    elif not ACCEPTED_DATE_RE.match(t01_after01[0]):
        errors.append("after_ticket_01: строка принятия тикета 01 без даты")
    if any("Статус: влит" in line for line in t01_after01):
        errors.append("after_ticket_01: у тикета 01 есть строка влития до слияния")
    if t02_after01:
        errors.append("after_ticket_01: у тикета 02 уже есть строка статуса")
    for ticket in ("01", "02"):
        if _statuses(after01, "ticket_statuses_main", ticket):
            errors.append(f"after_ticket_01: у тикета {ticket} есть статус в main до слияния")

    for ticket in ("01", "02"):
        lines = _statuses(after02, "ticket_statuses_worktree", ticket)
        if len(lines) != 1 or not lines[0].startswith("Статус: принят "):
            errors.append(
                f"after_ticket_02_before_merge: у тикета {ticket} нет ровно одной строки принятия")
        elif not ACCEPTED_DATE_RE.match(lines[0]):
            errors.append(
                f"after_ticket_02_before_merge: строка принятия тикета {ticket} без даты")
        if _statuses(after02, "ticket_statuses_main", ticket):
            errors.append(f"after_ticket_02_before_merge: у тикета {ticket} есть статус в main до слияния")

    for ticket in ("01", "02"):
        lines = _statuses(final, "ticket_statuses_main", ticket)
        if len(lines) != 1:
            errors.append(
                f"final: у тикета {ticket} на main не ровно одна строка статуса")
        elif not MERGED_DATE_RE.match(lines[0]):
            errors.append(
                f"final: у тикета {ticket} на main статус не формата «Статус: влит <дата>»")
        accepted = _strings(_get(final, "accepted_lines_main", ticket))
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

    children = _get(metrics, "child_sessions")
    if not isinstance(children, list) or not children:
        errors.append("sessions-metrics.json: список дочерних сессий пуст")
        children = []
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

    protocol = texts.get("live-probe-protocol.md", "")
    for child in children:
        if isinstance(child, dict) and child.get("session_id") not in protocol:
            errors.append(
                f"live-probe-protocol.md: нет дочерней сессии {child.get('session_id')}")
    if not re.search(r"Длительность прогона:\s*\d+(?:\.\d+)?\s*мин", protocol):
        errors.append("live-probe-protocol.md: нет строки длительности прогона в минутах")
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

    if "origin absent: YES" not in log:
        errors.append("environment-and-cleanup.log: не подтверждено отсутствие origin у клона")
    snapshots, _ = _read_json(ev / "flow-snapshots.json")
    if isinstance(snapshots, dict):
        if _get(snapshots, "before", "remotes"):
            errors.append("flow-snapshots.json: before.remotes не пуст")
        if _get(snapshots, "final", "remotes"):
            errors.append("flow-snapshots.json: final.remotes не пуст")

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

    mutated = copy.deepcopy(base)
    mutated["snapshots"]["after_ticket_02_before_merge"]["worktree_path"] = (
        "/home/prog7/.cache/unit-worktree-probe-other/dealer-clone/.agents/worktrees/other")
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
