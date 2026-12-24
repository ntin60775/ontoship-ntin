#!/usr/bin/env python3
"""A2: smoke-цикл create → prompt → wait на односложном ответе."""
import json
import pathlib
import sys
import time

sys.path.insert(0, '/tmp/ors04-work/driver')
import drv

WORK = pathlib.Path('/tmp/ors04-work')


def main() -> None:
    cwd = WORK / 'smoke-cwd'
    cwd.mkdir(mode=0o700, exist_ok=True)
    res = drv.call('session/create', {'request': {'cwd': str(cwd), 'agentPreset': 'standard'}})
    (WORK / 'smoke-create.json').write_text(json.dumps(res, ensure_ascii=False, indent=1) + '\n')
    val = drv.ok(res)
    sid = val['sessionId']
    print('smoke create ok; sessionId =', sid, '; agentPreset =', val.get('agentPreset'))
    drv.prompt(sid, 'Ответь ровно одним словом: ОК', 'ors04-smoke-1')
    deadline = time.time() + 180
    state = None
    reason = None
    cursor = -1
    while time.time() < deadline:
        w = drv.wait(sid, cursor, 60000)
        cursor = w['state']['cursor']
        reason = w['reason']
        state = w['state']
        print('smoke wait reason =', reason, 'cursor =', cursor, 'running =', state.get('running'))
        if reason == 'input-required':
            raise SystemExit('smoke: input-required (неожиданный ask)')
        if reason == 'idle' and not state.get('running'):
            break
    else:
        raise SystemExit('smoke: таймаут 180 с')
    evs = drv.all_events(sid)
    (WORK / 'smoke-events.json').write_text(json.dumps(evs, ensure_ascii=False, indent=1) + '\n')
    texts = []
    models = []
    for e in evs:
        if e.get('type') == 'assistant/message':
            d = e.get('data', {})
            m = d.get('message', {})
            if m.get('model'):
                models.append(m.get('model'))
            for c in m.get('content', []):
                if c.get('type') == 'text' and c.get('text', '').strip():
                    texts.append(c['text'].strip())
    answer = texts[-1] if texts else ''
    facts = {
        'sessionId': sid,
        'agentPreset': val.get('agentPreset'),
        'create_value_keys': sorted(val.keys()),
        'reason': reason,
        'cursor': cursor,
        'answer': answer,
        'answer_nonempty': bool(answer),
        'assistant_models': sorted(set(str(m) for m in models)),
        'session_state': state,
        'exit_code': 0,
    }
    (WORK / 'smoke-facts.json').write_text(json.dumps(facts, ensure_ascii=False, indent=1) + '\n')
    print(json.dumps({k: facts[k] for k in ('sessionId', 'agentPreset', 'reason', 'answer_nonempty',
                                            'answer', 'assistant_models', 'exit_code')}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
