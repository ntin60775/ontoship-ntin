"""Contract and behaviour of the pack gate runner (standards-autoship 05).

The core executes the pack gates: ``skills/pack/run_gates.py`` reads the
manifests of the packs installed in ``<project>/.agents/packs/`` and runs
every gate command as an argument list without shell interpretation, in the
project environment, comparing the exit code with ``expect_exit``. The
contour: green — exit 0 with a per-gate line and a summary; a red gate —
exit 1 naming the gate, the expected and the actual code and the command
output; a contract or usage violation — the named refusal of the validator
(stderr, exit 2, empty stdout). No packs — a named zero, exit 0. The output
is UTF-8 regardless of the locale (the cli-utf8 idiom); untrusted text is
redacted at the boundary; a gate longer than the timeout is red with a named
reason.

The marker-gate case is the target test of the ticket's demo path: the gate
falls on the broken toy diff and passes after the fix — the executor reads
the output, a green summary without the read output is not a proof.

spec: docs/plans/standards-autoship.md#Г8 — «Готово» 8: шаг механических
      гейтов пака, конфиги-данные исполняет ядро в окружении проекта
spec: docs/plans/standards-autoship.md#Г8 — конфиги гейтов пака —
      данные, которые исполняет ядро; валидатор проверяет схему, не семантику
target: standards-autoship 05 demo — гейт умеет падать и проходит после
      правки игрушечного диффа (marker-gate)
invariant: docs/plans/core-kb.md#критерии-готовности — движки метода только stdlib
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
BUNDLE = REPO / "skills" / "pack"
RUNNER = BUNDLE / "run_gates.py"
REFERENCE = BUNDLE / "reference-pack"


def _run(args: list[str], env: dict | None = None,
         timeout: float = 60) -> subprocess.CompletedProcess:
    full_env = dict(os.environ)
    if env:
        full_env.update(env)
    return subprocess.run([sys.executable, str(RUNNER), *args],
                          capture_output=True, text=True, encoding="utf-8",
                          env=full_env, timeout=timeout)


def _pack(root: Path, name: str, gates: list[dict]) -> Path:
    """A minimal valid pack with the given gates under the project pack root."""
    pack = root / ".agents" / "packs" / name
    pack.mkdir(parents=True)
    manifest = {"name": name, "type": "team", "version": "1.0.0",
                "gates": gates}
    (pack / "manifest.json").write_text(json.dumps(manifest), "utf-8")
    return pack


def _install_reference(root: Path) -> Path:
    target = root / ".agents" / "packs" / "reference-pack"
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(REFERENCE, target)
    return target


def _append_command(marker: str) -> list[str]:
    code = ("import pathlib; "
            "pathlib.Path('calls.txt').open('a', encoding='utf-8')"
            f".write({marker!r} + '\\n')")
    return ["python3", "-c", code]


def _alive(pid: int) -> bool:
    stat = Path(f"/proc/{pid}/stat")
    if stat.exists():
        try:
            rest = stat.read_text("utf-8").rsplit(")", 1)[1].split()
        except OSError:
            return False
        return rest[0] != "Z"
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


@pytest.fixture()
def runner():
    """The runner module imported by path, the bundle dir on sys.path."""
    sys.path.insert(0, str(BUNDLE))
    try:
        spec = importlib.util.spec_from_file_location("run_gates", RUNNER)
        module = importlib.util.module_from_spec(spec)
        sys.modules["run_gates"] = module
        spec.loader.exec_module(module)
        yield module
    finally:
        sys.path.remove(str(BUNDLE))
        sys.modules.pop("run_gates", None)


def test_runner_is_a_stdlib_bundle_file():
    """spec: docs/plans/standards-autoship.md#Г8 — исполнитель гейтов
    лежит в бандле pack рядом с валидатором, только stdlib."""
    assert RUNNER.is_file(), "the gate runner is missing from the pack bundle"
    source = RUNNER.read_text("utf-8")
    for line in source.splitlines():
        if line.startswith(("import ", "from ")):
            module = line.split()[1].split(".")[0]
            assert module in sys.stdlib_module_names or module == "validate_pack", \
                f"non-stdlib import {module!r}"


def test_usage_refusals_are_named(tmp_path: Path):
    """spec: docs/plans/standards-autoship.md#Г8 — usage-ошибки и
    нарушения контракта — именованный отказ: stderr, exit 2, stdout пустой."""
    no_args = _run([])
    assert no_args.returncode == 2
    assert no_args.stdout == ""
    assert no_args.stderr.strip()

    missing = _run([str(tmp_path / "absent")])
    assert missing.returncode == 2
    assert missing.stdout == ""
    assert "не существует" in missing.stderr

    a_file = tmp_path / "file"
    a_file.write_text("x", "utf-8")
    not_dir = _run([str(a_file)])
    assert not_dir.returncode == 2
    assert not_dir.stdout == ""
    assert "каталог" in not_dir.stderr


def test_no_packs_is_a_named_zero(tmp_path: Path):
    """spec: docs/plans/standards-autoship.md#Г8 — паков нет: шаг
    называет ноль, контур зелёный."""
    result = _run([str(tmp_path)])
    assert result.returncode == 0
    assert "паков нет: гейтов 0" in result.stdout

    (tmp_path / ".agents" / "packs").mkdir(parents=True)
    empty = _run([str(tmp_path)])
    assert empty.returncode == 0
    assert "паков нет: гейтов 0" in empty.stdout


def test_reference_pack_gate_runs_green(tmp_path: Path):
    """spec: docs/plans/standards-autoship.md#Г8 — гейт эталонного пака
    исполняется в окружении проекта, вывод прочитан: строка на гейт, вывод
    команды и зелёная сводка."""
    _install_reference(tmp_path)
    result = _run([str(tmp_path)])
    assert result.returncode == 0, result.stderr
    assert "✓ гейт reference-pack/reference-gate: exit 0" in result.stdout
    assert "reference gate: ok" in result.stdout
    assert "✓ гейты паков: 1 пройдено" in result.stdout


def test_gate_falls_on_the_broken_diff_and_passes_after_the_fix(tmp_path: Path):
    """target: standards-autoship 05 demo — гейт умеет падать и проходит
    после правки: marker-gate красен на игрушечном диффе без маркера и
    зелёный после правки; ожидание — из контракта гейта (expect_exit 0),
    не пересчитано кодом теста."""
    _pack(tmp_path, "toy-pack", [{
        "name": "marker-gate",
        "command": ["python3", "-c",
                    "import pathlib, sys; "
                    "sys.exit(0 if pathlib.Path('marker.txt').is_file() else 1)"],
    }])
    red = _run([str(tmp_path)])
    assert red.returncode == 1
    assert "✗ гейт toy-pack/marker-gate" in red.stdout
    assert "ожидался exit 0, получен 1" in red.stdout
    assert "1 из 1 красные" in red.stdout

    (tmp_path / "marker.txt").write_text("fixed\n", "utf-8")
    green = _run([str(tmp_path)])
    assert green.returncode == 0, green.stdout
    assert "✓ гейт toy-pack/marker-gate: exit 0" in green.stdout
    assert "✓ гейты паков: 1 пройдено" in green.stdout


def test_expect_exit_is_compared_not_assumed(tmp_path: Path):
    """spec: docs/plans/standards-autoship.md#Г8 — код выхода сверяется
    с expect_exit манифеста: ненулевой ожидаемый код — штатный зелёный,
    расхождение — красный гейт."""
    _pack(tmp_path, "exit-pack", [
        {"name": "exit-three", "command": ["python3", "-c", "import sys; sys.exit(3)"],
         "expect_exit": 3},
    ])
    green = _run([str(tmp_path)])
    assert green.returncode == 0, green.stdout
    assert "✓ гейт exit-pack/exit-three: exit 3" in green.stdout

    _pack(tmp_path, "mismatch-pack", [
        {"name": "exit-three", "command": ["python3", "-c", "import sys; sys.exit(3)"],
         "expect_exit": 0},
    ])
    red = _run([str(tmp_path)])
    assert red.returncode == 1
    assert "✗ гейт mismatch-pack/exit-three" in red.stdout
    assert "ожидался exit 0, получен 3" in red.stdout


def test_command_runs_without_shell_interpretation(tmp_path: Path):
    """spec: docs/plans/standards-autoship.md#Г8 — команда гейта
    исполняется без shell-интерпретации: метасимволы — литералы аргумента,
    вторая команда не исполняется."""
    _pack(tmp_path, "shell-pack", [
        {"name": "literal", "command": ["echo", "hello; touch pwned"]},
    ])
    result = _run([str(tmp_path)])
    assert result.returncode == 0, result.stdout
    assert "hello; touch pwned" in result.stdout
    assert not (tmp_path / "pwned").exists(), "the shell interpreted the command"


def test_command_runs_in_the_project_environment(tmp_path: Path):
    """spec: docs/plans/standards-autoship.md#Г8 — гейты исполняются в
    окружении проекта: рабочий каталог команды — корень проекта."""
    _pack(tmp_path, "cwd-pack", [
        {"name": "cwd", "command": ["python3", "-c", "import os; print(os.getcwd())"]},
    ])
    result = _run([str(tmp_path)])
    assert result.returncode == 0, result.stdout
    assert str(tmp_path) in result.stdout


def test_missing_command_is_a_red_gate_not_a_crash(tmp_path: Path):
    """spec: docs/plans/standards-autoship.md#Г8 — ненайденная команда
    гейта — красный гейт с названной причиной, не краш исполнителя."""
    _pack(tmp_path, "absent-pack", [
        {"name": "absent", "command": ["no-such-command-sa05"]},
    ])
    result = _run([str(tmp_path)])
    assert result.returncode == 1
    assert "✗ гейт absent-pack/absent" in result.stdout
    assert "команда не найдена" in result.stdout


def test_invalid_manifest_is_the_validator_refusal(tmp_path: Path):
    """spec: docs/plans/standards-autoship.md#Г8 — невалидный
    манифест останавливает исполнение именованным отказом валидатора:
    stderr, exit 2, stdout пустой."""
    pack = tmp_path / ".agents" / "packs" / "broken-pack"
    pack.mkdir(parents=True)
    (pack / "manifest.json").write_text(
        json.dumps({"name": "broken-pack", "type": "guild", "version": "1.0.0"}),
        "utf-8")
    result = _run([str(tmp_path)])
    assert result.returncode == 2
    assert result.stdout == ""
    assert "type" in result.stderr


def test_mixed_packs_refuse_before_any_gate_runs(tmp_path: Path):
    """spec: docs/plans/standards-autoship.md#Г8 — контур отказа
    держится на нескольких паках: валидный пак раньше по сортировке не
    печатает гейты и не исполняет команды, когда манифест второго пака
    невалиден (правка панели среза: двухфазный прогон)."""
    _pack(tmp_path, "alpha-pack", [
        {"name": "ok", "command": ["python3", "-c",
                                   "import pathlib; pathlib.Path('side-effect').write_text('x')"]},
    ])
    broken = tmp_path / ".agents" / "packs" / "beta-pack"
    broken.mkdir(parents=True)
    (broken / "manifest.json").write_text(
        json.dumps({"name": "beta-pack", "type": "guild", "version": "1.0.0"}),
        "utf-8")
    result = _run([str(tmp_path)])
    assert result.returncode == 2
    assert result.stdout == "", "the refusal contour must stay empty on stdout"
    assert "type" in result.stderr
    assert not (tmp_path / "side-effect").exists(), \
        "a gate ran before the refusal — validation must precede execution"


def test_non_executable_command_is_a_red_gate_not_a_crash(tmp_path: Path):
    """spec: docs/plans/standards-autoship.md#Г8 — ошибка запуска
    команды (не только отсутствие файла) — красный гейт с названной
    причиной, не трейсбек исполнителя (правка панели среза)."""
    script = tmp_path / "gate.sh"
    script.write_text("#!/bin/sh\nexit 0\n", "utf-8")
    script.chmod(0o644)  # no execute bit: PermissionError on launch
    _pack(tmp_path, "perm-pack", [
        {"name": "perm", "command": [str(script)]},
    ])
    result = _run([str(tmp_path)])
    assert result.returncode == 1
    assert "✗ гейт perm-pack/perm" in result.stdout
    assert "команда не запускается" in result.stdout
    assert "Traceback" not in result.stderr


def test_packs_root_is_a_file_is_a_named_refusal(tmp_path: Path):
    """spec: docs/plans/standards-autoship.md#Г8 — битый канал
    установки (.agents/packs — файл) — именованный отказ, а не молчаливый
    названный ноль (правка панели среза)."""
    (tmp_path / ".agents").mkdir()
    (tmp_path / ".agents" / "packs").write_text("not a directory", "utf-8")
    result = _run([str(tmp_path)])
    assert result.returncode == 2
    assert result.stdout == ""
    assert "ожидается каталог паков" in result.stderr


def test_untrusted_output_is_redacted(tmp_path: Path):
    """invariant: docs/plans/core-kb.md#критерии-готовности — недоверенный текст на
    границе вывода: управляющие символы вывода команды заменяются видимым
    маркером, ANSI-инъекция не проходит."""
    _pack(tmp_path, "ansi-pack", [
        {"name": "ansi", "command": ["python3", "-c",
                                     "print('\\x1b[31mRED\\x1b[0m')"]},
    ])
    result = _run([str(tmp_path)])
    assert result.returncode == 0, result.stdout
    assert "\x1b" not in result.stdout
    assert "·[31mRED·[0m" in result.stdout


def test_output_is_utf8_in_the_c_locale(tmp_path: Path):
    """target: cli-utf8 — вывод исполнителя в UTF-8 независимо от локали:
    кириллица и `✓` не крашат прогон в C-локали без PYTHONUTF8. Команда
    гейта пишет UTF-8 байты напрямую: argv остаётся ASCII (входная
    C-локаль с не-ASCII argv — названная граница юнита cli-utf8)."""
    _pack(tmp_path, "utf8-pack", [
        {"name": "кириллица", "command": ["python3", "-c",
                                         "import sys; sys.stdout.buffer.write("
                                         "b'\\xd0\\xbf\\xd1\\x80\\xd0\\xb8\\xd0\\xb2\\xd0\\xb5\\xd1\\x82 "
                                         "\\xe2\\x9c\\x93')"]},
    ])
    result = _run([str(tmp_path)],
                  env={"LC_ALL": "C", "PYTHONUTF8": "0",
                       "PYTHONIOENCODING": "ascii"})
    assert result.returncode == 0, result.stderr
    assert "привет ✓" in result.stdout
    assert "✓ гейты паков: 1 пройдено" in result.stdout


def test_timeout_is_a_red_gate_with_a_named_reason(tmp_path: Path, runner,
                                                   monkeypatch, capsys):
    """spec: docs/plans/standards-autoship.md#Г8 — гейт дольше таймаута
    — красный с названной причиной; порог — именованная константа."""
    _pack(tmp_path, "slow-pack", [
        {"name": "slow", "command": ["python3", "-c",
                                     "import time; time.sleep(30)"]},
    ])
    monkeypatch.setattr(runner, "TIMEOUT_S", 0.3)
    code = runner.main([str(tmp_path)])
    out = capsys.readouterr().out
    assert code == 1
    assert "✗ гейт slow-pack/slow" in out
    assert "таймаут" in out


def test_two_packs_one_red_names_both_and_the_count(tmp_path: Path):
    """spec: docs/plans/standards-autoship.md#Г8 — гейты всех
    установленных паков исполняются: сводка называет число красных, каждый
    гейт назван своим паком."""
    _pack(tmp_path, "green-pack", [
        {"name": "ok", "command": ["python3", "-c", "print('ok')"]},
    ])
    _pack(tmp_path, "red-pack", [
        {"name": "bad", "command": ["python3", "-c", "import sys; sys.exit(1)"]},
    ])
    result = _run([str(tmp_path)])
    assert result.returncode == 1
    assert "✓ гейт green-pack/ok" in result.stdout
    assert "✗ гейт red-pack/bad" in result.stdout
    assert "1 из 2 красные" in result.stdout


def test_gate_stderr_is_shown_on_red(tmp_path: Path):
    """spec: docs/plans/standards-autoship.md#Г8 — вывод команды гейта
    прочитан исполнителем: stderr красной команды попадает в отчёт."""
    _pack(tmp_path, "err-pack", [
        {"name": "err", "command": ["python3", "-c",
                                    "import sys; print('причина сбоя', file=sys.stderr); sys.exit(1)"]},
    ])
    result = _run([str(tmp_path)])
    assert result.returncode == 1
    assert "причина сбоя" in result.stdout


def test_stage_filter_order_and_phase_zero(tmp_path: Path):
    """spec: docs/plans/post-merge-review.md#Г2 — --stage запускает только
    выбранную фазу в порядке имён паков и манифестов; пустая фаза даёт
    строку о нуле гейтов и код 0; «паков нет» и «пак без гейтов»
    различаются; вывод и коды pre-merge не меняются."""
    project = tmp_path / "project"
    project.mkdir()
    zeta_gates = [
        {"name": "zeta-pre-z", "command": _append_command("zeta-pre-z")},
        {"name": "zeta-pre-a", "stage": "pre-merge",
         "command": _append_command("zeta-pre-a")},
        {"name": "zeta-post-z", "stage": "post-merge",
         "command": _append_command("zeta-post-z")},
        {"name": "zeta-post-a", "stage": "post-merge",
         "command": _append_command("zeta-post-a")},
    ]
    alpha_gates = [
        {"name": "alpha-pre-z", "command": _append_command("alpha-pre-z")},
        {"name": "alpha-pre-a", "stage": "pre-merge",
         "command": _append_command("alpha-pre-a")},
        {"name": "alpha-post-z", "stage": "post-merge",
         "command": _append_command("alpha-post-z")},
        {"name": "alpha-post-a", "stage": "post-merge",
         "command": _append_command("alpha-post-a")},
    ]
    _pack(project, "zeta-pack", zeta_gates)
    _pack(project, "alpha-pack", alpha_gates)
    calls = project / "calls.txt"

    post = _run([str(project), "--stage", "post-merge"])
    assert post.returncode == 0, post.stderr
    assert calls.read_text("utf-8").splitlines() == [
        "alpha-post-z", "alpha-post-a", "zeta-post-z", "zeta-post-a"]
    calls.unlink()

    default = _run([str(project)])
    assert default.returncode == 0, default.stderr
    assert calls.read_text("utf-8").splitlines() == [
        "alpha-pre-z", "alpha-pre-a", "zeta-pre-z", "zeta-pre-a"]
    assert default.stdout.splitlines() == [
        "✓ гейт alpha-pack/alpha-pre-z: exit 0",
        "✓ гейт alpha-pack/alpha-pre-a: exit 0",
        "✓ гейт zeta-pack/zeta-pre-z: exit 0",
        "✓ гейт zeta-pack/zeta-pre-a: exit 0",
        "✓ гейты паков: 4 пройдено",
    ]
    calls.unlink()

    explicit = _run([str(project), "--stage", "pre-merge"])
    assert explicit.returncode == 0, explicit.stderr
    assert explicit.stdout == default.stdout
    assert calls.read_text("utf-8").splitlines() == [
        "alpha-pre-z", "alpha-pre-a", "zeta-pre-z", "zeta-pre-a"]

    phase_project = tmp_path / "phase-project"
    phase_project.mkdir()
    _pack(phase_project, "only-post", [{
        "name": "after", "stage": "post-merge",
        "command": _append_command("after")},
    ])
    zero = _run([str(phase_project), "--stage", "pre-merge"])
    assert zero.returncode == 0, zero.stderr
    assert "гейтов фазы pre-merge: 0" in zero.stdout
    assert "✓ гейты паков: 0 пройдено" in zero.stdout
    assert "пак без гейтов" not in zero.stdout
    assert not (phase_project / "calls.txt").exists()

    after = _run([str(phase_project), "--stage", "post-merge"])
    assert after.returncode == 0, after.stderr
    assert (phase_project / "calls.txt").read_text("utf-8").splitlines() == [
        "after"]

    no_packs = tmp_path / "no-packs"
    no_packs.mkdir()
    none = _run([str(no_packs)])
    assert none.returncode == 0
    assert "паков нет: гейтов 0" in none.stdout
    assert "пак без гейтов" not in none.stdout

    empty_project = tmp_path / "empty-pack-project"
    empty_project.mkdir()
    _pack(empty_project, "empty-pack", [])
    gap = _run([str(empty_project)])
    assert gap.returncode == 0
    assert "пак без гейтов: empty-pack" in gap.stdout
    assert "паков нет: гейтов 0" not in gap.stdout
    assert "✓ гейты паков: 0 пройдено" in gap.stdout


def test_gate_timeout_process_group_and_env(tmp_path: Path, runner,
                                            monkeypatch, capsys):
    """spec: docs/plans/post-merge-review.md#Г1 — команда получает
    ONTOSHIP_UNIT и ONTOSHIP_TICKET, фаза post-merge ещё ONTOSHIP_REVIEW_BASE
    и ONTOSHIP_REVIEW_TIP.
    spec: docs/plans/post-merge-review.md#Г2 — время берётся из timeout_s;
    таймаут завершает группу процессов и ждёт выхода; неизвестная фаза —
    код 2; невалидный манифест отвергается до запуска."""
    env_project = tmp_path / "env-project"
    env_project.mkdir()
    env_code = ("import os; "
                "print('UNIT=' + str(os.environ.get('ONTOSHIP_UNIT'))); "
                "print('TICKET=' + str(os.environ.get('ONTOSHIP_TICKET'))); "
                "print('BASE=' + str(os.environ.get('ONTOSHIP_REVIEW_BASE'))); "
                "print('TIP=' + str(os.environ.get('ONTOSHIP_REVIEW_TIP')))")
    _pack(env_project, "env-pack", [
        {"name": "pre-env", "command": ["python3", "-c", env_code]},
        {"name": "post-env", "stage": "post-merge",
         "command": ["python3", "-c", env_code]},
    ])
    gate_env = {
        "ONTOSHIP_UNIT": "unit-07",
        "ONTOSHIP_TICKET": "ticket-01",
        "ONTOSHIP_REVIEW_BASE": "base-aaa",
        "ONTOSHIP_REVIEW_TIP": "tip-bbb",
    }
    pre = _run([str(env_project)], env=gate_env)
    assert pre.returncode == 0, pre.stdout
    assert "UNIT=unit-07" in pre.stdout
    assert "TICKET=ticket-01" in pre.stdout
    assert "BASE=None" in pre.stdout
    assert "TIP=None" in pre.stdout

    post = _run([str(env_project), "--stage", "post-merge"], env=gate_env)
    assert post.returncode == 0, post.stdout
    assert "UNIT=unit-07" in post.stdout
    assert "TICKET=ticket-01" in post.stdout
    assert "BASE=base-aaa" in post.stdout
    assert "TIP=tip-bbb" in post.stdout

    timeout_project = tmp_path / "timeout-project"
    timeout_project.mkdir()
    (timeout_project / "gate.py").write_text(
        "import pathlib, subprocess, sys, time\n"
        "child = subprocess.Popen("
        "[sys.executable, str(pathlib.Path('child.py'))])\n"
        "pathlib.Path('child.pid').write_text(str(child.pid), encoding='utf-8')\n"
        "time.sleep(30)\n", "utf-8")
    (timeout_project / "child.py").write_text(
        "import pathlib, time\n"
        "while True:\n"
        "    pathlib.Path('heartbeat.txt').write_text("
        "str(time.time()), encoding='utf-8')\n"
        "    time.sleep(0.02)\n", "utf-8")
    _pack(timeout_project, "timeout-pack", [{
        "name": "slow", "stage": "post-merge", "timeout_s": 1,
        "command": ["python3", str(timeout_project / "gate.py")],
    }])
    timed_out = _run([str(timeout_project), "--stage", "post-merge"],
                     timeout=15)
    assert timed_out.returncode == 1, timed_out.stdout
    assert "✗ гейт timeout-pack/slow" in timed_out.stdout
    assert "таймаут 1 с" in timed_out.stdout
    child_pid = int((timeout_project / "child.pid").read_text("utf-8"))
    assert not _alive(child_pid), "the gate child process is still alive"

    huge_project = tmp_path / "huge-timeout-project"
    huge_project.mkdir()
    _pack(huge_project, "huge-timeout-pack", [{
        "name": "huge", "timeout_s": 10 ** 18,
        "command": ["python3", "-c", "print('huge timeout ok')"],
    }])
    huge = _run([str(huge_project)], timeout=10)
    assert huge.returncode == 0, huge.stderr
    assert "✓ гейт huge-timeout-pack/huge: exit 0" in huge.stdout
    assert "huge timeout ok" in huge.stdout
    assert "Traceback" not in huge.stderr

    side_project = tmp_path / "side-project"
    side_project.mkdir()
    _pack(side_project, "side-pack", [{
        "name": "side",
        "command": ["python3", "-c",
                    "import pathlib; "
                    "pathlib.Path('ran.txt').write_text('x', encoding='utf-8')"],
    }])
    unknown = _run([str(side_project), "--stage", "after-merge"], timeout=10)
    assert unknown.returncode == 2
    assert unknown.stdout == ""
    assert "неизвестная фаза" in unknown.stderr
    assert not (side_project / "ran.txt").exists()

    invalid_project = tmp_path / "invalid-project"
    invalid_project.mkdir()
    _pack(invalid_project, "alpha-pack", [{
        "name": "ok", "stage": "post-merge",
        "command": ["python3", "-c",
                    "import pathlib; "
                    "pathlib.Path('ran.txt').write_text('x', encoding='utf-8')"],
    }])
    broken = invalid_project / ".agents" / "packs" / "beta-pack"
    broken.mkdir(parents=True)
    (broken / "manifest.json").write_text(json.dumps({
        "name": "beta-pack", "type": "team", "version": "1.0.0",
        "gates": [{"name": "bad", "command": ["true"], "timeout_s": 0}],
    }), "utf-8")
    refused = _run([str(invalid_project), "--stage", "post-merge"], timeout=10)
    assert refused.returncode == 2
    assert refused.stdout == ""
    assert "timeout_s" in refused.stderr
    assert not (invalid_project / "ran.txt").exists()

    unconfirmed_project = tmp_path / "unconfirmed-project"
    unconfirmed_project.mkdir()
    _pack(unconfirmed_project, "unconfirmed-pack", [{
        "name": "slow", "timeout_s": 1,
        "command": ["python3", "-c", "import time; time.sleep(30)"],
    }])
    monkeypatch.setattr(runner, "GROUP_WAIT_S", 0.05)
    monkeypatch.setattr(runner, "_group_exists", lambda pgid: True)
    code = runner.main([str(unconfirmed_project)])
    out = capsys.readouterr().out
    assert code == 1
    assert "✗ гейт unconfirmed-pack/slow" in out
    assert "таймаут 1 с; завершение группы процессов не подтверждено" in out


def test_descendant_with_open_pipe_is_a_bounded_timeout(tmp_path: Path):
    """spec: docs/plans/post-merge-review.md#Г2 — таймаут завершает группу
    процессов и ждёт выхода; новый сбор вывода через потоки не вешается,
    когда потомок гейта держит трубу открытой после выхода команды."""
    project = tmp_path / "pipe-project"
    project.mkdir()
    code = (
        "import pathlib, subprocess, sys\n"
        "child = subprocess.Popen("
        "[sys.executable, '-c', 'import time; time.sleep(30)'])\n"
        "pathlib.Path('child.pid').write_text(str(child.pid), "
        "encoding='utf-8')\n"
        "print('gate done', flush=True)\n")
    _pack(project, "pipe-pack", [{
        "name": "hold-pipe", "timeout_s": 1,
        "command": ["python3", "-c", code],
    }])
    result = _run([str(project)], timeout=15)
    assert result.returncode == 1, result.stdout
    assert "✗ гейт pipe-pack/hold-pipe" in result.stdout
    assert "таймаут 1 с" in result.stdout
    child_pid = int((project / "child.pid").read_text("utf-8"))
    assert not _alive(child_pid), "the pipe-holding descendant is still alive"


def test_stream_read_error_is_named(runner):
    """spec: docs/plans/post-merge-review.md#Г2 — ошибка чтения вывода не
    теряется молча; причина сохраняется в собранных данных."""
    class BrokenStream:
        def read(self):
            raise OSError("boom")

        def close(self):
            pass

    captured: dict[str, str] = {}
    runner._read_stream(BrokenStream(), captured, "out")
    assert captured["out_error"].startswith("ошибка чтения вывода:")
    assert "boom" in captured["out_error"]


def test_stream_read_error_is_a_red_gate(tmp_path: Path, runner,
                                         monkeypatch, capsys):
    """spec: docs/plans/post-merge-review.md#Г2 — ошибка чтения потока не
    даёт зелёный гейт и не теряется молча: причина попадает в отчёт."""
    def broken(stream, captured, key):
        captured[f"{key}_error"] = "ошибка чтения вывода: boom"
        stream.close()

    project = tmp_path / "read-error-project"
    project.mkdir()
    _pack(project, "read-pack", [{
        "name": "read", "command": ["python3", "-c", "print('x')"],
    }])
    monkeypatch.setattr(runner, "_read_stream", broken)
    code = runner.main([str(project)])
    out = capsys.readouterr().out
    assert code == 1
    assert "✗ гейт read-pack/read" in out
    assert "ошибка чтения вывода: boom" in out


def test_extreme_timeout_does_not_overflow(tmp_path: Path):
    """spec: docs/plans/post-merge-review.md#Г1 — верхней границы
    timeout_s нет; переход на ожидание короткими срезами не даёт
    OverflowError на очень большом положительном значении."""
    project = tmp_path / "extreme-timeout"
    project.mkdir()
    _pack(project, "extreme-pack", [{
        "name": "extreme", "timeout_s": 10 ** 400,
        "command": ["python3", "-c", "print('extreme timeout ok')"],
    }])
    result = _run([str(project)], timeout=10)
    assert result.returncode == 0, result.stderr
    assert "✓ гейт extreme-pack/extreme: exit 0" in result.stdout
    assert "extreme timeout ok" in result.stdout


UNIT_ENV_CARRIERS = (
    REPO / "skills/ship/SKILL.md",
    REPO / "skills/orchestrator/SKILL.md",
    REPO / "docs/decisions/ontoship-core.md",
    REPO / "skills/ship/references/method-phases.md",
    REPO / "skills/pack/references/pack-contract.md",
    REPO / "docs/reference/pack-contract.md",
    REPO / "skills/pack/SKILL.md",
)
PRE_MERGE_ENV_ANCHOR = (
    "На `pre-merge` гейт получает `ONTOSHIP_UNIT` = `slug` юнита и "
    "`ONTOSHIP_TICKET` = номер `NN` текущего тикета.")
POST_MERGE_ENV_ANCHOR = (
    "На шаге `post-merge` юнита `ONTOSHIP_UNIT` = `slug` юнита.",
    "`ONTOSHIP_TICKET` = пустую строку `\"\"` как признак шага уровня "
    "юнита.",
    "`ONTOSHIP_REVIEW_BASE` берётся из ссылки `merge-base` текущей "
    "попытки.",
    "`ONTOSHIP_REVIEW_TIP` берётся из ссылки `merge-tip` текущей попытки.",
)


def _flat_ws(text: str) -> str:
    return " ".join(text.split()).lower()


def _git_ok(cwd: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True,
                            text=True, encoding="utf-8")
    assert result.returncode == 0, (
        f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def test_unit_postmerge_env_and_project_root(tmp_path: Path) -> None:
    """spec: docs/plans/unit-worktree.md#Г3 — окружение и каталог гейтов
    проверены реальным вызовом `run_gates.py`: `pre-merge` получает номер
    тикета `NN` и каталог worktree юнита, `post-merge` юнита получает
    пустую строку в `ONTOSHIP_TICKET`, `ONTOSHIP_UNIT` = `slug` и ссылки
    `merge-base`/`merge-tip` попытки, а гейт исполняется с рабочим
    каталогом основного checkout. Код `run_gates.py` не меняется."""
    for carrier in UNIT_ENV_CARRIERS:
        flat = _flat_ws(carrier.read_text("utf-8"))
        assert _flat_ws(PRE_MERGE_ENV_ANCHOR) in flat, carrier
        for anchor in POST_MERGE_ENV_ANCHOR:
            assert _flat_ws(anchor) in flat, (carrier, anchor)

    runner = RUNNER.read_text("utf-8")
    assert "cwd=root" in runner
    assert "env=env" in runner

    repo = tmp_path / "repo"
    repo.mkdir()
    _git_ok(repo, "init", "-q", "-b", "main")
    (repo / ".gitignore").write_text(
        ".agents/worktrees/\n", "utf-8")
    (repo / "README.md").write_text("base\n", "utf-8")
    _git_ok(repo, "add", ".gitignore", "README.md")
    _git_ok(repo, "-c", "commit.gpgsign=false", "-c", "user.name=t",
            "-c", "user.email=t@e", "commit", "-qm", "base")
    worktree = repo / ".agents" / "worktrees" / "demo"
    worktree.parent.mkdir(parents=True)
    _git_ok(repo, "worktree", "add", "-q", "-b", "demo",
            str(worktree), "HEAD")

    (worktree / "ticket.txt").write_text("ticket\n", "utf-8")
    _git_ok(worktree, "add", "ticket.txt")
    _git_ok(worktree, "-c", "commit.gpgsign=false", "-c", "user.name=t",
            "-c", "user.email=t@e", "commit", "-qm", "ticket")
    merge_base = _git_ok(repo, "rev-parse", "main")
    merge_tip = _git_ok(repo, "rev-parse", "demo")
    _git_ok(repo, "update-ref", "refs/ontoship/review/demo/merge-base",
            merge_base)
    _git_ok(repo, "update-ref", "refs/ontoship/review/demo/merge-tip",
            merge_tip)

    env_code = (
        "import os, pathlib; "
        "print('CWD=' + str(pathlib.Path.cwd().resolve())); "
        "print('UNIT=' + str(os.environ.get('ONTOSHIP_UNIT'))); "
        "print('TICKET=' + repr(os.environ.get('ONTOSHIP_TICKET'))); "
        "print('BASE=' + str(os.environ.get('ONTOSHIP_REVIEW_BASE'))); "
        "print('TIP=' + str(os.environ.get('ONTOSHIP_REVIEW_TIP')))")
    _pack(worktree, "unit-env", [
        {"name": "where", "command": ["python3", "-c", env_code]},
    ])
    _pack(repo, "unit-env", [
        {"name": "where", "stage": "post-merge",
         "command": ["python3", "-c", env_code]},
    ])

    pre = _run([str(worktree)], env={
        "ONTOSHIP_UNIT": "demo",
        "ONTOSHIP_TICKET": "02",
    })
    assert pre.returncode == 0, pre.stdout + pre.stderr
    assert f"CWD={worktree.resolve()}" in pre.stdout
    assert "UNIT=demo" in pre.stdout
    assert "TICKET='02'" in pre.stdout
    assert "BASE=None" in pre.stdout
    assert "TIP=None" in pre.stdout

    post = _run([str(repo), "--stage", "post-merge"], env={
        "ONTOSHIP_UNIT": "demo",
        "ONTOSHIP_TICKET": "",
        "ONTOSHIP_REVIEW_BASE": _git_ok(
            repo, "rev-parse", "refs/ontoship/review/demo/merge-base"),
        "ONTOSHIP_REVIEW_TIP": _git_ok(
            repo, "rev-parse", "refs/ontoship/review/demo/merge-tip"),
    })
    assert post.returncode == 0, post.stdout + post.stderr
    assert f"CWD={repo.resolve()}" in post.stdout
    assert "UNIT=demo" in post.stdout
    assert "TICKET=''" in post.stdout
    assert f"BASE={merge_base}" in post.stdout
    assert f"TIP={merge_tip}" in post.stdout
