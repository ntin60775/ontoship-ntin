#!/usr/bin/env python3
"""A4: уборка пробы, проверка отсутствия процессов и каталогов, secret scan evidence."""
import json
import os
import pathlib
import re
import shutil
import signal
import subprocess
import sys
import time

WORK = pathlib.Path('/tmp/ors04-work')
DSHHOME = pathlib.Path('/tmp/ors04-dsh-home')
PROBE = pathlib.Path('/tmp/ors04-probe')
EV = pathlib.Path('/home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/orchestrator-rework-sessions-04/tickets/orchestrator-rework-sessions/04-evidence')


def run(cmd, shell=False, timeout=30):
    r = subprocess.run(cmd, shell=shell, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def fmt_cmd(cmd):
    return ' '.join(cmd) if isinstance(cmd, list) else cmd


def main() -> None:
    port = int((WORK / 'port.txt').read_text().strip())
    pid = int((WORK / 'host.pid').read_text().strip())
    # Секреты читаем в память только для финальной проверки evidence; не печатаем.
    token = drv_token = None
    log_txt = (WORK / 'host.log').read_text(encoding='utf-8', errors='replace')
    m = re.search(r'dsh web: http://[^ ]*token=([A-Za-z0-9_-]+)', log_txt)
    token = m.group(1) if m else ''
    cookie = (WORK / 'secrets' / 'cookie.txt').read_text().strip() if (WORK / 'secrets' / 'cookie.txt').exists() else ''
    cookie_val = cookie.split('=', 1)[1] if '=' in cookie else cookie

    lines = [
        '# Проба тикета 04: уборка хоста и временных каталогов',
        '',
        '## До остановки',
        '',
    ]

    # Копия очищенных скриптов драйвера в evidence
    drvdir = EV / 'probe-driver'
    drvdir.mkdir(parents=True, exist_ok=True)
    copied = []
    for f in sorted((WORK / 'driver').glob('*.py')) + [WORK / 'check_round2.py']:
        shutil.copy2(f, drvdir / f.name)
        copied.append(f.name)
    readme = (
        '# Скрипты драйвера пробы тикета 04\n\n'
        'Очищенные скрипты без cookie, launch-токена и секретных файлов. Значения\n'
        'секретов читаются только во время пробы из `/tmp/ors04-work/host.log` и\n'
        '`/tmp/ors04-work/secrets/cookie.txt` и не печатаются.\n\n'
        'Основа взята из `tickets/deliver/03-evidence/drv.py` и `run.py` с заменой\n'
        'констант пути и порта. Исходники deliver/03 не менялись.\n\n'
        'Файлы:\n' + '\n'.join(f'- `{n}`' for n in copied) + '\n'
    )
    (drvdir / 'README.md').write_text(readme, encoding='utf-8')
    lines.append(f"- очищенные скрипты драйвера скопированы в evidence/probe-driver/: {', '.join(copied)} и README.md")

    # Основной хост до
    rc_curl_b, out_curl_b, _ = run(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code}', 'http://127.0.0.1:3080/'])
    rc_pg_b, out_pg_b, _ = run(['bash', '-c', "pgrep -af '[b]in.ts web' || true"])
    before_lines = [l for l in out_pg_b.splitlines() if l.strip()]
    lines += [
        '- основной хост оператора до уборки:',
        f"  - `curl -s -o /dev/null -w '%{{http_code}}' http://127.0.0.1:3080/` → `{out_curl_b.strip()}` (код {rc_curl_b})",
        '  - `pgrep -af "[b]in.ts web"` →',
        '    ```text',
        *['    ' + l for l in before_lines],
        '    ```',
        '',
    ]

    # Мост не запускался
    bridge_pid = WORK / 'bridge.pid'
    rc_bridge, _, _ = run(['test', '-e', str(bridge_pid)])
    lines += [
        '- мост `ask-bridge.mjs` не запускался: проба шла без ask, файл `/tmp/ors04-work/bridge.pid` отсутствует (`test -e` код ' + str(rc_bridge) + ')',
        '',
        '## Остановка хоста пробы',
        '',
    ]

    # Проверка PID
    rc_ps, out_ps, err_ps = run(['ps', '-p', str(pid), '-o', 'args='])
    args_line = out_ps.strip()
    lines += [
        f'- проверка PID из host.pid: `ps -p {pid} -o args=` → код {rc_ps}, args: `{args_line}`',
    ]
    if 'bin.ts web' not in args_line or f'--port {port}' not in args_line:
        lines.append('- STOP: PID не соответствует хосту пробы, kill не выполнен')
        (EV / 'probe-cleanup.log').write_text('\n'.join(lines) + '\n', encoding='utf-8')
        raise SystemExit('PID не соответствует хосту пробы')
    lines.append(f'- args содержит `bin.ts web` и `--port {port}`: PASS')

    # kill
    rc_kill, out_kill, err_kill = run(['kill', str(pid)])
    lines.append(f'- `kill {pid}` (SIGTERM) → код {rc_kill}')
    deadline = time.time() + 15
    gone = False
    while time.time() < deadline:
        rc_chk, _, _ = run(['ps', '-p', str(pid), '-o', 'pid='])
        if rc_chk != 0:
            gone = True
            break
        time.sleep(0.5)
    if not gone:
        rc_ps2, out_ps2, _ = run(['ps', '-p', str(pid), '-o', 'args='])
        lines.append(f'- через 15 с процесс жив: `ps -p {pid} -o args=` → `{out_ps2.strip()}`; повторная проверка args')
        if 'bin.ts web' not in out_ps2 or f'--port {port}' not in out_ps2:
            lines.append('- STOP: PID переиспользован, kill -9 не выполнен')
            (EV / 'probe-cleanup.log').write_text('\n'.join(lines) + '\n', encoding='utf-8')
            raise SystemExit('PID переиспользован')
        rc_kill9, _, _ = run(['kill', '-KILL', str(pid)])
        lines.append(f'- `kill -KILL {pid}` → код {rc_kill9}')
        time.sleep(1)
        gone = run(['ps', '-p', str(pid), '-o', 'pid='])[0] != 0
    lines.append(f'- ожидание завершения: процесс завершён = {gone}')

    rc_psf, out_psf, err_psf = run(['ps', '-p', str(pid), '-o', 'pid,args'])
    lines += [
        f'- `ps -p {pid} -o pid,args` → код {rc_psf}, вывод: `{out_psf.strip() or "(пусто)"}` — процесс хоста пробы не найден' if rc_psf != 0 else f'- `ps -p {pid} -o pid,args` → код {rc_psf}, вывод: `{out_psf.strip()}` — ОШИБКА: процесс жив',
    ]
    rc_pgp, out_pgp, err_pgp = run(['bash', '-c', f"pgrep -f '[p]ort {port}' || true"])
    out_pgp = out_pgp.strip()
    lines.append(f'- `pgrep -f "[p]ort {port}"` → вывод: `{out_pgp or "(пусто)"}`; процесс хоста пробы не найден = {out_pgp == ""}')

    # Основной хост после
    rc_curl_a, out_curl_a, _ = run(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code}', 'http://127.0.0.1:3080/'])
    rc_pg_a, out_pg_a, _ = run(['bash', '-c', "pgrep -af '[b]in.ts web' || true"])
    after_lines = [l for l in out_pg_a.splitlines() if l.strip()]
    main_after = [l for l in after_lines if f'--port {port}' not in l]
    lines += [
        '',
        '## Проверка основного хоста оператора после уборки',
        '',
        f"- `curl -s -o /dev/null -w '%{{http_code}}' http://127.0.0.1:3080/` → `{out_curl_a.strip()}` (код {rc_curl_a})",
        '- `pgrep -af "[b]in.ts web"` (строки без порта пробы) →',
        '```text',
        *(main_after if main_after else ['(пусто)']),
        '```',
        f"- процесс основного хоста жив: {bool(main_after) and out_curl_a.strip() not in ('', '000')}",
        '- процессы основного хоста не останавливались и не перезапускались',
        '',
        '## Удаление временных каталогов',
        '',
    ]

    # Удаление
    targets = [DSHHOME, PROBE, WORK]
    for target in targets:
        s = str(target)
        if not s.startswith('/tmp/ors04-'):
            lines.append(f'- STOP: путь {s} не SAFE /tmp/ors04-*')
            (EV / 'probe-cleanup.log').write_text('\n'.join(lines) + '\n', encoding='utf-8')
            raise SystemExit('небезопасный путь удаления')
        existed = target.exists()
        try:
            if existed:
                shutil.rmtree(target)
            lines.append(f'- `rm -rf {s}` → каталог существовал: {existed}, удалён: {not target.exists()}')
        except Exception as e:
            lines.append(f'- `rm -rf {s}` → ОШИБКА: {e}')
    for target in targets:
        rc_t, _, _ = run(['test', '-e', str(target)])
        lines.append(f'- `test -e {target}` → код {rc_t} (ожидание 1)')

    rc_ls, out_ls, err_ls = run(['bash', '-c', "ls -d /tmp/ors04-* 2>/dev/null || true"])
    lines += [
        f"- `ls -d /tmp/ors04-*` → вывод: `{out_ls.strip() or '(пусто)'}` (код {rc_ls})",
        '',
    ]

    # Запись probe-cleanup.log
    (EV / 'probe-cleanup.log').write_text('\n'.join(lines) + '\n\n', encoding='utf-8')

    # Дублирование в probe-usage-cleanup.log
    usage = EV / 'probe-usage-cleanup.log'
    with usage.open('a', encoding='utf-8') as f:
        f.write('\n## Уборка пробы\n\n')
        for ln in lines:
            if ln.startswith('#'):
                continue
            f.write(ln + '\n')
        f.write('\n')

    # Финальный secret scan evidence
    secret_vals = [v for v in (token, cookie, cookie_val) if v]
    files = [p for p in EV.rglob('*') if p.is_file()]
    found_total = 0
    for p in files:
        try:
            txt = p.read_text(encoding='utf-8')
        except (UnicodeDecodeError, OSError):
            continue
        new = txt
        for v in secret_vals:
            cnt = new.count(v)
            if cnt:
                found_total += cnt
                new = new.replace(v, '[REDACTED]')
        if new != txt:
            p.write_text(new, encoding='utf-8')
    # контрольный повторный поиск
    matches = 0
    for p in files:
        try:
            txt = p.read_text(encoding='utf-8')
        except (UnicodeDecodeError, OSError):
            continue
        for v in secret_vals:
            matches += txt.count(v)
    scan_line = f'secret scan: clean, replaced={found_total}, matches={matches}'
    if matches > 0:
        print(f'secret scan: LEAK_REMAINS, replaced={found_total}, matches={matches}; files={len(files)}')
        raise SystemExit(f'secret scan failed: remaining matches={matches}, replaced={found_total}')
    for name in ('probe-host-smoke.log', 'probe-cleanup.log', 'probe-usage-cleanup.log'):
        f = EV / name
        with f.open('a', encoding='utf-8') as fh:
            fh.write('\n' + scan_line + '\n')
    print(f'{scan_line}; replaced={found_total}; files={len(files)}')
    print('cleanup done; probe-cleanup.log written')


if __name__ == '__main__':
    main()
