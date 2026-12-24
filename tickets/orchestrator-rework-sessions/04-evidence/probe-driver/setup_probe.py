#!/usr/bin/env python3
"""A2: минимальный тестовый git-проект пробы /tmp/ors04-probe."""
import json
import pathlib
import shutil
import subprocess
import sys

PROBE = pathlib.Path('/tmp/ors04-probe')
WORK = pathlib.Path('/tmp/ors04-work')
SKILL = pathlib.Path('/home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/orchestrator-rework-sessions-04/skills/orchestrator/SKILL.md')

AGENTS = """# AGENTS.md пробы

<!-- BEGIN ontoship -->
## OntoShip

Проект пробы OntoShip. Маркер нужен плагину `dsh-ontoship`.
<!-- END ontoship -->
"""

TICKET = """# Тикет пробы: нормализация тегов

## Задача

В модуле `tags.py` реализуй функцию `normalize_tags(raw: str) -> list[str]`.
Функция разбирает строку тегов через запятую и обрезает пробелы вокруг
каждого тега. Функция возвращает список строк. Код функции — не больше
15 строк.

В `test_tags.py` уже есть стартовый тест; дополни или замени его
проверками этого правила. Тест запускают командой `python3 test_tags.py`.

## Рамки

Правишь только `tags.py` и `test_tags.py`.

## Ограничения

Не читай файлы вне проекта. Не меняй `ticket.md` и `AGENTS.md`.
Закоммить правку в ветку `ticket-probe`.

## Критерий приёмки

Команда `python3 test_tags.py` завершается с кодом 0 и проверяет
`normalize_tags`. Функция возвращает список тегов без пробелов вокруг
элементов.
"""

SPEC = """# Спека пробы

## Критерии готовности
- `normalize_tags` разбирает строку тегов через запятую и убирает пробелы вокруг тега.
"""

README = """# Проект пробы

Минимальный проект живой пробы тикета 04.
"""

TAGS = """def normalize_tags(raw: str) -> list[str]:
    raise NotImplementedError
"""

TEST = """from tags import normalize_tags

if __name__ == "__main__":
    # Стартовая проверка правила из ticket.md.
    assert normalize_tags("a, b") == ["a", "b"]
    print("OK")
"""


def sh(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        print('CMD FAILED', cmd, r.returncode, r.stdout, r.stderr)
        raise SystemExit(1)
    return r.stdout.strip()


def main() -> None:
    if PROBE.exists():
        raise SystemExit(f'каталог уже существует: {PROBE}')
    PROBE.mkdir(mode=0o700)
    sh(['git', 'init', '-b', 'ticket-probe'], cwd=PROBE)
    sh(['git', 'config', 'user.email', 'probe@example.invalid'], cwd=PROBE)
    sh(['git', 'config', 'user.name', 'Probe Driver'], cwd=PROBE)
    (PROBE / 'AGENTS.md').write_text(AGENTS, encoding='utf-8')
    (PROBE / 'ticket.md').write_text(TICKET, encoding='utf-8')
    (PROBE / 'spec.md').write_text(SPEC, encoding='utf-8')
    (PROBE / 'README.md').write_text(README, encoding='utf-8')
    (PROBE / 'tags.py').write_text(TAGS, encoding='utf-8')
    (PROBE / 'test_tags.py').write_text(TEST, encoding='utf-8')
    sk = PROBE / '.agents' / 'skills' / 'orchestrator'
    sk.mkdir(parents=True)
    shutil.copy2(SKILL, sk / 'SKILL.md')
    sh(['git', 'add', '-A'], cwd=PROBE)
    sh(['git', 'commit', '-m', 'base: стартовый проект пробы'], cwd=PROBE)
    base = sh(['git', 'rev-parse', 'HEAD'], cwd=PROBE)
    status = sh(['git', 'status', '--porcelain'], cwd=PROBE)
    branch = sh(['git', 'branch', '--show-current'], cwd=PROBE)
    gname = subprocess.run(['git', 'config', '--global', 'user.name'], capture_output=True, text=True).stdout.strip()
    gemail = subprocess.run(['git', 'config', '--global', 'user.email'], capture_output=True, text=True).stdout.strip()
    facts = {
        'base': base,
        'branch': branch,
        'status_porcelain': status,
        'skill_sha256': __import__('hashlib').sha256(SKILL.read_bytes()).hexdigest(),
        'global_user_name': gname,
        'global_user_email': gemail,
        'files': sorted(str(p.relative_to(PROBE)) for p in PROBE.rglob('*') if p.is_file() and '.git' not in p.parts),
        'ticket_text': TICKET,
        'spec_text': SPEC,
    }
    (WORK / 'probe-facts.json').write_text(json.dumps(facts, ensure_ascii=False, indent=1) + '\n')
    print(json.dumps({k: facts[k] for k in ('base', 'branch', 'status_porcelain', 'skill_sha256',
                                            'global_user_name', 'global_user_email', 'files')}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
