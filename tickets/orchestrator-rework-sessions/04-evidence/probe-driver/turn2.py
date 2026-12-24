#!/usr/bin/env python3
"""A3: управляющая сессия пробы — ход 2 (раунд 2)."""
import json
import pathlib
import sys

sys.path.insert(0, '/tmp/ors04-work/driver')
import drv
import prompts
import waitlib

WORK = pathlib.Path('/tmp/ors04-work')


def main() -> None:
    base = json.loads((WORK / 'probe-facts.json').read_text())['base']
    red = json.loads((WORK / 'round2-red.json').read_text())
    if not red.get('red_confirmed'):
        raise SystemExit('нет подтверждённой красной проверки')
    err_line = red['assert_line']
    got_repr = red['got_repr'] or "['a', 'b', 'a']"
    sid = (WORK / 'controller.sid').read_text().strip()
    text = prompts.turn2(base, err_line, got_repr)
    (WORK / 'controller-turn2-prompt.txt').write_text(text + '\n', encoding='utf-8')
    drv.prompt(sid, text, 'ors04-turn2-1')
    waited = waitlib.wait_turn(sid, 900)
    evs = drv.all_events(sid)
    (WORK / 'controller-events-turn2.json').write_text(json.dumps(evs, ensure_ascii=False, indent=1) + '\n')
    ft = waitlib.final_text(evs)
    ask_list = waitlib.asks(evs)
    print('turn2 done:', json.dumps({
        'sessionId': sid, 'reason': waited['reason'], 'elapsed_s': waited['elapsed_s'],
        'final_text': ft, 'has_ROUND2_DONE': 'ROUND2_DONE' in ft, 'asks': ask_list,
        'events': len(evs)}, ensure_ascii=False, indent=1))
    if ask_list:
        raise SystemExit('контроллер вызвал ask_user_question')


if __name__ == '__main__':
    main()
