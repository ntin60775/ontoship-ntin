---
node_type: index
title: Скиллы — бандлы метода
service: _platform
status: active
updated: 2026-12-27
tags: [index, skills, bundles]
links:
  part_of: [../README.md]
---

# Скиллы

Состав проектных скиллов ведёт один машинный носитель — массив `SKILLS`
установщика `scripts/install.sh`. Канал — `<project>/.agents/skills`.
Глобальный скилл УТР лежит отдельно (см. ниже).
Ядро KB — `kb-search`, `kb-curate`, `init`. Фазы метода — `grilling`,
`to-tickets`, `ship`. Ведение юнита — `orchestrator`. Правило качества —
`testing`. Проекционная валидация спеки — `critic`. Док-часть —
`onto-doc`. Контракт паков стандартов — `pack`. Поставка и обновление
ядра в проекте — `deliver`. Переходы потребителя (файл состояния, реестр
ролей, жанр dry-contract) исполняет движок `upgrade` пакетами, не бандл.
Бандл `migrate` выведен.

- [kb-search/](kb-search/SKILL.md) — движок GitMark и поиск по KB.
- [kb-curate/](kb-curate/SKILL.md) — CREATE, UPDATE, DEPRECATE, LINK,
  REINDEX; модель онтологии.
- [init/](init/SKILL.md) — управляемый блок, `.gitignore`, конфиг ролей;
  машинный источник перечня ролей `roles.py`.
- [grilling/](grilling/SKILL.md) — интервью по фронтиру, выход в спеку
  на план-гейт.
- [to-tickets/](to-tickets/SKILL.md) — нарезка спеки на tracer-bullet
  тикеты.
- [ship/](ship/SKILL.md) — один проход тикета в общем worktree и ветке
  юнита. Проверки, панель и строка статуса готовности. Единое слияние
  юнита, шаг post-merge и синхронизация на рубеже юнита.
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
Глобальный скилл `simplified-technical-russian` (УТР) лежит в
`skills/simplified-technical-russian/`: вендоренная копия с глоссарием метода
и линтером ([описание](simplified-technical-russian/README.md),
[источник](simplified-technical-russian/VENDOR.md)). На машине его подключает
ссылка `~/.agents/skills/simplified-technical-russian`. Установщик
`install.sh` не копирует этот скилл в проект. Старую проектную копию
установщик убирает при следующей установке; настоящий каталог уходит в архив.

Новый скилл добавляют одним коммитом. Он получает бандл в
`scripts/install.sh`, строку здесь, кортеж в `tests/test_install.py` и пин
состава в `tests/test_pack_channel.py`. Паритет держит тот же тест. Вывод
бандла делают тем же изменением. Имя уходит в `RETIRED_SKILLS`
установщика, строка здесь и кортеж в `tests/test_install.py` снимаются,
пин состава меняется. Вывод сторожит `tests/test_retired_skills.py`.
Строка «Раскладки» в `AGENTS.md` ведёт сюда.
