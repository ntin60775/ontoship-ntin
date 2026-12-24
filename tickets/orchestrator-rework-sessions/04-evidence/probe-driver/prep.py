#!/usr/bin/env python3
"""A1: изолированный DSH_HOME в /tmp для пробы тикета 04."""
import json
import os
import pathlib
import shutil
import socket
import subprocess
import sys

DSH = pathlib.Path('/home/prog7/.dsh')
ROOT = pathlib.Path('/tmp/ors04-dsh-home')
WORK = pathlib.Path('/tmp/ors04-work')
HARNESS = pathlib.Path('/home/prog7/home/dev/contrib/forks/deepseek-harness')
SECRETS = WORK / 'secrets'


def free_port() -> int:
    while True:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind(('127.0.0.1', 0))
        p = s.getsockname()[1]
        s.close()
        if p == 3080:
            continue
        chk = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            chk.bind(('127.0.0.1', p))
            chk.close()
        except OSError:
            chk.close()
            continue
        return p


def sh(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def main() -> None:
    if ROOT.exists():
        raise SystemExit(f'каталог уже существует: {ROOT}')
    ROOT.mkdir(mode=0o700)
    SECRETS.mkdir(mode=0o700, exist_ok=True)
    os.chmod(SECRETS, 0o700)

    # Порт программы
    p = free_port()
    (WORK / 'port.txt').write_text(str(p) + '\n')

    # Копирование только перечисленного
    shutil.copytree(DSH / 'profiles', ROOT / 'profiles', symlinks=True)
    shutil.copy2(DSH / '.credentials.yaml', ROOT / '.credentials.yaml')
    os.chmod(ROOT / '.credentials.yaml', 0o600)
    shutil.copy2(DSH / 'cordis.patch.yml', ROOT / 'cordis.patch.yml')
    shutil.copy2(DSH / '.anonymous-user-id', ROOT / '.anonymous-user-id')
    (ROOT / 'ontoship').mkdir(mode=0o700, exist_ok=True)
    shutil.copy2(DSH / 'ontoship' / 'layouts.yaml', ROOT / 'ontoship' / 'layouts.yaml')

    copied_top = sorted(x.name for x in ROOT.iterdir())
    copied_profiles = sorted(x.name for x in (ROOT / 'profiles').iterdir())
    copied_ontoship = sorted(x.name for x in (ROOT / 'ontoship').iterdir())

    # Факты исключения
    excl = {}
    for name in ('sessions', 'state', 'attachments', 'storages'):
        rc, _, _ = sh(['test', '-e', str(ROOT / name)])
        excl[name] = rc

    # Снятие контуров 1С в копии профиля web
    prof = ROOT / 'profiles' / 'web'
    pkg_path = prof / 'package.json'
    pkg = json.loads(pkg_path.read_text())
    deps = pkg.get('dependencies', {})
    remove_deps = [k for k in deps if k in ('dsh-1c-contour', '@ingvarconsulting/unica')]
    for k in remove_deps:
        del deps[k]
    prof_dsh = pkg.get('dsh', {}).get('profile', {})
    bundles = prof_dsh.get('bundles', [])
    remove_bundles = [b for b in bundles if b in ('dsh-1c-contour', '@ingvarconsulting/unica')]
    prof_dsh['bundles'] = [b for b in bundles if b not in remove_bundles]
    pkg_path.write_text(json.dumps(pkg, ensure_ascii=False, indent=2) + '\n')

    removed_nm = []
    for rel in ('node_modules/dsh-1c-contour', 'node_modules/@ingvarconsulting/unica'):
        t = prof / rel
        if t.is_symlink():
            t.unlink()
            removed_nm.append(rel)
        elif t.exists():
            shutil.rmtree(t)
            removed_nm.append(rel)
    scope = prof / 'node_modules' / '@ingvarconsulting'
    if scope.is_dir() and not any(scope.iterdir()):
        scope.rmdir()

    # Ссылки в cordis-конфигах копии
    refs = []
    for name in ('cordis.patch.yml', 'cordis.yml'):
        f = prof / name
        if f.exists():
            for i, line in enumerate(f.read_text(errors='replace').splitlines(), 1):
                low = line.lower()
                if ('1c-contour' in low or 'ingvarconsulting' in low or 'unica' in low) and not line.strip().startswith('#'):
                    refs.append(f'{name}:{i}')
    removed_profile_dirs = []
    for candidate in ('dsh-1c-contour', 'unica', '@ingvarconsulting'):
        t = prof / candidate
        if t.exists() and candidate != 'unica':
            # профильные каталоги контуров не найдены; ничего не удаляем наугад
            pass

    # Перевязка внешних симлинков
    relinked = []
    dangling = []
    internal = 0
    dsh_ontoship_before = os.readlink(prof / 'node_modules' / 'dsh-ontoship')
    for dirpath, dirnames, filenames in os.walk(ROOT, followlinks=False):
        for name in dirnames + filenames:
            cp = pathlib.Path(dirpath) / name
            if not cp.is_symlink():
                continue
            rel = cp.relative_to(ROOT)
            orig = DSH / rel
            try:
                target = os.readlink(orig)
            except OSError:
                continue
            orig_abs = os.path.normpath(os.path.join(os.path.dirname(str(orig)), target))
            if not os.path.exists(orig_abs):
                dangling.append(str(rel))
                continue
            outside = not (orig_abs == str(DSH) or orig_abs.startswith(str(DSH) + os.sep))
            if outside:
                cp.unlink()
                os.symlink(orig_abs, cp)
                relinked.append({'link': str(rel), 'target': orig_abs})
            else:
                internal += 1
    dsh_ontoship_after = os.readlink(prof / 'node_modules' / 'dsh-ontoship')

    # Факты чекаута DSH
    rc_commit, commit, _ = sh(['git', 'rev-parse', 'HEAD'], cwd=HARNESS)
    rc_status, status, _ = sh(['git', 'status', '--porcelain'], cwd=HARNESS)
    version = json.loads((HARNESS / 'package.json').read_text())['version']
    rc_tag, tags, _ = sh(['git', 'describe', '--tags', '--always', '--dirty'], cwd=HARNESS)
    node = shutil.which('node') or '/home/prog7/.local/share/node-lts/bin/node'
    rc_node, node_ver, _ = sh([node, '--version'])

    # Раскладка копии
    import yaml
    lay = yaml.safe_load((ROOT / 'ontoship' / 'layouts.yaml').read_text())
    routes = {r['name']: r for r in lay.get('routes', [])}
    active = [l for l in lay.get('layouts', []) if l.get('active')]
    mechanics = []
    for l in active:
        mr = l['roles'].get('mechanic')
        r = routes.get(mr, {})
        mechanics.append({
            'layout': l['name'], 'pool': l.get('pool'), 'gaps_roles': sorted(l['roles'].keys()),
            'mechanic_route': mr, 'provider': r.get('provider'), 'model': r.get('model'),
            'effort': r.get('effort'), 'peak': r.get('peak'), 'peak_target': r.get('peak_target'),
            'peak_windows': r.get('peak_windows'),
        })

    facts = {
        'port': p,
        'copied_top': copied_top,
        'copied_profiles': copied_profiles,
        'copied_ontoship': copied_ontoship,
        'excluded_test_e_rc': excl,
        'removed_deps': remove_deps,
        'removed_bundles': remove_bundles,
        'removed_node_modules': removed_nm,
        'cordis_refs': refs,
        'relinked_count': len(relinked),
        'relinked': relinked,
        'internal_symlinks_kept': internal,
        'dangling_kept_count': len(dangling),
        'dangling_kept': dangling,
        'dsh_ontoship_readlink_before': dsh_ontoship_before,
        'dsh_ontoship_readlink_after': dsh_ontoship_after,
        'dsh_ontoship_realpath': os.path.realpath(prof / 'node_modules' / 'dsh-ontoship'),
        'dsh_commit': commit,
        'dsh_commit_rc': rc_commit,
        'dsh_status_porcelain': status,
        'dsh_status_rc': rc_status,
        'dsh_version': version,
        'dsh_describe': tags,
        'node': node,
        'node_version': node_ver,
        'layouts_active': mechanics,
    }
    (WORK / 'prep-facts.json').write_text(json.dumps(facts, ensure_ascii=False, indent=1) + '\n')
    print(json.dumps({k: facts[k] for k in (
        'port', 'copied_top', 'copied_profiles', 'copied_ontoship', 'excluded_test_e_rc',
        'removed_deps', 'removed_bundles', 'removed_node_modules', 'cordis_refs',
        'relinked_count', 'internal_symlinks_kept', 'dangling_kept_count',
        'dsh_ontoship_readlink_after', 'dsh_ontoship_realpath', 'dsh_commit', 'dsh_version',
        'node', 'node_version', 'layouts_active')}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
