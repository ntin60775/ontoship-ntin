# К4.1 — сводная живая проба юнита post-merge-review

Временные git-репозитории в /tmp. Команды и вывод:

```sh
probe_root=/tmp/pmr04-probe.PUIkr7
## Сценарий 1 — зелёный шаг, ссылки обзора, чистка, прежний порядок
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-04/skills/pack/validate_pack.py /tmp/pmr04-probe.PUIkr7/green/project/.agents/packs/probe
✓ пак probe (team, 1.0.0) валиден
exit=0
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-04/skills/pack/run_gates.py /tmp/pmr04-probe.PUIkr7/green/project  # фаза pre-merge до слияния
✓ гейт probe/pre-ok: exit 0
    pre ok
✓ гейты паков: 1 пройдено
exit=0
$ git rev-parse main=bf8b6ab336c99a2b932527ea4e5e0ffc5db5035e; base=47af3fca6e4aa3b92cce4ff47cb32b40f370658f; tip=bf8b6ab336c99a2b932527ea4e5e0ffc5db5035e
$ git worktree list
/tmp/pmr04-probe.PUIkr7/green/project  bf8b6ab [main]
/tmp/pmr04-probe.PUIkr7/green/t1wt     bf8b6ab [t1]
$ git update-ref refs/ontoship/review/unit-04/ticket-04/base 47af3fca6e4aa3b92cce4ff47cb32b40f370658f
$ git update-ref refs/ontoship/review/unit-04/ticket-04/tip bf8b6ab336c99a2b932527ea4e5e0ffc5db5035e
$ git for-each-ref --format='%(refname) %(objectname)' refs/ontoship/review/
refs/ontoship/review/unit-04/ticket-04/base 47af3fca6e4aa3b92cce4ff47cb32b40f370658f
refs/ontoship/review/unit-04/ticket-04/tip bf8b6ab336c99a2b932527ea4e5e0ffc5db5035e
$ git ls-remote origin | grep refs/ontoship || echo 'в origin ссылок обзора нет'
в origin ссылок обзора нет
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-04/skills/pack/run_gates.py /tmp/pmr04-probe.PUIkr7/green/project --stage post-merge  # зелёный шаг после слияния
✓ гейт probe/post-step: exit 0
    post step cwd=/tmp/pmr04-probe.PUIkr7/green/project
✓ гейты паков: 1 пройдено
exit=0
$ echo 'Статус: влит 2026-12-23' >> ticket-status.txt; git add; git commit
$ git worktree remove ../t1wt; git branch -D t1
Ветка t1 удалена (была bf8b6ab).
$ git diff --stat refs/ontoship/review/unit-04/ticket-04/base..refs/ontoship/review/unit-04/ticket-04/tip
 file.txt | 1 +
 1 file changed, 1 insertion(+)
$ echo 'unit: done' >> spec.md; git for-each-ref --format='%(refname)' refs/ontoship/review/unit-04/
refs/ontoship/review/unit-04/ticket-04/base
refs/ontoship/review/unit-04/ticket-04/tip
найдено ссылок: 2
$ git update-ref -d refs/ontoship/review/unit-04/ticket-04/base
$ git update-ref -d refs/ontoship/review/unit-04/ticket-04/tip
удалено ссылок: 2
повторно найдено: 0 — очистка идемпотентна

## Сценарий 2 — красный шаг, откат и защита
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-04/skills/pack/run_gates.py /tmp/pmr04-probe.PUIkr7/red/project --stage post-merge  # гейт возвращает 3
✗ гейт probe/post-step: ожидался exit 0, получен 3
    post step cwd=/tmp/pmr04-probe.PUIkr7/red/project
гейты паков: 1 из 1 красные
exit=1
$ защита перед сбросом и сброс к base
$ git rev-parse main
baa99d7d7d8a1982d735ffd97af820e720927fe5
$ git merge-base --is-ancestor 069be20377a1a96f6888611b185acf2eae78c664 main; echo exit=$?
exit=0
$ git status --porcelain
(пусто)
$ git reset --hard 069be20377a1a96f6888611b185acf2eae78c664
Указатель HEAD сейчас на коммите 069be20 base
guard_exit=0
ветка t1 жива: 1; worktree t1wt жив: да
$ rollback_guard при грязном status
$ git rev-parse main
baa99d7d7d8a1982d735ffd97af820e720927fe5
$ git merge-base --is-ancestor 069be20377a1a96f6888611b185acf2eae78c664 main; echo exit=$?
exit=0
$ git status --porcelain
?? dirty.txt
ОСТАНОВ: грязная целевая ветка
guard_exit=1
main остался на baa99d7d7d8a1982d735ffd97af820e720927fe5: да
$ rollback_guard при сдвинутой main
$ git rev-parse main
e07b485918ea47029bec230a69e815562295a777
$ git merge-base --is-ancestor 069be20377a1a96f6888611b185acf2eae78c664 main; echo exit=$?
exit=0
$ git status --porcelain
(пусто)
ОСТАНОВ: последний коммит e07b485918ea47029bec230a69e815562295a777 не равен результату слияния baa99d7d7d8a1982d735ffd97af820e720927fe5
guard_exit=1
чужой коммит на месте: чужой коммит
статус не записан; проверка следующего прохода:
$ git merge-base --is-ancestor bf8b6ab336c99a2b932527ea4e5e0ffc5db5035e main; echo exit=$?
exit=0
$ if git merge-base --is-ancestor bf8b6ab336c99a2b932527ea4e5e0ffc5db5035e main; then echo 'ОСТАНОВ: tip уже в main, статус не записан — вопрос оператору'; fi
ОСТАНОВ: tip уже в main, статус не записан — вопрос оператору

## Сценарий 3 — прежний порядок без объявления шага после слияния
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-04/skills/pack/validate_pack.py /tmp/pmr04-probe.PUIkr7/nodecl/project/.agents/packs/probe
✓ пак probe (team, 1.0.0) валиден
exit=0
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-04/skills/pack/run_gates.py /tmp/pmr04-probe.PUIkr7/nodecl/project  # pre-merge
✓ гейт probe/pre-ok: exit 0
    pre ok
✓ гейты паков: 1 пройдено
exit=0
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-04/skills/pack/run_gates.py /tmp/pmr04-probe.PUIkr7/nodecl/project --stage post-merge  # шаг не объявлен
гейтов фазы post-merge: 0
✓ гейты паков: 0 пройдено
exit=0

## Названный пробел
Поведение агента (вопрос ревью, режим «весь юнит», порядок слов) проверяют контрактные тесты; проба его не моделирует.
```

## Названные пробелы

- Проба проверяет git-механику и исполнитель гейтов; поведение агента
  (вопрос ревью, режим «весь юнит», порядок слов) проверяют контрактные
  тесты.
- Тег и push выпуска v3.5.0 — отдельные шаги оператора по регламенту
  версий; гейт выпуска записан в release-gate.log.
