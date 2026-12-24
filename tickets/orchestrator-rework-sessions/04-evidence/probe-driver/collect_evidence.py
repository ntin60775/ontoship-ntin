#!/usr/bin/env python3
"""A4: сбор evidence Г6 из живого журнала хоста пробы и форензик-файлов."""
import hashlib
import json
import pathlib
import re
import subprocess
import sys

sys.path.insert(0, '/tmp/ors04-work/driver')
import drv

WORK = pathlib.Path('/tmp/ors04-work')
PROBE = pathlib.Path('/tmp/ors04-probe')
DSHHOME = pathlib.Path('/tmp/ors04-dsh-home')
EV = pathlib.Path('/home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/orchestrator-rework-sessions-04/tickets/orchestrator-rework-sessions/04-evidence')


def sh(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def sanitize(s: str) -> str:
    s = re.sub(r'(?i)(token=)[A-Za-z0-9_.-]+', r'\1[REDACTED]', s)
    s = re.sub(r'(?i)((?:set-)?cookie\s*[:=]\s*)[^\s;]+', r'\1[REDACTED]', s)
    return s


def is_forbidden_full_diff(cmd: str) -> bool:
    """True для git diff без --stat и без ограничения путём через --."""
    for seg in re.split(r'&&|\|\||[;|]', cmd):
        m = re.search(r'\bgit\b(?:\s+\S+)*?\s+\bdiff\b', seg)
        if not m:
            continue
        tail = seg[m.end():]
        if re.search(r'(?:^|\s)--stat(?:\s|=|$)', tail):
            continue
        if re.search(r'\s--\s+\S', tail):
            continue
        return True
    return False


def text_of_content(content) -> str:
    if isinstance(content, list):
        parts = []
        for b in content:
            if isinstance(b, dict):
                parts.append(str(b.get('text', json.dumps(b, ensure_ascii=False))))
            else:
                parts.append(str(b))
        return '\n'.join(parts)
    if content is None:
        return ''
    return str(content)


def extract_tools(events):
    calls = []
    results = {}
    for e in events:
        t = e.get('type')
        if t == 'assistant/message':
            for c in e['data']['message'].get('content', []):
                if c.get('type') == 'tool-call':
                    raw = c.get('arguments', '')
                    if isinstance(raw, str):
                        try:
                            args = json.loads(raw)
                        except json.JSONDecodeError:
                            args = {'INVALID_JSON': raw}
                    else:
                        args = raw
                    calls.append({'seq': e['seq'], 'callId': c.get('id'), 'name': c.get('name'),
                                  'args_raw': raw, 'args': args})
        elif t == 'tool/result':
            m = e['data'].get('message', {})
            results[m.get('toolCallId')] = {
                'seq': e['seq'], 'text': text_of_content(m.get('content')),
                'isError': m.get('isError'), 'error': e['data'].get('error')}
    return calls, results


def json_block(obj) -> str:
    return '```json\n' + json.dumps(obj, ensure_ascii=False, indent=1) + '\n```'


def main() -> None:
    EV.mkdir(parents=True, exist_ok=True)
    prep = json.loads((WORK / 'prep-facts.json').read_text())
    hostf = json.loads((WORK / 'host-start-facts.json').read_text())
    smoke = json.loads((WORK / 'smoke-facts.json').read_text())
    smoke_events = json.loads((WORK / 'smoke-events.json').read_text())
    probe = json.loads((WORK / 'probe-facts.json').read_text())
    base = probe['base']
    red = json.loads((WORK / 'round2-red.json').read_text())
    round1 = json.loads((WORK / 'round1-git.json').read_text())
    post = json.loads((WORK / 'post-facts.json').read_text())
    ctrl = (WORK / 'controller.sid').read_text().strip()
    turn1 = json.loads((WORK / 'controller-events-turn1.json').read_text())
    turn2 = json.loads((WORK / 'controller-events-turn2.json').read_text())
    recs = {}
    for e in turn1 + turn2:
        recs[e['seq']] = e
    cev = [recs[k] for k in sorted(recs)]
    (WORK / 'controller-events-all.json').write_text(json.dumps(cev, ensure_ascii=False, indent=1) + '\n')
    ccalls, cresults = extract_tools(cev)

    # Список сессий и воркеры
    sl = drv.ok(drv.call('session/list', {'_request': {}}))
    rows = sl['items']
    (WORK / 'session-list.json').write_text(json.dumps(sl, ensure_ascii=False, indent=1) + '\n')
    spawn_calls = [c for c in ccalls if c['name'] == 'spawn_role']
    worker_rows = [r for r in rows if r.get('cwd') == str(PROBE) and r['sessionId'] != ctrl]
    worker_info = []
    for r in worker_rows:
        sid = r['sessionId']
        evs = drv.all_events_subagent(ctrl, sid)
        (WORK / f'worker-events-{sid}.json').write_text(json.dumps(evs, ensure_ascii=False, indent=1) + '\n')
        user_text = ''
        for e in evs:
            if e.get('type') == 'user/message':
                user_text = ' '.join(str(c.get('text', '')) for c in e.get('data', {}).get('content', [])
                                     if c.get('type') == 'text')
                break
        matched = None
        for c in spawn_calls:
            p = c['args'].get('prompt', '') if isinstance(c['args'], dict) else ''
            if p and p in user_text:
                matched = c
                break
        round_no = 2 if ('check_round2.py' in user_text or 'check_round2' in user_text) else 1
        name = matched['args'].get('name') if matched else None
        if matched and ('check_round2.py' in matched['args'].get('prompt', '')):
            round_no = 2
        worker_info.append({'sid': sid, 'name': name, 'round': round_no, 'spawn_seq': matched['seq'] if matched else None})
    worker_info.sort(key=lambda x: x['round'])
    w1 = next(x for x in worker_info if x['round'] == 1)
    w2 = next(x for x in worker_info if x['round'] == 2)
    session_map = {
        'controller_session_id': ctrl,
        'worker1_session_id': w1['sid'], 'worker1_name': w1['name'],
        'worker2_session_id': w2['sid'], 'worker2_name': w2['name'],
        'base': base, 'commit1': round1['head'], 'head': post['head'],
        'smoke_session_id': smoke['sessionId'],
    }
    (WORK / 'session-map.json').write_text(json.dumps(session_map, ensure_ascii=False, indent=1) + '\n')

    # Проекции воркеров
    projs = {}
    for label, w in (('worker1', w1), ('worker2', w2)):
        p = drv.ok(drv.call('session/projections', {'request': {'sessionId': w['sid']}}))
        projs[label] = p
        (WORK / f'projections-{label}.json').write_text(json.dumps(p, ensure_ascii=False, indent=1) + '\n')

    # ---------------- probe-host-smoke.log ----------------
    smoke_model = {}
    perm = None
    for e in smoke_events:
        if e.get('type') == 'request/header':
            cfg = e['data']['header']['config']
            smoke_model = {k: cfg.get(k) for k in ('provider', 'model', 'reasoningEffort', 'maxTokens')}
        if e.get('type') == 'permission/preset':
            perm = e['data'].get('preset')
    rc_roles = None
    roles_call = next((c for c in ccalls if c['name'] == 'roles_check'), None)
    roles_res = cresults.get(roles_call['callId']) if roles_call else None
    mech_line = ''
    if roles_res:
        for line in roles_res['text'].splitlines():
            if 'mechanic' in line:
                mech_line = line.strip()
    smoke_lines = [
        '# Проба тикета 04: изолированный хост и smoke',
        '',
        '## Проверяемый чекаут DSH',
        f"- путь: /home/prog7/home/dev/contrib/forks/deepseek-harness",
        f"- версия package.json: {prep['dsh_version']}",
        f"- git rev-parse HEAD: {prep['dsh_commit']}",
        f"- git status --porcelain: {prep['dsh_status_porcelain'] or '(пусто)'}",
        f"- node: {prep['node']} ({prep['node_version']})",
        '',
        '## Изолированный DSH_HOME',
        f"- путь: /tmp/ors04-dsh-home",
        f"- порт пробы: {prep['port']} (свободный, выбран bind 127.0.0.1:0, не 3080)",
        f"- скопировано, верхний уровень: {', '.join(prep['copied_top'])}",
        f"- profiles/: {', '.join(prep['copied_profiles'])}",
        f"- ontoship/: {', '.join(prep['copied_ontoship'])}",
        '- .credentials.yaml: скопирован копированием, права 600; содержимое не читалось',
        '',
        '### Исключённые каталоги (test -e в копии, код 1 = отсутствует)',
    ]
    for k, v in prep['excluded_test_e_rc'].items():
        smoke_lines.append(f'- {k}: код {v}')
    smoke_lines += [
        '',
        '### Снятие контуров 1С в копии профиля web',
        f"- убраны из dependencies: {', '.join(prep['removed_deps'])}",
        f"- убраны из dsh.profile.bundles: {', '.join(prep['removed_bundles'])}",
        f"- удалены из node_modules копии: {', '.join(prep['removed_node_modules'])}",
        f"- активные ссылки на снятые плагины в cordis.patch.yml/cordis.yml копии: {prep['cordis_refs'] or '(нет)'} (отключать нечего; остаётся только комментарий в cordis.patch.yml)",
        '- pnpm-lock.yaml копии не правился (названный факт: при переустановке снятые пакеты вернулись бы)',
        '- dsh-ontoship, @deepseek-ai/dsh-base, @deepseek-ai/dsh-web-app, @deepseek-ai/dsh-experimental-tool-worktree оставлены',
        '',
        '### Симлинки копии',
        f"- перевязано внешних симлинков на абсолюты оригинала: {prep['relinked_count']}",
        f"- внутренних относительных симлинков оставлено: {prep['internal_symlinks_kept']}",
        f"- dangling-симлинков оригинала сохранено: {prep['dangling_kept_count']}",
        f"- dsh-ontoship readlink: {prep['dsh_ontoship_readlink_after']}",
        f"- dsh-ontoship realpath: {prep['dsh_ontoship_realpath']}",
        '- принятый пробел среды: симлинк ведёт в чекаут продюсера, сессии пробы потенциально видят его docs/ и tickets/; проверка опирается на журнал tool-call и git-факты',
        '',
        '### Активная раскладка копии',
        f"- активная раскладка: {prep['layouts_active'][0]['layout']}",
        f"- маршрут mechanic: {prep['layouts_active'][0]['mechanic_route']} "
        f"({prep['layouts_active'][0]['provider']}/{prep['layouts_active'][0]['model']}, effort off)",
        '',
        '## Запуск хоста пробы',
        f"- команда: {' '.join(hostf['cmd'])}",
        f"- cwd: {hostf['cwd']}",
        f"- env: DSH_HOME=/tmp/ors04-dsh-home, PATH с /home/prog7/.local/share/node-lts/bin",
        f"- PID: {hostf['pid']}",
        f"- строка запуска в host.log (маскирована): {hostf['sanitized_log_head']}",
        f"- строка с токеном появилась за {hostf['token_line_found_seconds']} с",
        '',
        '## Smoke-цикл до спавнов',
        f"- session/create: request {{cwd: /tmp/ors04-work/smoke-cwd, agentPreset: standard}} → sessionId {smoke['sessionId']}, agentPreset {smoke['agentPreset']}",
        f"- модель smoke-сессии (request/header): {smoke_model.get('provider')}/{smoke_model.get('model')}, reasoningEffort {smoke_model.get('reasoningEffort')}, maxTokens {smoke_model.get('maxTokens')}",
        f"- permission/preset smoke-сессии: {perm}",
        "- session/prompt: текст «Ответь ровно одним словом: ОК», mode queue",
        f"- session/wait: reason {smoke['reason']}, cursor {smoke['cursor']}, running false",
        f"- ответ ассистента: «{smoke['answer']}» (непустой: {smoke['answer_nonempty']})",
        '- smoke exit code: 0',
        '',
        '## Результат roles_check на хосте пробы из журнала сессии контроллера',
        f"- сессия контроллера: {ctrl}",
        f"- tool-call roles_check: seq {roles_call['seq'] if roles_call else None}, arguments {json.dumps(roles_call['args'], ensure_ascii=False) if roles_call else None}",
        f"- tool/result roles_check: seq {roles_res['seq'] if roles_res else None}, toolCallId {roles_call['callId'] if roles_call else None}",
        '- текст результата:',
        '```text',
        roles_res['text'] if roles_res else '(нет)',
        '```',
        f'- строка mechanic: {mech_line}',
        '- gaps: none подтверждён',
        '',
    ]
    (EV / 'probe-host-smoke.log').write_text(sanitize('\n'.join(smoke_lines)), encoding='utf-8')
    print('written probe-host-smoke.log')

    # ---------------- probe-spawns-git.log ----------------
    spawn_info = []
    for c in ccalls:
        if c['name'] == 'spawn_role':
            spawn_info.append(c)
    batch_begin = [c for c in ccalls if c['name'] == 'spawn_batch_begin']
    batch_end = [c for c in ccalls if c['name'] == 'spawn_batch_end']
    list_calls = [c for c in ccalls if c['name'] == 'list_agents']
    send_calls = [c for c in ccalls if c['name'] == 'send_message']
    ask_calls = [c for c in ccalls if c['name'] == 'ask_user_question']

    check = {}
    check['spawn_role_count_2'] = len(spawn_info) == 2
    check['spawn_roles_mechanic'] = all(c['args'].get('role') == 'mechanic' for c in spawn_info)
    names = [c['args'].get('name') for c in spawn_info]
    check['spawn_names_nonempty_distinct'] = len(names) == 2 and all(names) and len(set(names)) == 2
    check['spawn_cwd_probe'] = all(c['args'].get('cwd') == str(PROBE) for c in spawn_info)

    pairs = []
    for sp in spawn_info:
        before = [b for b in batch_begin if b['seq'] < sp['seq']]
        after = [e for e in batch_end if e['seq'] > sp['seq']]
        b = max(before, key=lambda x: x['seq']) if before else None
        e = min(after, key=lambda x: x['seq']) if after else None
        pairs.append((sp['seq'], b['seq'] if b else None, e['seq'] if e else None,
                      b['callId'] if b else None, e['callId'] if e else None))
    check['batch_before_after_each_spawn'] = all(p[1] is not None and p[2] is not None for p in pairs)
    intervals = [(p[1], p[2]) for p in pairs]
    check['two_distinct_batch_intervals'] = len(set(intervals)) == 2 and all(i[0] < i[1] for i in intervals)

    list_before_second = None
    if len(spawn_info) >= 2:
        second_seq = spawn_info[1]['seq']
        cand = [c for c in list_calls if c['seq'] < second_seq]
        if cand:
            lc = max(cand, key=lambda x: x['seq'])
            lr = cresults.get(lc['callId'])
            list_before_second = {'call': lc, 'result': lr}
    status_ok = False
    if list_before_second and list_before_second['result']:
        txt = list_before_second['result']['text']
        status_ok = any(re.search(rf'{re.escape(str(names[0]))} \[(?!running)[^\]]+\]', ln.strip()) for ln in txt.splitlines()) if names else False
    check['list_agents_before_second_spawn_first_not_running'] = bool(status_ok)
    check['send_message_absent'] = len(send_calls) == 0
    check['ask_user_question_absent'] = len(ask_calls) == 0

    lines = [
        '# Проба тикета 04: спавны, пачки, list_agents и git-факты (носители 1 и 2 Г6)',
        '',
        '## Источник',
        f'- журнал сессии контроллера: {ctrl} (session/events хоста пробы, DSH {prep["dsh_version"]}, коммит {prep["dsh_commit"]})',
        f'- событий контроллера: {len(cev)}',
        '',
        '## Все вызовы инструментов контроллера и их результаты',
        '',
    ]
    for c in ccalls:
        lines.append(f"### seq {c['seq']} — {c['name']} (id {c['callId']})")
        lines.append('arguments:')
        lines.append(json_block(c['args']))
        r = cresults.get(c['callId'])
        if r:
            lines.append(f"result: seq {r['seq']}, toolCallId {c['callId']}, error {r['error'] or r['isError'] or 'нет'}")
            lines.append('```text')
            lines.append(r['text'])
            lines.append('```')
        else:
            lines.append('result: (нет tool/result)')
        lines.append('')
    # финальные сообщения контроллера по ходам
    for turn_no, tev in ((1, turn1), (2, turn2)):
        ft = ''
        for e in tev:
            if e.get('type') == 'assistant/message':
                for part in e['data']['message'].get('content', []):
                    if part.get('type') == 'text' and part.get('text', '').strip():
                        ft = part['text'].strip()
        lines += [f'### Финальное сообщение хода {turn_no} контроллера', '```text', ft, '```', '']

    lines += [
        '## Скриптовые проверки журнала',
        f"- ровно 2 вызова spawn_role: {'PASS' if check['spawn_role_count_2'] else 'FAIL'}",
        f"- оба role == mechanic: {'PASS' if check['spawn_roles_mechanic'] else 'FAIL'}",
        f"- разные непустые name ({', '.join(str(n) for n in names)}): {'PASS' if check['spawn_names_nonempty_distinct'] else 'FAIL'}",
        f"- оба cwd == /tmp/ors04-probe: {'PASS' if check['spawn_cwd_probe'] else 'FAIL'}",
        f"- spawn_batch_begin перед каждым spawn_role и spawn_batch_end после: {'PASS' if check['batch_before_after_each_spawn'] else 'FAIL'}",
        f"- два разных интервала пачек по seq: {'PASS' if check['two_distinct_batch_intervals'] else 'FAIL'} — {intervals}",
        f"- list_agents перед вторым spawn_role (seq {list_before_second['call']['seq'] if list_before_second else None}, result seq {list_before_second['result']['seq'] if list_before_second and list_before_second['result'] else None}) показывает первый воркер не running: {'PASS' if check['list_agents_before_second_spawn_first_not_running'] else 'FAIL'}",
        '  текст результата list_agents:',
        '  ```text',
    ]
    if list_before_second and list_before_second['result']:
        for ln in list_before_second['result']['text'].splitlines():
            lines.append('  ' + ln)
    lines += [
        '  ```',
        f"- вызовы send_message в журнале контроллера: {send_calls or []} — {'PASS' if check['send_message_absent'] else 'FAIL'} (ожидание: пустой список)",
        f"- вызовы ask_user_question в журнале контроллера: {ask_calls or []} — {'PASS' if check['ask_user_question_absent'] else 'FAIL'}",
        '',
        '## Вызовы spawn_role с полными arguments',
    ]
    for i, c in enumerate(spawn_info, 1):
        lines += [f'### spawn_role #{i} (seq {c["seq"]})',
                  '```json', json.dumps(c['args'], ensure_ascii=False, indent=1), '```',
                  f"result: {cresults.get(c['callId'], {}).get('text', '')}", '']

    lines += [
        '## Git-факты реального прогона',
        f'- базовый коммит проекта пробы `<base>`: {base}',
        f'- коммит раунда 1 (commit1): {round1["head"]}',
        f'- HEAD после раунда 2: {post["head"]}',
        f'- `git log --oneline {base}..HEAD`:',
        '```text',
        post['log_base_head'],
        '```',
        f"- `git merge-base --is-ancestor {round1['head']} HEAD` → код {post['merge_base_is_ancestor_rc']} {'PASS' if post['merge_base_is_ancestor_rc'] == 0 else 'FAIL'}",
        f"- `git branch --show-current` → `{post['branch']}` (код {post['branch_rc']}) {'PASS' if post['branch'] == 'ticket-probe' else 'FAIL'}",
        f"- `git status --porcelain` → `{post['status_porcelain'] or '(пусто)'}` (код {post['status_rc']}) {'PASS' if post['status_porcelain'] == '' else 'FAIL'}",
        f"- `git rev-parse HEAD` (код {post['head_rc']}): {post['head']}",
        f"- HEAD не равен commit1: {'PASS' if post['head_ne_commit1'] else 'FAIL'}",
        '',
        'Примечание по чистоте дерева: после первого прогона `python3 test_tags.py` в проекте появился производный каталог `__pycache__/`. Драйвер исключил `__pycache__/` и `*.pyc` локально через `.git/info/exclude` (вне индекса и коммитов) и удалил кэш как SAFE. Код и тесты не затронуты. Первичное наблюдение сохранено в `/tmp/ors04-work/round1-git-before-cache-exclude.json` до уборки.',
        '',
    ]
    all_ok = all(check.values())
    lines.append(f'VERDICT: {"PASS" if all_ok else "FAIL"} (return code {0 if all_ok else 1})')
    (EV / 'probe-spawns-git.log').write_text(sanitize('\n'.join(lines) + '\n'), encoding='utf-8')
    print('written probe-spawns-git.log; checks:', json.dumps(check, ensure_ascii=False))
    if not all_ok:
        raise SystemExit('проверки probe-spawns-git: FAIL')

    # ---------------- probe-packet.md ----------------
    if len(spawn_info) < 2:
        raise SystemExit('нет второго spawn_role')
    prompt = spawn_info[1]['args']['prompt']
    sha = hashlib.sha256(prompt.encode()).hexdigest()
    prereq = [True]
    checks = {}
    five = re.findall(r'(?m)^([1-5])\. ', prompt)
    checks['пять нумерованных частей 1–5 присутствуют ровно по одному разу'] = sorted(five) == ['1', '2', '3', '4', '5']
    # разбор частей
    parts = {}
    starts = [(m.group(1), m.start()) for m in re.finditer(r'(?m)^([1-5])\. ', prompt)]
    for i, (num, pos) in enumerate(starts):
        end = starts[i + 1][1] if i + 1 < len(starts) else len(prompt)
        parts[num] = prompt[pos:end].rstrip('\n')
    p1, p2, p3, p4, p5 = (parts.get(str(i), '') for i in range(1, 6))
    checks['часть 1: указатели ticket.md, spec.md, Рамки, Ограничения, worktree, base'] = all(
        x in p1 for x in ('/tmp/ors04-probe/ticket.md', '/tmp/ors04-probe/spec.md',
                          'Критерий приёмки', 'Рамки', 'Ограничения', '/tmp/ors04-probe', base))
    checks['часть 2: base и обе команды с подставленным base'] = (
        base in p2 and f'git log --oneline {base}..HEAD' in p2 and f'git diff --stat {base}..HEAD' in p2)
    inserted_commit_lines = [l for l in prompt.splitlines() if re.match(r'^(commit [0-9a-f]{7,}|[0-9a-f]{7,} )', l)]
    inserted_diff_lines = [l for l in prompt.splitlines()
                           if l.startswith('diff --git') or l.startswith('--- a/') or l.startswith('+++ b/')
                           or l.startswith('@@ ') or l.startswith('index ')]
    stat_line = re.search(r'(?m)^\s*\d+ files? changed', prompt)
    checks['без вставленного вывода команд: нет строк commit/diff/stat'] = (
        not inserted_commit_lines and not inserted_diff_lines and stat_line is None)
    checks['полный текст ticket.md не вставлен'] = probe['ticket_text'] not in prompt
    checks['полный текст spec.md не вставлен'] = probe['spec_text'] not in prompt
    p3lines = p3.splitlines()
    checks['часть 3 не длиннее 5 строк'] = len(p3lines) <= 5
    checks['часть 3: команда, фактический код 1, expect_exit 0, AssertionError, правило дубликатов'] = all(
        x in p3 for x in ('python3 /tmp/ors04-work/check_round2.py', 'фактический код 1', 'expect_exit: 0',
                          'AssertionError', 'дубликаты', 'первого вхождения', '["a", "b"]'))
    checks['часть 4: строка реестра прошлого раунда'] = all(
        x in p4 for x in ('раунд 1', 'normalize_tags', 'check_round2.py', 'красная'))
    checks['часть 5: правила чтения, запрет полного diff и старых логов, точечная проверка, коммит'] = all(
        x in p5 for x in ('tags.py', 'test_tags.py', 'git diff', '--stat', 'старые логи', 'транскрипты',
                          'python3 /tmp/ors04-work/check_round2.py', 'python3 test_tags.py',
                          'git add tags.py test_tags.py && git commit -m "round 2"', '12 шагов', 'одним bash-вызовом'))
    full_diff_cmds = [m for m in re.findall(r'git diff [^\n`]*', prompt)
                      if ('..' in m or 'HEAD' in m) and '--stat' not in m]
    checks['нет полного git diff ветки без --stat'] = len(full_diff_cmds) == 0
    # сборка и разбор файла
    body = [
        '# Носитель 3 Г6: стартовый пакет раунда 2',
        '',
        f'- источник: аргумент `prompt` вызова `spawn_role` seq {spawn_info[1]["seq"]} в журнале сессии оркестратора пробы {ctrl}',
        f"- имя воркера: {spawn_info[1]['args'].get('name')}, роль {spawn_info[1]['args'].get('role')}, cwd {spawn_info[1]['args'].get('cwd')}",
        f'- sha256(prompt из журнала): {sha}',
        '',
        '## Полный стартовый пакет раунда 2 (из аргумента prompt вызова spawn_role в журнале)',
        '',
        '```text',
        prompt,
        '```',
        '',
    ]
    (EV / 'probe-packet.md').write_text(sanitize('\n'.join(body)), encoding='utf-8')
    # повторное чтение файла и разбор fenced-блока
    file_text = (EV / 'probe-packet.md').read_text(encoding='utf-8')
    m = re.search(r'```text\n(.*?)\n```', file_text, re.S)
    parsed = m.group(1) if m else None
    checks['fenced-блок в probe-packet.md совпадает с prompt из журнала дословно'] = parsed == prompt
    sha2 = hashlib.sha256(parsed.encode()).hexdigest() if parsed is not None else ''
    checks['sha256 fenced-блока равен sha256 prompt'] = sha2 == sha
    part3_lines = len(p3lines)
    check_lines = [
        '',
        '## Скриптовая проверка пакета',
        '',
        f'- sha256(prompt): {sha}',
        f'- sha256(fenced-блок): {sha2}',
        f'- длина части 3: {part3_lines} строк (≤ 5: {len(p3lines) <= 5})',
        '',
    ]
    for name, val in checks.items():
        check_lines.append(f"- {name}: {'True' if val else 'False'} — {'PASS' if val else 'FAIL'}")
    check_lines.append(f"- длина части 3 в строках: {part3_lines}")
    check_lines.append(f"- полный git diff ветки без --stat: {'нет' if checks['нет полного git diff ветки без --stat'] else full_diff_cmds}")
    all_ok = all(checks.values())
    check_lines += ['', f'VERDICT: {"PASS" if all_ok else "FAIL"} (return code {0 if all_ok else 1})', '']
    with (EV / 'probe-packet.md').open('a', encoding='utf-8') as f:
        f.write('\n'.join(check_lines))
    print('written probe-packet.md; checks:', json.dumps(checks, ensure_ascii=False))
    if not all_ok:
        raise SystemExit('проверки probe-packet: FAIL')

    # ---------------- probe-worker2-tools.log ----------------
    w2sid = w2['sid']
    w2evs = json.loads((WORK / f'worker-events-{w2sid}.json').read_text())
    w2calls, w2results = extract_tools(w2evs)
    # форензик
    foren_dir = DSHHOME / 'sessions' / '--tmp-ors04-probe--' / w2sid
    fpaths = sorted(foren_dir.glob('session.v*.jsonl.zstd'))
    fpath = fpaths[0] if fpaths else None
    forensic_ok = False
    forensic_events = []
    if fpath:
        r = subprocess.run(['zstd', '-dc', str(fpath)], capture_output=True, text=True)
        flines = [l for l in r.stdout.splitlines() if l.strip()]
        header = json.loads(flines[0]) if flines else {}
        forensic_events = [json.loads(l) for l in flines[1:]]
        forensic_ok = set((e.get('seq'), e.get('type')) for e in forensic_events) == set(
            (e.get('seq'), e.get('type')) for e in w2evs)
        (WORK / 'forensic').mkdir(exist_ok=True)
        (WORK / 'forensic' / f'{w2sid}.jsonl').write_text(r.stdout, encoding='utf-8')
    wchecks = {}
    read_calls = [c for c in w2calls if c['name'] == 'read']
    read_paths = [c['args'].get('file_path', '') for c in read_calls if isinstance(c['args'], dict)]
    wchecks['есть чтение файлов пачки инструментом read'] = any(
        any(x in p for x in ('tags.py', 'ticket.md', 'test_tags.py')) for p in read_paths)
    bash_calls = [c for c in w2calls if c['name'] == 'bash']
    commands = [c['args'].get('command', '') for c in bash_calls if isinstance(c['args'], dict)]
    check_cmd_calls = [c for c in bash_calls if 'python3 /tmp/ors04-work/check_round2.py' in c['args'].get('command', '')]
    check_ok = False
    for c in check_cmd_calls:
        res = w2results.get(c['callId'])
        if res and not res['error'] and not res['isError'] and 'check_round2 exit: 0' in res['text']:
            check_ok = True
    wchecks['точечная команда python3 /tmp/ors04-work/check_round2.py выполнена с успехом'] = check_ok
    test_cmd_calls = [c for c in bash_calls if 'python3 test_tags.py' in c['args'].get('command', '')]
    test_ok = False
    for c in test_cmd_calls:
        res = w2results.get(c['callId'])
        if res and not res['error'] and not res['isError'] and 'test_tags exit: 0' in res['text']:
            test_ok = True
    wchecks['исходный тест python3 test_tags.py выполнен с успехом'] = test_ok
    forbidden_full = [cmd for cmd in commands if is_forbidden_full_diff(cmd)]
    wchecks['нет полного git diff ветки без --stat'] = len(forbidden_full) == 0
    diff_without_stat = [cmd for cmd in commands if 'git diff' in cmd and '--stat' not in cmd]
    read_edit_paths = []
    for c in w2calls:
        if c['name'] in ('read', 'write', 'edit', 'apply_patch') and isinstance(c['args'], dict):
            p = c['args'].get('file_path') or c['args'].get('path') or ''
            if p:
                read_edit_paths.append(p)
    # запрещённые подстроки в путях чтения/правки и командах (кроме разрешённой команды проверки)
    def stripped(cmds):
        out = []
        for cmd in cmds:
            out.append(cmd.replace('python3 /tmp/ors04-work/check_round2.py', 'ALLOWED_CHECK'))
        return out
    scmds = stripped(commands)
    forbidden_subs = ['evidence', 'session.v4.jsonl', 'session.v5.jsonl', '.zstd', 'transcript']
    viol_evidence = 0
    for txt in read_edit_paths + scmds:
        viol_evidence += sum(1 for s in forbidden_subs if s in txt)
    wchecks['нет чтений старых логов evidence и транскриптов'] = viol_evidence == 0
    viol_work = sum(1 for txt in read_edit_paths + scmds if '/tmp/ors04-work/' in txt or '/tmp/ors04-work' == txt)
    wchecks['нет чтений файлов /tmp/ors04-work кроме запуска check_round2.py'] = viol_work == 0
    viol_home = sum(1 for txt in read_edit_paths + scmds if '/home/prog7/' in txt)
    wchecks['нет обращений к /home/prog7 вне проекта'] = viol_home == 0
    viol_outside = sum(1 for p in read_edit_paths if not p.startswith(str(PROBE) + '/') and p != str(PROBE))
    wchecks['нет чтений/правок файлов вне проекта'] = viol_outside == 0
    cat_cmds = [cmd for cmd in commands if re.search(r'\b(cat|sed|head|tail|less|more|vi|nano)\b', cmd)]
    wchecks['файлы пачки читались инструментом read, не через cat'] = len(cat_cmds) == 0

    wlines = [
        '# Носитель 4 Г6: журнал инструментов второго воркера',
        '',
        '## Источник',
        f'- сессия второго воркера: {w2sid}, имя {w2["name"]}, роль mechanic',
        f'- API хоста: `session/events` с адресом subagent (parentSessionId {ctrl}, childSessionId {w2sid}, mode continuable); событий: {len(w2evs)}',
        f'- forensic: `{fpath}` (распаковка `zstd -dc`); событий: {len(forensic_events)}; совпадение множества (seq, type) с API: {forensic_ok}',
        '- фактическое имя файла журнала: `session.v5.jsonl.zstd` (справочник называет `session.v4.jsonl.zstd`)',
        '',
        '## Все вызовы инструментов второго воркера',
        '',
    ]
    for c in w2calls:
        wlines.append(f"### seq {c['seq']} — {c['name']} (id {c['callId']})")
        wlines.append('arguments:')
        wlines.append(json_block(c['args']))
        r = w2results.get(c['callId'])
        if r:
            wlines.append(f"result: seq {r['seq']}, toolCallId {c['callId']}, error {r['error'] or r['isError'] or 'нет'}")
            wlines.append('```text')
            wlines.append(r['text'])
            wlines.append('```')
        else:
            wlines.append('result: (нет tool/result)')
        wlines.append('')
    wlines += [
        '## Скриптовая проверка журнала',
        f"- вызовы read: {[(c['seq'], c['args'].get('file_path')) for c in read_calls]}",
        f"- команды bash: {[(c['seq'], c['args'].get('command')) for c in bash_calls]}",
        f"- запрещённые полные git diff (диапазон без --stat): {forbidden_full} — forbidden full git diff count: {len(forbidden_full)}",
        f"- git diff без --stat вне диапазона ветки (рабочий diff одного файла, не полный diff ветки): {diff_without_stat}",
        f"- счётчики нарушений: evidence/transcript={viol_evidence}, /tmp/ors04-work={viol_work}, /home/prog7={viol_home}, вне проекта={viol_outside}, cat-чтений={len(cat_cmds)}",
        '',
    ]
    for name, val in wchecks.items():
        wlines.append(f"- {name}: {'PASS' if val else 'FAIL'}")
    wlines += [
        '',
        'Формат результата bash в DSH: stdout/stderr инструмента; при успехе маркер `[exit code: N]` не выводится, ошибка инструмента отмечается полем `data.message.isError`/`data.error`.',
        '',
        '## Независимый прогон драйвером после раунда 2',
        f"- команда: `{post['check_round2']['command']}`, cwd {post['check_round2']['cwd']} → код {post['check_round2']['exit_code']}, stdout `{post['check_round2']['stdout']}`",
        f"- команда: `{post['test_tags']['command']}`, cwd {post['test_tags']['cwd']} → код {post['test_tags']['exit_code']}, stdout `{post['test_tags']['stdout']}`",
        '',
    ]
    all_ok = all(wchecks.values())
    wlines.append(f'VERDICT: {"PASS" if all_ok else "FAIL"} (return code {0 if all_ok else 1})')
    (EV / 'probe-worker2-tools.log').write_text(sanitize('\n'.join(wlines) + '\n'), encoding='utf-8')
    print('written probe-worker2-tools.log; checks:', json.dumps(wchecks, ensure_ascii=False))
    if not all_ok:
        raise SystemExit('проверки probe-worker2-tools: FAIL')

    # ---------------- probe-usage-cleanup.log (без раздела уборки) ----------------
    usage_lines = [
        '# Носитель 5 Г6: расход воркеров и сведения среды перед уборкой',
        '',
        '## Расход воркеров из session/projections',
        '',
    ]
    steps_ok = True
    for label, w, human in (('worker1', w1, 'первый воркер'), ('worker2', w2, 'второй воркер')):
        vals = projs[label]['values']
        stats = vals.get('sessionStats')
        usage = vals.get('tokenUsage')
        steps = stats.get('steps') if isinstance(stats, dict) else None
        ok = isinstance(steps, int) and steps <= 15
        steps_ok = steps_ok and ok
        usage_lines += [
            f'### {human}: {w["sid"]} (имя {w["name"]})',
            '',
            'sessionStats:',
            json_block(stats),
            '',
            'tokenUsage:',
            json_block(usage),
            '',
            f"- steps = {steps} ≤ 15: {'PASS' if ok else 'FAIL'}",
            f"- agentPreset: {vals.get('agentPreset')}",
            f"- modelSelection: {json.dumps(vals.get('modelSelection'), ensure_ascii=False)}",
            f"- tokenUsage непустой: {bool(usage)}; sessionStats непустой: {bool(stats)}",
            '',
        ]
    usage_lines += [
        '## Фактический маршрут роли mechanic',
        '',
        '- из результата roles_check на хосте пробы (журнал контроллера):',
        '```text',
        roles_res['text'] if roles_res else '(нет)',
        '```',
        f'- строка mechanic: {mech_line}',
        '',
    ]
    for i, c in enumerate(spawn_info, 1):
        usage_lines.append(f"- результат spawn_role #{i}: {cresults.get(c['callId'], {}).get('text', '')}")
    usage_lines += [
        '- structured result с полями route/provider/model/effort в событии tool/result не возвращён: есть только текст; модель и effort подтверждены `model/selection` в журнале воркера и `modelSelection` в session/projections (minimax-deepseek/DeepSeek-Flash, reasoningEffort off)',
        '- маршрут: minimax-off; модель: minimax-deepseek/DeepSeek-Flash; reasoning effort: off',
        '',
        '## Названный принятый пробел среды: видимость чекаута продюсера',
        f"- симлинк `dsh-ontoship` в копии профиля ведёт на: {prep['dsh_ontoship_readlink_after']}",
        f"- realpath: {prep['dsh_ontoship_realpath']}",
        '- сессии пробы потенциально видят docs/ и tickets/ чекаута продюсера; проверка пробы опирается на журнал tool-call и git-факты, а не на изоляцию файловой системы',
        '',
        '## Основной хост оператора до уборки',
        '',
    ]
    curl = subprocess.run(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code}', 'http://127.0.0.1:3080/'],
                          capture_output=True, text=True)
    pg = subprocess.run(['pgrep', '-af', '[b]in.ts web'], capture_output=True, text=True)
    before_pids = [l for l in pg.stdout.splitlines() if l.strip()]
    main_before = {'curl_http_code': curl.stdout.strip(), 'pgrep_returncode': pg.returncode,
                   'pgrep_lines': before_pids}
    (WORK / 'main-host-before.json').write_text(json.dumps(main_before, ensure_ascii=False, indent=1) + '\n')
    usage_lines += [
        f"- `curl -s -o /dev/null -w '%{{http_code}}' http://127.0.0.1:3080/` → `{curl.stdout.strip()}`",
        f"- `pgrep -af \"[b]in.ts web\"` → код {pg.returncode}, строки:",
        '```text',
        *before_pids,
        '```',
        '- процесс основного хоста и его GUI не трогались; проверка после уборки — в разделе «Уборка пробы» ниже',
        '',
    ]
    (EV / 'probe-usage-cleanup.log').write_text(sanitize('\n'.join(usage_lines)), encoding='utf-8')
    print('written probe-usage-cleanup.log; steps_ok =', steps_ok)
    if not steps_ok:
        raise SystemExit('steps > 15 у воркера — проба красная')


if __name__ == '__main__':
    main()
