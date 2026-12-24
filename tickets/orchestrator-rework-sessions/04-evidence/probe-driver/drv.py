#!/usr/bin/env python3
"""Драйвер пробы тикета 04: HTTP API изолированного хоста.

Credential (launch-токен, cookie) живут только в /tmp/ors04-work/secrets и
не печатаются. Значения не попадают в вывод и evidence.
"""
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request
import uuid

WORK = pathlib.Path('/tmp/ors04-work')
SECRETS = WORK / 'secrets'
COOKIE_FILE = SECRETS / 'cookie.txt'


def port() -> int:
    return int((WORK / 'port.txt').read_text().strip())


def base() -> str:
    return f'http://127.0.0.1:{port()}'


def token() -> str:
    log = (WORK / 'host.log').read_text(encoding='utf-8', errors='replace')
    m = re.search(r'dsh web: http://[^ ]*token=([A-Za-z0-9_-]+)', log)
    if not m:
        raise SystemExit('launch-токен не найден в host.log')
    return m.group(1)


def cookie() -> str:
    if COOKIE_FILE.exists():
        return COOKIE_FILE.read_text().strip()
    SECRETS.mkdir(parents=True, exist_ok=True)
    os.chmod(SECRETS, 0o700)
    req = urllib.request.Request(base() + '/connect?token=' + token() + '&interactions=none')

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None

    op = urllib.request.build_opener(NoRedirect)
    try:
        op.open(req)
    except urllib.error.HTTPError as e:
        headers = e.headers
    else:
        raise SystemExit('ожидался redirect с Set-Cookie')
    sc = headers.get('Set-Cookie', '')
    c = sc.split(';')[0]
    if not c:
        raise SystemExit('Set-Cookie пуст')
    fd = os.open(str(COOKIE_FILE), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w') as f:
        f.write(c)
    return c


def call(method: str, args: dict) -> dict:
    body = json.dumps({
        'type': 'client-request',
        'rpcId': 'ors04-' + uuid.uuid4().hex[:12],
        'method': method,
        'payload': {'args': args},
    }).encode()
    req = urllib.request.Request(
        base() + '/api/' + method,
        data=body,
        headers={'content-type': 'application/json', 'cookie': cookie()},
    )
    with urllib.request.urlopen(req, timeout=300) as resp:
        return json.loads(resp.read().decode())


def ok(res: dict):
    r = res.get('result', {})
    if not r.get('ok'):
        raise RuntimeError(json.dumps(r, ensure_ascii=False)[:800])
    return r['value']


def events_page(sid: str, before=None) -> dict:
    req = {'address': {'kind': 'session', 'sessionId': sid}, 'maxMessages': 200}
    if before is not None:
        req['beforeSeq'] = before
    return ok(call('session/events', {'request': req}))


def all_events(sid: str) -> list[dict]:
    recs: dict[int, dict] = {}
    before = None
    for _ in range(120):
        page = events_page(sid, before)
        batch = page.get('records', [])
        if not batch:
            break
        for r in batch:
            e = r.get('event', r)
            if 'seq' in e:
                recs[e['seq']] = e
        if not page.get('hasMore'):
            break
        before = min(e['seq'] for e in (r.get('event', r) for r in batch) if 'seq' in e)
    return [recs[k] for k in sorted(recs)]


def all_events_subagent(parent: str, child: str, mode: str = 'continuable') -> list[dict]:
    recs: dict[int, dict] = {}
    before = None
    for _ in range(120):
        req = {'address': {'kind': 'subagent', 'parentSessionId': parent,
                           'childSessionId': child, 'mode': mode}, 'maxMessages': 200}
        if before is not None:
            req['beforeSeq'] = before
        page = ok(call('session/events', {'request': req}))
        batch = page.get('records', [])
        if not batch:
            break
        old = []
        for r in batch:
            e = r.get('event', r)
            if 'seq' in e:
                recs[e['seq']] = e
                old.append(e['seq'])
        if not page.get('hasMore'):
            break
        before = min(old)
    return [recs[k] for k in sorted(recs)]


def prompt(sid: str, text: str, rid: str) -> None:
    ok(call('session/prompt', {'request': {
        'requestId': rid, 'sessionId': sid, 'mode': 'queue',
        'content': [{'type': 'text', 'text': text}]}}))


def wait(sid: str, after: int, timeout_ms: int = 180000) -> dict:
    return ok(call('session/wait', {'request': {
        'sessionId': sid, 'timeoutMs': timeout_ms, 'afterSeq': after,
        'maxMessages': 400}}))


def main() -> None:
    method = sys.argv[1]
    args = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    out = sys.argv[3] if len(sys.argv) > 3 else None
    result = call(method, args)
    text = json.dumps(result, ensure_ascii=False, indent=1)
    if out:
        (WORK / out).write_text(text + '\n', encoding='utf-8')
        okv = result.get('result', {}).get('ok')
        print(f'{method} ok={okv} -> {out} ({len(text)} bytes)')
        if not okv:
            print(text[:1500])
    else:
        print(text[:4000])


if __name__ == '__main__':
    main()
