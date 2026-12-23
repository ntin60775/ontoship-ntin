# К4.1 — сводная живая проба юнита post-merge-review

Временные git-репозитории в /tmp. Команды и вывод:

```sh
probe_root=/tmp/pmr04-probe.OTsjer
## Сценарий 1 — зелёный шаг, ссылки обзора, чистка, прежний порядок
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-04/skills/pack/validate_pack.py /tmp/pmr04-probe.OTsjer/green/project/.agents/packs/probe
✓ пак probe (team, 1.0.0) валиден
exit=0
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-04/skills/pack/run_gates.py /tmp/pmr04-probe.OTsjer/green/project  # фаза pre-merge до слияния
✓ гейт probe/pre-ok: exit 0
    pre ok
✓ гейты паков: 1 пройдено
exit=0
$ git rev-parse main=0ee033b8bdf7353a65e25ab7de96aa5786de14b2; base=5bd8948971d88f906d1e7663a0faa16b5d8ff769; tip=0ee033b8bdf7353a65e25ab7de96aa5786de14b2
$ git worktree list
/tmp/pmr04-probe.OTsjer/green/project  0ee033b [main]
/tmp/pmr04-probe.OTsjer/green/t1wt     0ee033b [t1]
$ git update-ref refs/ontoship/review/unit-04/ticket-04/base 5bd8948971d88f906d1e7663a0faa16b5d8ff769
$ git update-ref refs/ontoship/review/unit-04/ticket-04/tip 0ee033b8bdf7353a65e25ab7de96aa5786de14b2
$ git for-each-ref --format='%(refname) %(objectname)' refs/ontoship/review/
refs/ontoship/review/unit-04/ticket-04/base 5bd8948971d88f906d1e7663a0faa16b5d8ff769
refs/ontoship/review/unit-04/ticket-04/tip 0ee033b8bdf7353a65e25ab7de96aa5786de14b2
$ git ls-remote origin | grep refs/ontoship || echo 'в origin ссылок обзора нет'
в origin ссылок обзора нет
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-04/skills/pack/run_gates.py /tmp/pmr04-probe.OTsjer/green/project --stage post-merge  # зелёный шаг после слияния
✓ гейт probe/post-step: exit 0
    post step cwd=/tmp/pmr04-probe.OTsjer/green/project
✓ гейты паков: 1 пройдено
exit=0
$ echo 'Статус: влит 2026-12-23' >> ticket-status.txt; git add; git commit
$ git worktree remove ../t1wt; git branch -D t1
Ветка t1 удалена (была 0ee033b).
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
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-04/skills/pack/run_gates.py /tmp/pmr04-probe.OTsjer/red/project --stage post-merge  # гейт возвращает 3
✗ гейт probe/post-step: ожидался exit 0, получен 3
    post step cwd=/tmp/pmr04-probe.OTsjer/red/project
гейты паков: 1 из 1 красные
exit=1
$ защита перед сбросом и сброс к base
$ git rev-parse main
96e78a241360866bdf7042a79e5692724d485122
$ git merge-base --is-ancestor 558a36103c8e2b9693b71e48c26a9a6c037293fe main; echo exit=$?
exit=0
$ git status --porcelain
(пусто)
$ git reset --hard 558a36103c8e2b9693b71e48c26a9a6c037293fe
Указатель HEAD сейчас на коммите 558a361 base
guard_exit=0
ветка t1 жива: 1; worktree t1wt жив: да
$ rollback_guard при грязном status
$ git rev-parse main
96e78a241360866bdf7042a79e5692724d485122
$ git merge-base --is-ancestor 558a36103c8e2b9693b71e48c26a9a6c037293fe main; echo exit=$?
exit=0
$ git status --porcelain
?? dirty.txt
ОСТАНОВ: грязная целевая ветка
guard_exit=1
main остался на 96e78a241360866bdf7042a79e5692724d485122: да
$ rollback_guard при сдвинутой main
$ git rev-parse main
ef0b2510b17efe240b2438a398b8f0acf2ac80b3
$ git merge-base --is-ancestor 558a36103c8e2b9693b71e48c26a9a6c037293fe main; echo exit=$?
exit=0
$ git status --porcelain
(пусто)
ОСТАНОВ: последний коммит ef0b2510b17efe240b2438a398b8f0acf2ac80b3 не равен результату слияния 96e78a241360866bdf7042a79e5692724d485122
guard_exit=1
чужой коммит на месте: чужой коммит
статус не записан; проверка следующего прохода:
$ git merge-base --is-ancestor 0ded3524c7e39d64fd784553c7547894fd129036 main; echo exit=$?
exit=0
$ if git merge-base --is-ancestor 0ded3524c7e39d64fd784553c7547894fd129036 main; then echo 'ОСТАНОВ: tip уже в main, статус не записан — вопрос оператору'; fi
ОСТАНОВ: tip уже в main, статус не записан — вопрос оператору

## Сценарий 3 — прежний порядок без объявления шага после слияния
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-04/skills/pack/validate_pack.py /tmp/pmr04-probe.OTsjer/nodecl/project/.agents/packs/probe
✓ пак probe (team, 1.0.0) валиден
exit=0
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-04/skills/pack/run_gates.py /tmp/pmr04-probe.OTsjer/nodecl/project  # pre-merge
✓ гейт probe/pre-ok: exit 0
    pre ok
✓ гейты паков: 1 пройдено
exit=0
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-04/skills/pack/run_gates.py /tmp/pmr04-probe.OTsjer/nodecl/project --stage post-merge  # шаг не объявлен
гейтов фазы post-merge: 0
✓ гейты паков: 0 пройдено
exit=0
```

## Названные пробелы

- Проба проверяет git-механику и исполнитель гейтов; поведение агента
  (вопрос ревью, режим «весь юнит», порядок слов) проверяют контрактные
  тесты.
- Тег v3.5.0 ставится на tip main после слияния тикета; гейт выпуска
  записан в release-gate.log после тега.
