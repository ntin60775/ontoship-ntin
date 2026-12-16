# Ишью 29 — DSH-only: снять ZCode/Qoder legacy и старые планы с контракта

Статус: closed
Метки: documentation, tests
Источник: решение оператора после гейта проекций orchestrator-role (D1); сессия lead
Проекция: —

## Проблема

Оператор зафиксировал: OntoShip живёт только под DSH; ZCode и Qoder не
поддерживаются, `dsh-ontoship` обязателен. В активном корпусе ещё остались
старые харнесс-планы и их контракты:

- `dsh-adaptation.md` (`unit: done`) требует работы «без DSH-плагина» и
  держит ZCode legacy; это D1 первого прохода гейта orchestrator-role;
- `harness-agnostic.md` (`unit: done`) описывает общий корень для zcode,
  DSH и Qoder;
- `docs/reference/harnesses.md` несёт матрицу трёх харнессов и разделы
  «zcode — снят», «Qoder — пробел»;
- `skills/ship/references/review-panel.md` и
  `skills/onto-doc/references/ontodoc-run.md` содержат Qoder-разделы;
- `scripts/install.sh` и тесты чистят legacy-корни `.zcode`/`.qoder`;
- `docs/README.md`, `docs/reference/README.md` и индекс планов описывают
  старую мультихарнесс-картину.

ZCode-адаптера в текущем дереве уже нет; остались именно контракты и
документация, поэтому старые планы продолжают читаться как действующие.

## Что сделать

- Зафиксировать DSH-only в каноне, README и AGENTS: единственный харнесс —
  DSH, хост-плагин `dsh-ontoship` обязателен, ZCode/Qoder не поддерживаются.
- Снять `dsh-adaptation.md` и `harness-agnostic.md` с контракта (архив/
  история); актуальные DSH-правила оставить в действующих документах.
- Свести `docs/reference/harnesses.md` к DSH; убрать zcode/Qoder-матрицу,
  Qoder-разделы из скиллов и legacy-очистку `.zcode`/`.qoder` из установщика
  и тестов; `.dsh` как старый DSH-корень оставить.
- Обновить сторожащие тесты; исторические tickets/evidence и вендоренный
  движок не трогать.
- Закрыть D1 в отчёте гейта проекций orchestrator-role.

Гейт `orchestrator-role` уже пройден; его спека от этой чистки не зависит.

## Результат

Закрыто DSH-only чисткой (коммит `a05830d`). `dsh-adaptation.md` и
`harness-agnostic.md` — `status: archived` с `Superseded:`; harnesses.md,
скиллы панели и онто-дока, установщик и тесты сведены к DSH; `.dsh` оставлен;
legacy `.zcode`/`.qoder` из установки и тестов убран. D1 в записи гейта
`orchestrator-role` закрыт; вердикт первого прохода №4 сохранён.
