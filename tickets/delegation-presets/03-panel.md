# 03 — Панель раскладок

Блокеры: 02.
Статус: влит 2026-12-10

Зачем: раскладку переключают руками, и переключение не должно требовать
редактора YAML. Панель правит тот же файл, что и плагин, одной дорогой
записи; внешняя правка подхватывается наблюдением.

## Демо-путь

Скриншот панели, где раскладка переключена кликом, маршрут роли
отредактирован и пул изменён; файл раскладки после этого содержит новые
значения.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К3.1 | Г6 | `tickets/delegation-presets/03-evidence/build.log` | `probe tickets/delegation-presets/03-evidence/build.log` | клиентский плагин собирается; экран по макету `tickets/delegation-presets/mockups/presets-ui.html`: переключение раскладки одним кликом, таблица «роль → маршрут», редактируемые маршруты (провайдер, модель, уровень, пик), пул с добавлением и удалением, строка окон пика |
| К3.2 | Г6 | `tickets/delegation-presets/03-evidence/panel-write.log` | `probe tickets/delegation-presets/03-evidence/panel-write.log` | запись идёт хост-методом через временный файл и переименование; половина файла не пишется; правка активной раскладки не меняет зафиксированную пачку |
| К3.3 | Г6 | `tickets/delegation-presets/03-evidence/panel-watch.log` | `probe tickets/delegation-presets/03-evidence/panel-watch.log` | внешняя правка файла подхватывается наблюдением и видна в панели |
| К3.4 | Г6 | `tickets/delegation-presets/03-evidence/panel.png` | `probe tickets/delegation-presets/03-evidence/panel.png` | скриншот показывает правку маршрута, переключение раскладки и окна пика |
| К3.5 | Г10 | `tickets/delegation-presets/03-evidence/full-suite.log` | `probe tickets/delegation-presets/03-evidence/full-suite.log` | `python3 -m pytest -q` и тесты плагина зелёные |

## Что не входит

Новый источник данных (только файл раскладки), учёт баланса кредитов,
автоматическое переключение по времени.
