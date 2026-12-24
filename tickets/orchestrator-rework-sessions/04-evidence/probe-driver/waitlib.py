#!/usr/bin/env python3
"""Ожидание хода сессии DSH до idle."""
import json
import pathlib
import sys
import time

sys.path.insert(0, '/tmp/ors04-work/driver')
import drv

WORK = pathlib.Path('/tmp/ors04-work')


def wait_turn(sid: str, deadline_s: int = 900) -> dict:
    start = time.time()
    after = -1
    reason = None
    state = None
    warnings = []
    while time.time() - start < deadline_s:
        w = drv.wait(sid, after, 60000)
        after = w['state']['cursor']
        reason = w['reason']
        state = w['state']
        print(f'wait reason={reason} cursor={after} running={state.get("running")} '
              f'elapsed={round(time.time()-start)}s', flush=True)
        if reason == 'input-required':
            raise RuntimeError(f'сессия встала в input-required: pendingInput={state.get("pendingInput")}')
        if reason == 'idle' and not state.get('running'):
            return {'reason': reason, 'cursor': after, 'state': state,
                    'elapsed_s': round(time.time() - start, 1)}
        time.sleep(1)
    raise RuntimeError(f'дедлайн {deadline_s} с истёк')


def final_text(events: list[dict]) -> str:
    texts = []
    for e in events:
        if e.get('type') == 'assistant/message':
            for c in e['data']['message'].get('content', []):
                if c.get('type') == 'text' and c.get('text', '').strip():
                    texts.append(c['text'].strip())
    return texts[-1] if texts else ''


def asks(events: list[dict]) -> list[dict]:
    results = set()
    for e in events:
        if e.get('type') == 'tool/result':
            cid = e.get('data', {}).get('message', {}).get('toolCallId')
            if cid:
                results.add(cid)
    out = []
    for e in events:
        if e.get('type') != 'assistant/message':
            continue
        for c in e['data']['message'].get('content', []):
            if c.get('type') == 'tool-call' and c.get('name') == 'ask_user_question':
                out.append({'seq': e.get('seq'), 'callId': c.get('id'),
                            'answered': c.get('id') in results,
                            'arguments': c.get('arguments', '')[:500]})
    return out


def model_info(events: list[dict]) -> dict:
    for e in events:
        if e.get('type') == 'request/header':
            cfg = e.get('data', {}).get('header', {}).get('config', {})
            return {'provider': cfg.get('provider'), 'model': cfg.get('model'),
                    'reasoningEffort': cfg.get('reasoningEffort'), 'maxTokens': cfg.get('maxTokens')}
    return {}
