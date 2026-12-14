# Т01 — конфиг pytest и target-тест набора

Блокеры: нет (базовый коммит).
Статус: влит 14.12.2026.

Зачем: корневой прогон краснеет от живого worktree в `.agents/worktrees/`
(ишью 15), потому что `pytest.ini` перекрывает умолчания `norecursedirs`.
Тикет сужает набор до `tests/` и ставит сторож, который возврат дефекта
ловит тремя приманками сразу: worktree-дубль, скрытый каталог, каталоги
сборки.

## Демо-путь

Из корня чекаута `python3 -m pytest` собирает только `tests/` и зелёный,
даже когда в `.agents/worktrees/` живёт worktree: `1085 passed`,
`1085 tests collected`, все собранные пути под `tests/`. Конфиг, вернувший
сбор worktree, `node_modules`, `build`, `dist` или вендорных тестов, краснит
`tests/test_pytest_corpus.py`.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г1 | `tickets/pytest-corpus/01-evidence/pytest-ini.diff` | `probe tickets/pytest-corpus/01-evidence/pytest-ini.diff` | diff несёт `testpaths = tests` и целевую строку `norecursedirs = *.egg .* _darcs {arch} CVS node_modules venv build dist vendor` литералом; комментарий называет правило набора и причину вендора вне его, отсылки к будущей работе нет |
| К1.2 | Г1 | `tickets/pytest-corpus/01-evidence/root-run.log` | `probe tickets/pytest-corpus/01-evidence/root-run.log` | прогон из корня чекаута `1085 passed`; `--collect-only -q` даёт строку с `1085 tests collected`, и все собранные пути под `tests/`; живой worktree здесь не заводится — его проверяет Т02 на копии |
| К1.3 | Г2 | `tickets/pytest-corpus/01-evidence/target-red-green.log` | `pytest tests/test_pytest_corpus.py::test_collection_scope_holds_for_both_forms` | тест зелёный после правки; на базовом коммите красный (`import file mismatch` без аргументов, собранные `.agents` и `node_modules` с явным `.`) — оба прогона в логе; модуль несёт маркеры `target:` и `spec:`, охранник `test_traceability.py` на нём зелёный |
| К1.4 | Г2 | `tickets/pytest-corpus/01-evidence/target-mutations.log` | `probe tickets/pytest-corpus/01-evidence/target-mutations.log` | каждая из семи мутаций конфига краснит тест со свидетелем, что именно разошлось: снятый `testpaths` (лишний `decoy`), снятый `.*`, снятый `node_modules`, снятый `vendor`, снятый `build`, снятый `dist`, снятый `venv`; контроль с целевым конфигом — `1 passed` |

## Разбор расхождений

- Тест гоняет pytest из `sys.executable` и копирует настоящий `pytest.ini`,
  а не переписывает конфиг инлайном: иначе он доказывал бы копию, а не
  файл проекта.
- Ожидаемые множества собранных тестов сверяются как множество, порядок не
  проверяется: порядок обхода ФС не контракт.
