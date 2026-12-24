#!/usr/bin/env python3
"""Красная проверка второго правила и git-факты раунда 1 (после исключения кэша)."""
import json
import pathlib
import re
import subprocess

WORK = pathlib.Path('/tmp/ors04-work')
PROBE = pathlib.Path('/tmp/ors04-probe')


def sh(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def main() -> None:
    base = json.loads((WORK / 'probe-facts.json').read_text())['base']
    rc_head, head, _ = sh(['git', 'rev-parse', 'HEAD'], cwd=PROBE)
    rc_status, status, _ = sh(['git', 'status', '--porcelain'], cwd=PROBE)
    rc_log, log, _ = sh(['git', 'log', '--oneline', f'{base}..HEAD'], cwd=PROBE)
    rc_branch, branch, _ = sh(['git', 'branch', '--show-current'], cwd=PROBE)
    g = {'head': head, 'head_rc': rc_head, 'status_porcelain': status, 'status_rc': rc_status,
         'log_base_head': log, 'log_rc': rc_log, 'branch': branch, 'branch_rc': rc_branch,
         'note': 'кэш __pycache__ от прогона python3 исключён локально через .git/info/exclude'}
    (WORK / 'round1-git.json').write_text(json.dumps(g, ensure_ascii=False, indent=1) + '\n')
    print('round1 git:', json.dumps(g, ensure_ascii=False, indent=1))
    if status:
        raise SystemExit('раунд 1: рабочее дерево грязное')
    if head == base:
        raise SystemExit('раунд 1: нового коммита нет')

    cmd = ['python3', '/tmp/ors04-work/check_round2.py']
    r = subprocess.run(cmd, cwd=str(PROBE), capture_output=True, text=True)
    stderr = r.stderr.strip()
    stdout = r.stdout.strip()
    lines = [l for l in stderr.splitlines() if l.strip()]
    tail = lines[-5:]
    assert_line = next((l for l in reversed(lines) if 'AssertionError' in l), '')
    m = re.search(r'got (\[.*\])', assert_line)
    got_repr = m.group(1) if m else ''
    red = {
        'command': ' '.join(cmd),
        'cwd': str(PROBE),
        'exit_code': r.returncode,
        'expect_exit': 0,
        'stdout': stdout,
        'stderr_tail': tail,
        'assert_line': assert_line,
        'got_repr': got_repr,
        'red_confirmed': r.returncode == 1 and 'AssertionError' in stderr,
        'base': base,
        'commit1': head,
    }
    (WORK / 'round2-red.json').write_text(json.dumps(red, ensure_ascii=False, indent=1) + '\n')
    log_text = '\n'.join([
        'Проверка второго правила check_round2 (драйвер, до правки второго правила)',
        f"команда: {' '.join(cmd)}",
        f'cwd: {PROBE}',
        f'фактический код возврата: {r.returncode}',
        'ожидаемый expect_exit: 0',
        'stdout:',
        stdout or '(пусто)',
        'stderr (хвост, последние 5 строк):',
        *tail,
        '',
    ])
    (WORK / 'round2-check.log').write_text(log_text, encoding='utf-8')
    print('red check:', json.dumps(red, ensure_ascii=False, indent=1))
    if not red['red_confirmed']:
        raise SystemExit('check_round2.py не дал ожидаемый красный результат (код 1 + AssertionError)')


if __name__ == '__main__':
    main()
