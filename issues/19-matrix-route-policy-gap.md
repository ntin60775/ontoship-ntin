# Ишью 19 — Матрица маршрутов: документация описывает новую политику, код — старую

Статус: open
Метки: bug, documentation, roles
Источник: разбор грязного дерева после v1.0.0, сессия 2026-12-15
Проекция: —

## Проблема

`docs/reference/model-comparison.md` (раздел «Итоговая схема») описывает
раскладку `fresh` так:

| роль | документация | код `layouts.example.yaml` |
|---|---|---|
| `reviewer-spec` | `cash-latest-high` | `qmax` |
| `reviewer-tests` | `cash-latest-high` | `cash-plan` |
| `reviewer-code` | `cash-latest-high` | `cash-plan` |
| `reviewer-kb` | `q38` | `cash-plan-high` |
| `chairman` | `cash-latest-high` | `cash-latest` |
| `curator` | `q38-med` | `q38` (маршрута `q38-med` нет) |
| `mechanic` | `cash-low` | `cash-plan-high` |
| `scout` | `cash-off` | `ds-low` (маршрута `cash-off` нет) |
| пул консилиума | `[q38, cash-latest-high, qmax]` | `[q38, glm-high, qmax]` |

`docs/ops/registry-migration.md` (выведен, история) повторяет ту же новую
матрицу и описывает раскладку `fresh-night` на маршрутах `*-night`;
в коде её нет.

`skills/init/SKILL.md` — рекомендация первого выбора, а не матрица, и по
документации с раскладкой не сверяется; но её строки тоже не совпадают
с «Итоговой схемой».

## Что сделать

- решить, какая матрица действующая: привести код к `model-comparison.md`
  или документацию к коду;
- при выборе документации: добавить маршруты `q38-med`, `cash-off`,
  `*-night` и раскладку `fresh-night`, обновить роли и пул
  `layouts.example.yaml`, тесты плагина и таблицу `init`, если она должна
  следовать той же политике;
- при выборе кода: убрать из живого справочника и выведенного runbook
  описания несуществующих маршрутов и ролей;
- закрыть расхождение тестом: матрица `layouts.example.yaml` и «Итоговая
  схема» не должны расходиться молча.
