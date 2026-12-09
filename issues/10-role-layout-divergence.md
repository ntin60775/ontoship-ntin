# Ишью 10 — dsh-adaptation: «стандартная раскладка» маршрутов против живого реестра

Статус: closed
Метки: bug, documentation
Источник: tickets/dry-contract/05-evidence/batch-a-diff.md, 00-projection-report.md
Проекция: —

## Проблема

`docs/plans/dsh-adaptation.md` (закрытая спека, гейт пройден) в решении 5
и в Г2 фиксирует стандартную раскладку ролей как: все ревьюеры и
`curator` — `qwen-token-plan/qwen3.8-flash` с `xhigh`, `critic` —
`qwen-token-plan-max/qwen4-max-preview` с `medium`.

Живой реестр `.agents/config.toml` и матрица поставки `init` держат
другое: `reviewer-spec` — `qwen-token-plan-max/qwen4-max`/`medium`,
`reviewer-tests` — `qwen-token-plan-glm/glm-5.4`/`max`, `reviewer-code` —
`deepseek-account/deepseek-flash`/`max`, `reviewer-kb` —
`qwen-token-plan/qwen3.8-flash`/`xhigh`, `critic` —
`qwen-token-plan-glm/glm-5.4`/`max`, `curator` —
`deepseek-account/deepseek-flash`/`low`.

Раскладка менялась решениями оператора 2026-11-16, 2026-11-22 и
2026-11-27, но решение 5 спеки не обновлено и читается как действующая
норма. `init` в этом же репозитории пишет прямо противоположную.

## Проверено

- `review-config.md` и `standards-autoship.md` литералов маршрутов не
  несут (`grep` по `qwen|glm-5` — пусто); расхождение держит
  `dsh-adaptation.md` (решение 5, Г2).
- `review-output.md:97` и `core-team-boundaries.md:329` называют модели,
  но это proof-строки прогонов (что было), не нормы: в скоуп не входят.
- Единственные действующие литералы матрицы — `skills/init/SKILL.md`
  (таблица «Стандартная раскладка») и `.agents/config.toml`; паритет
  сторожат `tests/test_skill_init.py` (`LAYOUT_NEEDLES`) и
  `tests/test_role_registry.py`.

## Что сделать

- привести решение 5 и Г2 `dsh-adaptation` к действующей матрице либо
  пометить клаузу вытесненной (правка закрытой спеки — решением
  оператора);
- сверить, что новая формулировка не дублирует таблицу `init`: норма
  живёт в одном носителе, спека ссылается, а не пересказывает;
- регресс не нужен: матрицу уже сторожат два теста.

## Решение

Решение 5 и Г2 `dsh-adaptation` больше не пересказывают матрицу: раскладка
живёт в одном носителе — таблица «Стандартная раскладка» в
`skills/init/SKILL.md`, живой реестр проекта — `.agents/config.toml`;
паритет сторожат `tests/test_skill_init.py` (`LAYOUT_NEEDLES`) и
`tests/test_role_registry.py`. Литералов маршрутов в спеке нет — второй
источник снят.
