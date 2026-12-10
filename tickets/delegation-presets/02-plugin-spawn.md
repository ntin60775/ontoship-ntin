# 02 — Плагин раскладок и `spawn_role`

Блокеры: нет.
Статус: влит 2026-12-10

Зачем: маршрут роли перестаёт быть файлом, который поставляется в каждый
проект. Один механизм резолвит маршрут из активной раскладки и стартует
ребёнка с явным провайдером, моделью и уровнем — класс инцидента
«ребёнок унаследовал маршрут родителя» исчезает. Пул и пик — данные
раскладки, не проза скилла.

## Демо-путь

`roles_check` печатает активную раскладку, профиль, роли, маршруты и
пробелы; `spawn_role` стартует ребёнка на маршруте раскладки; журнал
`~/.dsh/ontoship/routes.log` получает JSONL-строку.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К2.1 | Г3 | `tickets/delegation-presets/02-evidence/schema.log` | `probe tickets/delegation-presets/02-evidence/schema.log` | пул из одного маршрута, дубль `family`, маршрут пула со значением «переждать» и сведение целей окна на одно семейство отвергаются схемой; пул минимум два; председатель — роль `critic` |
| К2.2 | Г4 | `tickets/delegation-presets/02-evidence/loader.log` | `probe tickets/delegation-presets/02-evidence/loader.log` | первый старт без файла создаёт `layouts.yaml` из `layouts.example.yaml` и пишет это в журнал; сломанный YAML, ноль и две активные раскладки — громкий отказ; внешняя правка подхватывается наблюдением |
| К2.3 | Г4 | `tickets/delegation-presets/02-evidence/roles-check.log` | `probe tickets/delegation-presets/02-evidence/roles-check.log` | `roles_check` называет активную раскладку, активный профиль, список ролей, маршруты и пробелы; непокрытая роль — пробел, не молчание |
| К2.4 | Г5 | `tickets/delegation-presets/02-evidence/resolve.log` | `probe tickets/delegation-presets/02-evidence/resolve.log` | с инъекцией часов: границы 08:59/09:00, 11:59/12:00, 13:59/14:00, 17:59/18:00 по Пекину, выходные, отсутствие пересечения с местной полуночью; маршрут без двойника идёт базовым |
| К2.5 | Г5 | `tickets/delegation-presets/02-evidence/resolve.log` | `probe tickets/delegation-presets/02-evidence/resolve.log` | роль не описана, мёртвый маршрут, нет активной раскладки, пик у маршрута «переждать» — отказы; «переждать» даёт немедленный отказ с временем открытия окна, автоматического ожидания нет |
| К2.6 | Г5 | `tickets/delegation-presets/02-evidence/batch.log` | `probe tickets/delegation-presets/02-evidence/batch.log` | пачка открывается и закрывается явными командами плагина; на открытии фиксируются идентификатор раскладки и хеш файла; правка файла между началом и закрытием не меняет маршрут; со следующей пачки применяется; повторное открытие поверх открытой и закрытие без начала — отказы |
| К2.7 | Г5 | `tickets/delegation-presets/02-evidence/journal.log` | `probe tickets/delegation-presets/02-evidence/journal.log` | строка журнала `~/.dsh/ontoship/routes.log` — JSONL: роль, маршрут, время, идентификатор сессии |
| К2.8 | Г5 | `tickets/delegation-presets/02-evidence/spawn-smoke.md` | `probe tickets/delegation-presets/02-evidence/spawn-smoke.md` | ребёнок стартует на дешёвом маршруте раскладки во временном профиле; в отчёте — профиль, маршрут, вывод и строка журнала |
| К2.10 | Г3, Г5 | `tickets/delegation-presets/02-evidence/pool-slots.log` | `probe tickets/delegation-presets/02-evidence/pool-slots.log` | `spawn_role` со слотом пула выдаёт маршруты по кругу в пределах пачки; соседние слоты не на одном семействе, пока пул позволяет; после последнего маршрута счёт идёт сначала; пиковый двойник применяется к выбранному слоту; маршруты не называются скиллом |
| К2.11 | Г4 | `tickets/delegation-presets/02-evidence/roles-check.log` | `probe tickets/delegation-presets/02-evidence/roles-check.log` | `roles_check` печатает профиль, раскладку, роли, маршруты и пробелы; с пробелами отказывает `ROLES_GAPS` с полным отчётом и `exitCode: 1`, без пробелов — успех и `exitCode: 0` |
| К2.9 | Г10 | `tickets/delegation-presets/02-evidence/full-suite.log` | `probe tickets/delegation-presets/02-evidence/full-suite.log` | `npm --prefix plugins/dsh-ontoship test` и `python3 -m pytest -q` зелёные; `gitmark lint --strict` чисто |

## Что не входит

Панель (тикет 03), удаление `.agents/config.toml` и правка `init`/`deliver`
(тикет 04), перенос парка (тикет 05).
