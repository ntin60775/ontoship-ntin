# Т04 — Печать версии и состояние без печати

Блокеры: 03.

Зачем: сейчас версия потребителя нигде не записана, а протокол поставки
запрещает `deployed.json`. Печать версии — общий факт для поставки и
обновления; без неё движок не отличает дрейф от неизвестного состояния.

## Демо-путь

`scripts/install.sh` ставит `.agents/ontoship.json` схемы
`ontoship-stamp/1`; повторная установка не плодит дубль. `upgrade apply`
пишет ту же форму; тест сравнивает форму. Потребитель без печати:
`status` говорит «версия неизвестна», «дрейф не вычислим», план строится
по предикатам; после успешного `apply` печать — целевая версия. Фикстуры
смешанных состояний (снятый `config.toml`, заархивированный файл
состояния, нет `issues/`, нет печати) разбираются по предикатам; версия
ниже `base` — «старше базы», а не стоп; расхождение внутри базы — стоп.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К4.1 | Г5 | `tickets/upgrade-engine/04-evidence/install-stamp.log` | `pytest tests/test_install.py::test_install_writes_stamp_once` | `install.sh` создаёт `.agents/ontoship.json`, повтор не плодит дубль, поле раскладки — `unknown`; тест зелёный |
| К4.2 | Г5 | `tickets/upgrade-engine/04-evidence/apply-stamp.log` | `probe tickets/upgrade-engine/04-evidence/apply-stamp.log` | `upgrade apply` пишет ту же форму печати, что и `install.sh`; тест сравнивает форму; `status` читает печать |
| К4.3 | Г5 | `tickets/upgrade-engine/04-evidence/no-stamp.log` | `probe tickets/upgrade-engine/04-evidence/no-stamp.log` | без печати: версия неизвестна, дрейф не вычислим, план по предикатам; после успешного `apply` печать — целевая версия |
| К4.4 | Г5 | `tickets/upgrade-engine/04-evidence/mixed-states.log` | `probe tickets/upgrade-engine/04-evidence/mixed-states.log` | фикстуры смешанных состояний разбираются по предикатам; версия ниже `base` — «старше базы»; расхождение печати и реестра не ниже `base` — стоп с названной причиной |
