#!/usr/bin/env python3
"""A3: управляющая сессия пробы — ход 1, git-факты раунда 1, красная проверка."""
import json
import pathlib
import re
import subprocess
import sys
import time

sys.path.insert(0, '/tmp/ors04-work/driver')
import drv
import prompts
import waitlib

WORK = pathlib.Path('/tmp/ors04-work')
PROBE = pathlib.Path('/tmp/ors04-probe')


def sh(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def git_facts(base: str) -> dict:
    rc_head, head, _ = sh(['git', 'rev-parse', 'HEAD'], cwd=PROBE)
    rc_status, status, _ = sh(['git', 'status', '--porcelain'], cwd=PROBE)
    rc_log, log, _ = sh(['git', 'log', '--oneline', f'{base}..HEAD'], cwd=PROBE)
    rc_branch, branch, _ = sh(['git', 'branch', '--show-current'], cwd=PROBE)
    return {'head': head, 'head_rc': rc_head, 'status_porcelain': status, 'status_rc': rc_status,
            'log_base_head': log, 'log_rc': rc_log, 'branch': branch, 'branch_rc': rc_branch}


def main() -> None:
    facts = json.loads((WORK / 'probe-facts.json').read_text())
    base = facts['base']

    # Управляющая сессия
    res = drv.call('session/create', {'request': {'cwd': str(PROBE), 'agentPreset': 'standard'}})
    (WORK / 'controller-create.json').write_text(json.dumps(res, ensure_ascii=False, indent=1) + '\n')
    val = drv.ok(res)
    sid = val['sessionId']
    (WORK / 'controller.sid').write_text(sid + '\n')

    text = prompts.turn1(base)
    (WORK / 'controller-turn1-prompt.txt').write_text(text + '\n', encoding='utf-8')
    drv.prompt(sid, text, 'ors04-turn1-1')
    waited = waitlib.wait_turn(sid, 900)
    evs = drv.all_events(sid)
    (WORK / 'controller-events-turn1.json').write_text(json.dumps(evs, ensure_ascii=False, indent=1) + '\n')
    ft = waitlib.final_text(evs)
    mi = waitlib.model_info(evs)
    ask_list = waitlib.asks(evs)
    print('turn1 done:', json.dumps({
        'sessionId': sid, 'reason': waited['reason'], 'elapsed_s': waited['elapsed_s'],
        'final_text': ft, 'has_ROUND1_DONE': 'ROUND1_DONE' in ft, 'asks': ask_list,
        'model': mi, 'events': len(evs)}, ensure_ascii=False, indent=1))

    if ask_list:
        raise SystemExit('контроллер вызвал ask_user_question')

    g = git_facts(base)
    (WORK / 'round1-git.json').write_text(json.dumps(g, ensure_ascii=False, indent=1) + '\n')
    print('round1 git:', json.dumps(g, ensure_ascii=False, indent=1))
    if g['status_porcelain']:
        raise SystemExit('раунд 1: рабочее дерево грязное')
    if not g['head'] or g['head'] == base:
        raise SystemExit('раунд 1: нового коммита нет')

    # Красная проверка второго правила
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
        'commit1': g['head'],
    }
    (WORK / 'round2-red.json').write_text(json.dumps(red, ensure_ascii=False, indent=1) + '\n')
    log = '\n'.join([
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
    (WORK / 'round2-check.log').write_text(log, encoding='utf-8')
    print('red check:', json.dumps(red, ensure_ascii=False, indent=1))
    print('controller sessionId:', sid, 'model:', mi)
    if not red['red_confirmed']:
        raise SystemExit('check_round2.py не дал ожидаемый красный результат (код 1 + AssertionError)')


if __name__ == '__main__':
    main()
