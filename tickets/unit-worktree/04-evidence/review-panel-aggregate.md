# Панель ревью тикета 04 — агрегат одного прогона

Панель: reviewer-spec → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-tests → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-code → minimax-high (minimax-deepseek/DeepSeek-Flash), high; reviewer-kb → minimax-high (minimax-deepseek/DeepSeek-Flash), high.

Дедуплицированный агрегат (без рассрочки; ролей паков нет — паки не установлены; эхо входа в вердиктах ролей не использовано):

- P1 tests/test_upgrade_unit_worktree.py:291 — точная проверка `mode == 0o755` на рабочей копии падает при `umask 0077` свежего клона (reviewer-spec)
- P2 tests/test_upgrade_unit_worktree.py:202 — проверка `mode & 0o111 == 0o111` падает при `umask 0077` свежего клона (reviewer-spec)
- P2 upgrade/packages/unit-worktree/apply.sh:37 — `END { exit(...) }` в awk перекрывает код ошибки чтения: нечитаемый файл выглядит как отсутствие открытого юнита и даёт код 0 (reviewer-code)
- P2 tests/test_upgrade_unit_worktree.py:390 — версия считается от максимума живых тегов и запрещает тег `v7.0.0`: после выпуска тега на `main` тест ждёт `v8.0.0` и падает (строки 390 и 398; слитые находки) (reviewer-code, reviewer-tests)
- P2 tests/test_upgrade_unit_worktree.py:420 — поиск коммита записи через `git log -1 -- upgrade/ledger.yaml` берёт следующую запись реестра будущего релиза и ломает проверку этого тикета (reviewer-code)
- P2 upgrade/ledger.yaml:77 — в `reason` записи для потребителя указан внутренний номер «тикет 04» — убрать номер тикета продюсера, оставив понятную потребителю формулировку (reviewer-kb)
- P3 tests/test_upgrade_unit_worktree.py:105 — разбор YAML дублирует парсер из тестового модуля реестра (`_parse_flat` против `yaml.safe_load` соседних тестов) (reviewer-code)
- P3 upgrade/packages/unit-worktree/apply.sh:27 — файл без frontmatter, но с горизонтальной чертой `---` в теле, разбирается awk как frontmatter (reviewer-code)
- P3 upgrade/engine/drycontract_test.go:531 — разбор frontmatter в новом помощнике дублирует соседний помощник (reviewer-code)
