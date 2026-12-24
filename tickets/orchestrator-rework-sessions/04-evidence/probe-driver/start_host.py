#!/usr/bin/env python3
"""A2: запуск изолированного хоста DSH пробы."""
import json
import os
import pathlib
import re
import subprocess
import sys
import time

WORK = pathlib.Path('/tmp/ors04-work')
HARNESS = pathlib.Path('/home/prog7/home/dev/contrib/forks/deepseek-harness')
ROOT = pathlib.Path('/tmp/ors04-dsh-home')
NODE = '/home/prog7/.local/share/node-lts/bin/node'


def sanitize(text: str) -> str:
    text = re.sub(r'token=[A-Za-z0-9_-]+', 'token=[REDACTED]', text)
    text = re.sub(r'(?i)(set-)?cookie\s*[:=]\s*\S+', r'\1cookie: [REDACTED]', text)
    return text


def main() -> None:
    port = int((WORK / 'port.txt').read_text().strip())
    log_path = WORK / 'host.log'
    if log_path.exists():
        raise SystemExit('host.log уже существует')
    os.chmod(WORK, 0o700)
    env = os.environ.copy()
    env['DSH_HOME'] = str(ROOT)
    env['PATH'] = '/home/prog7/.local/share/node-lts/bin:' + env.get('PATH', '')
    cmd = [NODE, '--import', 'tsx/esm', 'apps/cli/src/bin.ts', 'web', '--no-open', '--port', str(port)]
    fd = os.open(str(log_path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'wb') as logf:
        proc = subprocess.Popen(cmd, cwd=str(HARNESS), env=env, stdin=subprocess.DEVNULL,
                                stdout=logf, stderr=subprocess.STDOUT, start_new_session=True)
    (WORK / 'host.pid').write_text(str(proc.pid) + '\n')
    start = time.time()
    found = False
    while time.time() - start < 90:
        if proc.poll() is not None:
            break
        try:
            txt = log_path.read_text(encoding='utf-8', errors='replace')
        except OSError:
            txt = ''
        if 'dsh web: http://' in txt and 'token=' in txt:
            found = True
            break
        time.sleep(0.5)
    if not found:
        txt = log_path.read_text(encoding='utf-8', errors='replace') if log_path.exists() else ''
        tail = sanitize('\n'.join(txt.splitlines()[-20:]))
        facts = {'cmd': cmd, 'cwd': str(HARNESS), 'return_code': proc.poll(),
                 'reason': 'строка dsh web с токеном не появилась за 90 с', 'log_tail': tail}
        (WORK / 'host-start-failure.json').write_text(json.dumps(facts, ensure_ascii=False, indent=1) + '\n')
        print(tail)
        raise SystemExit(json.dumps(facts, ensure_ascii=False, indent=1))
    txt = log_path.read_text(encoding='utf-8', errors='replace')
    lines = [l for l in txt.splitlines() if l.strip()]
    facts = {
        'pid': proc.pid,
        'cmd': cmd,
        'cwd': str(HARNESS),
        'port': port,
        'dsh_home': str(ROOT),
        'token_line_found_seconds': round(time.time() - start, 1),
        'log_lines': len(lines),
        'sanitized_log_head': sanitize('\n'.join(lines[:8])),
    }
    (WORK / 'host-start-facts.json').write_text(json.dumps(facts, ensure_ascii=False, indent=1) + '\n')
    print(json.dumps({k: facts[k] for k in ('pid', 'port', 'token_line_found_seconds', 'log_lines',
                                            'cmd', 'cwd', 'dsh_home', 'sanitized_log_head')}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
