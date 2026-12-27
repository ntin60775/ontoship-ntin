"""The spawn-fresh-layout transition package (spawn-fresh-layout 04).

The package checks active consumer units for tickets that still mention a
removed spawn-batch tool. The check prints relative ticket paths and exits 1;
a clean consumer exits 0; a wrong call exits 2. The script never rewrites
consumer files and never touches ``layouts.yaml``.

spec: docs/plans/spawn-fresh-layout.md#Г6 — пакет migrate находит активные
      тикеты потребителя со снятыми инструментами пачек спавна; чистый
      юнит, отчёты 00-*, UI-сценарии и закрытые юниты дают код 0
"""
from __future__ import annotations

import hashlib
import os
import stat
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PACKAGE = REPO / "upgrade" / "packages" / "spawn-fresh-layout"
SCRIPT = PACKAGE / "apply.sh"
MANIFEST = PACKAGE / "manifest.yaml"

SUCCESS = "в активных тикетах открытых юнитов нет снятых инструментов пачек спавна"
CHECK = ('bash "$UPGRADE_PRODUCER/upgrade/packages/spawn-fresh-layout/'
         'apply.sh" check "$UPGRADE_CONSUMER"')


def _plan(title: str, unit: str) -> str:
    return (
        "---\n"
        "node_type: plan\n"
        f"title: {title}\n"
        "status: active\n"
        f"unit: {unit}\n"
        "---\n\n"
        f"# {title}\n"
    )


def _write(root: Path, rel: str, body: str | bytes) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(body, bytes):
        path.write_bytes(body)
    else:
        path.write_text(body, "utf-8")
    return path


def _tree(root: Path, plans: dict[str, str],
          tickets: dict[tuple[str, str], str | bytes]) -> None:
    for slug, unit in plans.items():
        _write(root, f"docs/plans/{slug}.md", _plan(f"{slug} — юнит", unit))
    for (slug, name), body in tickets.items():
        _write(root, f"tickets/{slug}/{name}", body)


def _run(consumer: Path | None, *args: str) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ, UPGRADE_PRODUCER=str(REPO))
    if consumer is not None:
        env["UPGRADE_CONSUMER"] = str(consumer)
    return subprocess.run(
        ["bash", str(SCRIPT), *args],
        capture_output=True, text=True, encoding="utf-8", env=env,
    )


def _tickets_bytes(root: Path) -> dict[str, bytes]:
    base = root / "tickets"
    if not base.exists():
        return {}
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(base.rglob("*"))
        if path.is_file()
    }


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _assert_finding(result: subprocess.CompletedProcess[str], rel: str,
                    root: Path) -> None:
    prefix = f"{rel}:"
    lines = [line for line in result.stdout.splitlines()
             if line.startswith(prefix)]
    assert lines, (
        f"ожидалась строка находки с началом {prefix!r}: "
        f"{result.stdout + result.stderr}"
    )
    assert lines[0][len(prefix):].strip(), (
        f"причина находки пуста: {lines[0]!r}"
    )
    assert str(root) not in result.stdout, (
        f"путь находки должен быть относительным, а не {root}: {result.stdout}"
    )


