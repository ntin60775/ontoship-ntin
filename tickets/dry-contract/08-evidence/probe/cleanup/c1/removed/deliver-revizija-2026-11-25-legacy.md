## Ревизия 2026-11-25 — установщик чистит legacy-записи сам

Прямое решение оператора (проба пробелов, нога legacy): «снести и сам
установщик должен именно сносить. без вопросов». Норма «legacy-корни и
выведенные бандлы установщик не трогает» (тривиальное решение
о drifted-копии, протокол 3 G-16, «Ограничения» этого документа)
ревизована: install-режимы установщика сами сносят
legacy-симлинки, указывающие в чекаут продюсера, без ask; реальные
legacy-копии бандлов тоже сносятся без ask, но только с архивом
в `~/.dsh/state/ontoship/legacy-archive` (ревизия legacy-2, тикет
[10](../../tickets/norm-fixes/10-legacy-real-dirs.md)); миграция знаний
из архива — решением оператора;
выведенные бандлы не трогаются — назвать и спросить.
`--check` read-only: предупреждает о legacy-записях (симлинки и реальные
копии), ничего не удаляет.

Носители: `scripts/install.sh` (`legacy_cleanup`, `legacy_warnings`),
`skills/deliver/SKILL.md` (шаги 3/5), `docs/plans/harness-agnostic.md`
(приписки ревизии), `docs/plans/install-dry-run.md`,
`docs/reference/harnesses.md`, тесты
`tests/test_install.py`, `tests/test_skill_deliver.py`; ревизованные
места тела: тривиальное решение о drifted-копии,
протокол 3 (G-16), «Ограничения», «Контекст»; тикеты
[08](../../tickets/norm-fixes/08-installer-legacy-cleanup.md) и
[10](../../tickets/norm-fixes/10-legacy-real-dirs.md).

