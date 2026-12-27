# 02 — Проба части B: конвертация температуры

Блокеры: 01

**Спека:** [docs/plans/probe-unit-flow.md](../../docs/plans/probe-unit-flow.md)

## Зачем

Тикет создаёт второй игровой тестовый файл. Он стартует после строки статуса
готовности тикета 01. Тикет проверяет исполнение тикета с одним блокером и
запись доказательства в ветку юнита.

## Что сделать

1. Создайте `tests/test_probe_part_b.py` с точным текстом из блока ниже.
2. Создайте каталог `tickets/probe-unit-flow/02-evidence/`.
3. Запустите из корня клона команду
   `python3 -m pytest tests/test_probe_part_b.py::test_probe_part_b_celsius -q`.
4. Сохраните полный текст команды, её вывод и код возврата в
   `tickets/probe-unit-flow/02-evidence/pytest-b.log`.
5. Закоммитьте файл теста и лог в текущую ветку юнита.

Входные данные полные, все решения заданы этим тикетом. Вопросов оператору
не задавайте. Выполняйте действия сразу за один проход.

Файл лога лежит в ветке юнита и коммитится туда. Файл тикета не содержит
строк статуса: оркестратор добавит ровно одну строку статуса готовности
после приёмки. Не добавляйте в файл тикета другие строки статуса.

Точный текст `tests/test_probe_part_b.py`:

```python
"""Пробный тест части B игрового юнита probe-unit-flow."""


def fahrenheit_to_celsius(value):
    return (value - 32) * 5 / 9


def test_probe_part_b_celsius():
    """spec: docs/plans/probe-unit-flow.md#Г2."""
    assert fahrenheit_to_celsius(32) == 0
    assert fahrenheit_to_celsius(212) == 100
```

## Демо-путь

1. Покажите файл `tests/test_probe_part_b.py` и запуск
   `python3 -m pytest tests/test_probe_part_b.py::test_probe_part_b_celsius -q`
   с кодом 0 и строкой `1 passed`.
2. Покажите лог `tickets/probe-unit-flow/02-evidence/pytest-b.log` и коммит
   в ветке юнита.

## Граница

- Ответственность: создание `tests/test_probe_part_b.py` и лога
  `tickets/probe-unit-flow/02-evidence/pytest-b.log`.
- Разрешённые связи: локальный `pytest`, git-коммит в ветку юнита, файлы
  спеки и тикета.
- Общие части: `docs/plans/probe-unit-flow.md` и тикет
  `tickets/probe-unit-flow/01-probe-part-a.md` не меняются.
- Интерфейсные поверхности: нет

## Критерии приёмки

| ID | проверяет | вид | артефакт | проверка | ожидание |
|---|---|---|---|---|---|
| К2.1 | Г2 | spec | tickets/probe-unit-flow/02-evidence/pytest-b.log | pytest tests/test_probe_part_b.py::test_probe_part_b_celsius | Тест падает на базовом коммите (файла теста ещё нет на базе, pytest возвращает ненулевой код). После создания файла pytest завершается кодом 0, лог команды и вывода сохранён в артефакте |

## Что не входит

- Файл `tests/test_probe_part_a.py` и тикет 01.
- Правки `.bsl`, `skills/` и пакета перехода.
- Запуск `pytest` без пути к файлу или запуск `tests/e2e/`.