def test_spawn_fresh_package_check(tmp_path: Path) -> None:
    """spec: docs/plans/spawn-fresh-layout.md#Г6 — Г6: чистый активный юнит
    даёт 0; вызов и одно упоминание в активном тикете дают 1 и путь;
    отчёты 00-*, UI-сценарии и закрытый юнит дают 0; 1-a.md даёт 1; CRLF
    даёт 1; неверные аргументы дают 2 и причину; layouts.yaml и тикеты не
    изменяются; нечитаемые план и тикет дают 2 и причину."""
    assert MANIFEST.is_file(), (
        f"пакет spawn-fresh-layout ещё не создан: нет {MANIFEST}"
    )
    assert SCRIPT.is_file(), (
        f"пакет spawn-fresh-layout ещё не создан: нет {SCRIPT}"
    )

    # Манифест: поля по шагу 2 тикета, без снятого поля to.
    manifest = MANIFEST.read_text("utf-8")
    assert "id: spawn-fresh-layout" in manifest
    assert "kind: migrate" in manifest
    assert "applies_when: []" in manifest
    assert "on_inapplicable: stop" in manifest
    assert not any(line.strip().startswith("to:")
                   for line in manifest.splitlines()), (
        "манифест не должен нести снятое поле to"
    )
    assert CHECK in manifest
    assert f'expect: "{SUCCESS}"' in manifest
    assert "evidence: upgrade/packages/spawn-fresh-layout/apply.sh" in manifest
    assert sum(1 for line in manifest.splitlines()
               if line.strip().startswith("- type:")) == 1
    assert "- type: check" in manifest

    # Скрипт: шебанг, строгий режим, исполняемость, нет обращения к layouts.yaml.
    script = SCRIPT.read_text("utf-8")
    assert script.startswith("#!/usr/bin/env bash\n")
    assert "set -euo pipefail" in script
    assert "layouts.yaml" not in script
    assert "spawn_batch_begin" in script
    assert "spawn_batch_end" in script
    assert os.access(SCRIPT, os.X_OK)
    # git хранит только бит исполняемости: групповые и прочие права рабочей
    # копии зависят от umask (0002 даёт 0o775, 0077 даёт 0o700). Проверяем
    # бит исполняемости владельца, а git-режим 100755 читаем из индекса.
    mode = stat.S_IMODE(SCRIPT.stat().st_mode)
    assert mode & stat.S_IXUSR, (
        f"права apply.sh: {oct(mode)}, нет бита исполняемости владельца"
    )
    if (REPO / ".git").exists():
        git = subprocess.run(
            ["git", "ls-files", "-s", "--",
             "upgrade/packages/spawn-fresh-layout/apply.sh"],
            cwd=REPO, capture_output=True, text=True, encoding="utf-8",
        )
        assert git.returncode == 0, git.stderr
        entries = git.stdout.split()
        assert entries, "apply.sh не найден в индексе git"
        assert entries[0] == "100755", (
            f"git-режим apply.sh: {entries[0]}, ждали 100755"
        )

    # 1. Чистый активный юнит даёт код 0 и строку успеха.
    clean = tmp_path / "clean"
    _tree(clean, {"alpha": "open"},
          {("alpha", "01-a.md"): "# 01 — тикет\n\nПроверьте результат.\n"})
    before = _tickets_bytes(clean)
    result = _run(clean, "check", str(clean))
    assert result.returncode == 0, result.stdout + result.stderr
    assert SUCCESS in result.stdout
    assert _tickets_bytes(clean) == before
    assert not (clean / "layouts.yaml").exists()

    # 2. Инструкция вызова spawn_batch_begin даёт код 1 и путь.
    call = tmp_path / "call"
    _tree(call, {"alpha": "open"},
          {("alpha", "01-a.md"):
           "# 01 — тикет\n\nВызовите `spawn_batch_begin` для старта.\n"})
    before = _tickets_bytes(call)
    result = _run(call, "check", str(call))
    assert result.returncode == 1, result.stdout + result.stderr
    _assert_finding(result, "tickets/alpha/01-a.md", call)
    assert _tickets_bytes(call) == before

    # 3. Одно упоминание spawn_batch_end без команды даёт код 1.
    mention = tmp_path / "mention"
    _tree(mention, {"alpha": "open"},
          {("alpha", "01-b.md"):
           "# 01 — тикет\n\nИмя spawn_batch_end упомянуто без команды.\n"})
    result = _run(mention, "check", str(mention))
    assert result.returncode == 1, result.stdout + result.stderr
    _assert_finding(result, "tickets/alpha/01-b.md", mention)

    # 4. Пропуски: 00-*, UI-сценарии, leads.md, notes.txt, evidence.
    skipped = tmp_path / "skipped"
    _tree(skipped, {"alpha": "open"}, {
        ("alpha", "00-logic-spec.md"): "spawn_batch_begin в отчёте\n",
        ("alpha", "01-ui-scenario.md"): "spawn_batch_end в сценарии\n",
        ("alpha", "1-ui-scenario.md"): "spawn_batch_begin в сценарии\n",
        ("alpha", "leads.md"): "spawn_batch_begin в заметках лида\n",
        ("alpha", "notes.txt"): "spawn_batch_end в заметке\n",
        ("alpha", "01-evidence/log.md"): "spawn_batch_begin в evidence\n",
    })
    result = _run(skipped, "check", str(skipped))
    assert result.returncode == 0, result.stdout + result.stderr
    assert "spawn_batch" not in result.stdout

    # 5. Тикет с однозначным номером 1-a.md проверяется.
    one_digit = tmp_path / "one-digit"
    _tree(one_digit, {"alpha": "open"},
          {("alpha", "1-a.md"):
           "# 1 — тикет\n\nВызовите `spawn_batch_begin`.\n"})
    result = _run(one_digit, "check", str(one_digit))
    assert result.returncode == 1, result.stdout + result.stderr
    _assert_finding(result, "tickets/alpha/1-a.md", one_digit)

    # 6. Закрытый юнит (unit: done) не проверяется.
    closed = tmp_path / "closed"
    _tree(closed, {"alpha": "done"},
          {("alpha", "01-old.md"):
           "# 01 — старый тикет\n\nВызовите `spawn_batch_begin`.\n"})
    result = _run(closed, "check", str(closed))
    assert result.returncode == 0, result.stdout + result.stderr
    assert "tickets/alpha/01-old.md" not in result.stdout

    # 7. CRLF в плане и тикете не скрывает вызов.
    crlf = tmp_path / "crlf"
    _tree(crlf, {"alpha": "open"}, {})
    _write(crlf, "docs/plans/alpha.md",
           _plan("alpha — юнит", "open").replace("\n", "\r\n").encode("utf-8"))
    _write(crlf, "tickets/alpha/01-crlf.md",
           "# 01 — тикет\r\n\r\nВызовите `spawn_batch_end`.\r\n"
           .encode("utf-8"))
    result = _run(crlf, "check", str(crlf))
    assert result.returncode == 1, result.stdout + result.stderr
    _assert_finding(result, "tickets/alpha/01-crlf.md", crlf)

    # 8. Последняя строка без перевода строки тоже проверяется.
    no_newline = tmp_path / "no-newline"
    _tree(no_newline, {"alpha": "open"},
          {("alpha", "01-last.md"): "spawn_batch_begin"})
    result = _run(no_newline, "check", str(no_newline))
    assert result.returncode == 1, result.stdout + result.stderr
    _assert_finding(result, "tickets/alpha/01-last.md", no_newline)

    # 9. Все находки всех активных юнитов печатаются до выхода с кодом 1.
    many = tmp_path / "many"
    _tree(many, {"alpha": "open", "beta": "open"}, {
        ("alpha", "01-a.md"): "spawn_batch_begin\n",
        ("beta", "02-b.md"): "spawn_batch_end\n",
    })
    result = _run(many, "check", str(many))
    assert result.returncode == 1, result.stdout + result.stderr
    _assert_finding(result, "tickets/alpha/01-a.md", many)
    _assert_finding(result, "tickets/beta/02-b.md", many)

    # 10. Пустой каталог планов не ошибка.
    empty = tmp_path / "empty"
    (empty / "docs" / "plans").mkdir(parents=True)
    result = _run(empty, "check", str(empty))
    assert result.returncode == 0, result.stdout + result.stderr
    assert SUCCESS in result.stdout

    # 11. Неверные аргументы дают код 2 и причину в stderr.
    consumer = tmp_path / "args"
    _tree(consumer, {"alpha": "open"}, {})
    for bad in (
        _run(consumer),
        _run(consumer, "run", str(consumer)),
        _run(consumer, "check"),
        _run(consumer, "check", str(tmp_path / "missing-consumer")),
    ):
        assert bad.returncode == 2, bad.stdout + bad.stderr
        assert bad.stderr.strip(), "причина отказа должна быть в stderr"

    # 12. layouts.yaml не меняется на стенде с файлом и не создаётся без него.
    with_layout = tmp_path / "with-layouts"
    _tree(with_layout, {"alpha": "open"},
          {("alpha", "01-a.md"): "spawn_batch_begin\n"})
    layout = _write(with_layout, "layouts.yaml", "control: value\n")
    layout_before = layout.read_bytes()
    layout_digest = _digest(layout)
    tickets_before = _tickets_bytes(with_layout)
    result = _run(with_layout, "check", str(with_layout))
    assert result.returncode == 1, result.stdout + result.stderr
    assert layout.read_bytes() == layout_before
    assert _digest(layout) == layout_digest
    assert _tickets_bytes(with_layout) == tickets_before

    # 13. Нечитаемый план активного юнита даёт код 2 и причину в stderr.
    # 14. Нечитаемый тикет активного юнита даёт код 2 и причину в stderr.
    # Root читает файл с правами 000, поэтому стенд выполняется без root.
    if hasattr(os, "geteuid") and os.geteuid() != 0:
        bad_plan = tmp_path / "unreadable-plan"
        _tree(bad_plan, {"alpha": "open"},
              {("alpha", "01-a.md"): "spawn_batch_begin\n"})
        plan_path = bad_plan / "docs" / "plans" / "alpha.md"
        plan_path.chmod(0)
        try:
            assert not os.access(plan_path, os.R_OK), (
                "chmod(0) не снял право чтения: стенд недостоверен"
            )
            result = _run(bad_plan, "check", str(bad_plan))
        finally:
            plan_path.chmod(0o644)
        assert result.returncode == 2, result.stdout + result.stderr
        assert result.stderr.strip(), "причина отказа должна быть в stderr"
        assert SUCCESS not in result.stdout

        bad_ticket = tmp_path / "unreadable-ticket"
        _tree(bad_ticket, {"alpha": "open"},
              {("alpha", "01-u.md"): "spawn_batch_begin\n"})
        ticket_path = bad_ticket / "tickets" / "alpha" / "01-u.md"
        ticket_path.chmod(0)
        try:
            assert not os.access(ticket_path, os.R_OK), (
                "chmod(0) не снял право чтения: стенд недостоверен"
            )
            result = _run(bad_ticket, "check", str(bad_ticket))
        finally:
            ticket_path.chmod(0o644)
        assert result.returncode == 2, result.stdout + result.stderr
        assert result.stderr.strip(), "причина отказа должна быть в stderr"
        assert SUCCESS not in result.stdout
