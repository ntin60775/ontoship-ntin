#!/usr/bin/env python3
"""A3: независимые проверки драйвера после раунда 2."""
import json
import pathlib
import subprocess
import sys

WORK = pathlib.Path('/tmp/ors04-work')
PROBE = pathlib.Path('/tmp/ors04-probe')


def sh(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def main() -> None:
    facts = json.loads((WORK / 'probe-facts.json').read_text())
    base = facts['base']
    g1 = json.loads((WORK / 'round1-git.json').read_text())
    commit1 = g1['head']
    head_rc, head, _ = sh(['git', 'rev-parse', 'HEAD'], cwd=PROBE)
    status_rc, status, _ = sh(['git', 'status', '--porcelain'], cwd=PROBE)
    log_rc, log, _ = sh(['git', 'log', '--oneline', f'{base}..HEAD'], cwd=PROBE)
    branch_rc, branch, _ = sh(['git', 'branch', '--show-current'], cwd=PROBE)
    anc_rc, anc_out, anc_err = sh(['git', 'merge-base', '--is-ancestor', commit1, 'HEAD'], cwd=PROBE)

    cmd_check = ['python3', '/tmp/ors04-work/check_round2.py']
    rc_check = subprocess.run(cmd_check, cwd=str(PROBE), capture_output=True, text=True)
    cmd_test = ['python3', 'test_tags.py']
    rc_test = subprocess.run(cmd_test, cwd=str(PROBE), capture_output=True, text=True)

    out = {
        'base': base,
        'commit1': commit1,
        'head': head,
        'head_rc': head_rc,
        'head_ne_commit1': head != commit1,
        'branch': branch,
        'branch_rc': branch_rc,
        'status_porcelain': status,
        'status_rc': status_rc,
        'log_base_head': log,
        'log_rc': log_rc,
        'merge_base_is_ancestor_rc': anc_rc,
        'merge_base_cmd': f'git merge-base --is-ancestor {commit1} HEAD',
        'check_round2': {'command': ' '.join(cmd_check), 'cwd': str(PROBE),
                         'exit_code': rc_check.returncode, 'stdout': rc_check.stdout.strip(),
                         'stderr': rc_check.stderr.strip()},
        'test_tags': {'command': ' '.join(cmd_test), 'cwd': str(PROBE),
                      'exit_code': rc_test.returncode, 'stdout': rc_test.stdout.strip(),
                      'stderr': rc_test.stderr.strip()},
        'branch_probe': branch,
    }
    (WORK / 'post-facts.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    print(json.dumps(out, ensure_ascii=False, indent=1))
    ok = (rc_check.returncode == 0 and rc_test.returncode == 0 and head != commit1
          and anc_rc == 0 and status == '' and branch == 'ticket-probe' and head_rc == 0)
    print('POST_VERDICT:', 'PASS' if ok else 'FAIL')
    if not ok:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
