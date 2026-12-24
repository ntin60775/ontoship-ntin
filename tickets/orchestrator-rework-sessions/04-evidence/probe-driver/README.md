# Скрипты драйвера пробы тикета 04

Очищенные скрипты без cookie, launch-токена и секретных файлов. Значения
секретов читаются только во время пробы из `/tmp/ors04-work/host.log` и
`/tmp/ors04-work/secrets/cookie.txt` и не печатаются.

Основа взята из `tickets/deliver/03-evidence/drv.py` и `run.py` с заменой
констант пути и порта. Исходники deliver/03 не менялись.

После панели скрипты драйвера правили без перезапуска пробы: права `host.log`,
предикат полного `git diff`, мёртвый цикл в `prep.py` и статус secret scan.
Живую пробу повторно не запускали, факты журнала и коммиты не менялись.

Файлы:
- `collect_evidence.py`
- `drv.py`
- `final_cleanup.py`
- `post_round2.py`
- `prep.py`
- `prompts.py`
- `redcheck.py`
- `setup_probe.py`
- `smoke.py`
- `start_host.py`
- `turn1.py`
- `turn2.py`
- `waitlib.py`
- `check_round2.py`
