# Тикет 01 — init: три файла и блок без файла состояния

Юнит: continue-removal. Спека: [docs/plans/continue-removal.md](../../docs/plans/continue-removal.md).
Блокеры: нет (базовый коммит).

## Демо-путь

`pytest tests/test_skill_init.py tests/test_install.py -q` зелёный;
`init` на пустом каталоге создаёт ровно три файла (`AGENTS.md`,
`.gitignore`, `.agents/config.toml`) и не создаёт `docs/`; блок
`AGENTS.md` называет пути юнита без ссылок на несуществующие файлы.
Показываю лог прогона init, набор файлов после него и диффы носителей.

## Что делает

- `skills/init/SKILL.md`: шаг скелета `continue.md` удалён, шаги
  перенумерованы; владение сжато до трёх файлов и фразы «Три файла,
  ничего больше»; `description`, `whenToUse`, команда `git diff` и
  раздел отчёта не несут слов про файл; строка блока «Вход в работу»
  заменена на пути `docs/plans/<slug>.md` (поле `unit:`) и
  `tickets/<slug>/`.
- `AGENTS.md`: управляемый блок приведён к шаблону (паритет).
- `tests/test_skill_init.py`: константы скелета и пробы сняты; контракт
  владения — три файла; тест `test_init_owns_exactly_three_files`;
  проба `test_init_has_no_skeleton`; паритет блока сохранён.
- `tests/test_install.py`: `docs/ops/continue.md` убран из
  `COUNT_CARRIERS` и из проверки длины.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г5 | `tickets/continue-removal/01-evidence/pytest-init.txt` | `pytest tests/test_skill_init.py::test_init_owns_exactly_three_files` | `OWNED_FILES` — три файла, счётная фраза «Три файла, ничего больше», мутация краснит |
| К1.2 | Г5 | `tickets/continue-removal/01-evidence/init-probe.log` | `probe tickets/continue-removal/01-evidence/init-probe.log` | init на пустом каталоге создаёт три файла, `docs/` не создан, блок без ссылок на отсутствующие файлы |
| К1.3 | Г5 | `tickets/continue-removal/01-evidence/pytest-install.txt` | `pytest tests/test_install.py::test_bundle_count_is_derived_from_skills` | `COUNT_CARRIERS` без файла состояния, число бандлов выводится из `SKILLS` — зелёный |
| К1.4 | Г5 | `tickets/continue-removal/01-evidence/pytest-block.txt` | `pytest tests/test_skill_init.py::test_block_is_verbatim_and_has_one_marker_pair` | шаблон блока и боевой `AGENTS.md` совпадают, пара маркеров одна |
| К1.5 | Г5 | `tickets/continue-removal/01-evidence/pytest-skeleton.txt` | `pytest tests/test_skill_init.py::test_init_has_no_skeleton` | в скилле нет скелета и упоминания файла состояния; мутация возврата краснит |

Статус: влит 2026-12-01
