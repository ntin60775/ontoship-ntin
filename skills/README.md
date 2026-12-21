---
node_type: index
title: Скиллы — бандлы метода
service: _platform
status: active
updated: 2026-12-21
tags: [index, skills, bundles]
links:
  part_of: [../README.md]
---

# Скиллы

Состав скиллов ведёт один машинный носитель — массив `SKILLS`
установщика `scripts/install.sh`; канал один —
`<project>/.agents/skills`. Ядро KB — `kb-search`, `kb-curate`, `init`;
фазы метода — `grilling`, `to-tickets`, `ship`; ведение юнита —
`orchestrator`; правило качества — `testing`; проекционная валидация
спеки — `critic`; док-часть — `onto-doc`; контракт паков стандартов —
`pack`; поставка и обновление ядра в проекте — `deliver`; переходы
потребителя (файл состояния, реестр ролей, жанр dry-contract) исполняет
движок `upgrade` пакетами, не бандл: бандл `migrate` выведен.

- [kb-search/](kb-search/SKILL.md) — движок GitMark и поиск по KB.
- [kb-curate/](kb-curate/SKILL.md) — CREATE, UPDATE, DEPRECATE, LINK,
  REINDEX; модель онтологии.
- [init/](init/SKILL.md) — управляемый блок, `.gitignore`, конфиг ролей;
  машинный источник перечня ролей `roles.py`.
- [grilling/](grilling/SKILL.md) — интервью по фронтиру, выход в спеку
  на план-гейт.
- [to-tickets/](to-tickets/SKILL.md) — нарезка спеки на tracer-bullet
  тикеты.
- [ship/](ship/SKILL.md) — один проход: worktree, тесты, ревью-панель,
  merge.
- [orchestrator/](orchestrator/SKILL.md) — оркестратор юнита: сводка,
  следующий шаг и ведение тикета ролями раскладки.
- [testing/](testing/SKILL.md) — классы тестов и планка качества.
- [critic/](critic/SKILL.md) — проекционная валидация спеки до нарезки:
  первый проход инвариантов, затем консилиум; один прогон на юнит;
  отчёт триажа — запись гейта проекций.
- [onto-doc/](onto-doc/SKILL.md) — тяжёлая док-часть: fan-out кураторов
  по плану.
- [pack/](pack/SKILL.md) — контракт паков стандартов: манифест,
  стандарты, чек-листы ролей, гейты как данные; валидатор и эталонный
  пак.
- [deliver/](deliver/SKILL.md) — поставка и обновление ядра в проекте:
  протокол, коннектор к реестру потребителей, контракт акта rollout.
- [simplified-technical-russian/](simplified-technical-russian/SKILL.md) —
  вендоренная копия скилла УТР с глоссарием метода и линтером;
  [описание](simplified-technical-russian/README.md),
  [источник](simplified-technical-russian/VENDOR.md).

Новый скилл появляется бандлом в `scripts/install.sh`, строкой здесь,
кортежем в `tests/test_install.py` и пином состава в
`tests/test_pack_channel.py` — одним коммитом; паритет держит тот же
тест. Вывод бандла — имя в `RETIRED_SKILLS` установщика, снятые строка
здесь и кортеж в `tests/test_install.py`, пин состава — тем же
изменением; вывод сторожит `tests/test_retired_skills.py`.
Строка «Раскладки» в `AGENTS.md` ведёт сюда.
