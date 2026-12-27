# 01 — Проба части A: уникальная сортировка

Блокеры: нет

**Спека:** [docs/plans/probe-unit-flow.md](../../docs/plans/probe-unit-flow.md)

## Зачем

Тикет создаёт первый игровой тестовый файл. Он проверяет исполнение тикета
с `Блокеры: нет` и запись доказательства в ветку юнита.

## Что сделать

1. Создайте `tests/test_probe_part_a.py` с точным текстом из блока ниже.
2. Создайте каталог `tickets/probe-unit-flow/01-evidence/`.
3. Запустите из корня клона команду
   `python3 -m pytest tests/test_probe_part_a.py::test_probe_part_a_unique_sorted -q`.
4. Сохраните полный текст команды, её вывод и код возврата в
   `tickets/probe-unit-flow/01-evidence/pytest-a.log`.
5. Закоммитьте файл теста и лог в текущую ветку юнита.

Входные данные полные, все решения заданы этим тикетом. Вопросов оператору
не задавайте. Выполняйте действия сразу за один проход.

Файл лога лежит в ветке юнита и коммитится туда. Файл тикета не содержит
строк статуса: оркестратор добавит ровно одну строку статуса готовности
после приёмки. Не добавляйте в файл тикета другие строки статуса.

Точный текст `tests/test_probe_part_a.py`:

```python
"""Пробный тест части A игрового юнита probe-unit-flow."""


def unique_sorted(values):
    return sorted(set(values))


def test_probe_part_a_unique_sorted():
    """spec: docs/plans/probe-unit-flow.md#Г1."""
    assert unique_sorted([3, 1, 2, 1]) == [1, 2, 3]
```

## Демо-путь

1. Покажите файл `tests/test_probe_part_a.py` и запуск
   `python3 -m pytest tests/test_probe_part_a.py::test_probe_part_a_unique_sorted -q`
   с кодом 0 и строкой `1 passed`.
2. Покажите лог `tickets/probe-unit-flow/01-evidence/pytest-a.log` и коммит
   в ветке юнита.

## Граница

- Ответственность: создание `tests/test_probe_part_a.py` и лога
  `tickets/probe-unit-flow/01-evidence/pytest-a.log`.
- Разрешённые связи: локальный `pytest`, git-коммит в ветку юнита, файлы
  спеки и тикета.
- Общие части: `docs/plans/probe-unit-flow.md` и тикет
  `tickets/probe-unit-flow/02-probe-part-b.md` не меняются.
- Интерфейсные поверхности: нет

## Критерии приёмки

| ID | проверяет | вид | артефакт | проверка | ожидание |
|---|---|---|---|---|---|
| К1.1 | Г1 | spec | tickets/probe-unit-flow/01-evidence/pytest-a.log | pytest tests/test_probe_part_a.py::test_probe_part_a_unique_sorted | Тест падает на базовом коммите (файла теста ещё нет на базе, pytest возвращает ненулевой код). После создания файла pytest завершается кодом 0, лог команды и вывода сохранён в артефакте |

## Что не входит

- Файл `tests/test_probe_part_b.py` и тикет 02.
- Правки `.bsl`, `skills/` и пакета перехода.
- Запуск `pytest` без пути к файлу или запуск `tests/e2e/`.
