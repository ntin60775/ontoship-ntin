# Живая проба тикета 02 — слияние, шаг после слияния, откат

Временные git-репозитории в /tmp. Команды и вывод:

```sh
probe_root=/tmp/pmr02-probe.Qre0n1

## Сценарий 1 — зелёный шаг после слияния
$ git merge --ff-only t1  (слияние без принудительного merge-коммита)
$ git worktree list
/tmp/pmr02-probe.Qre0n1/green/project  448a41b [main]
/tmp/pmr02-probe.Qre0n1/green/t1wt     448a41b [t1]
$ git rev-parse main = 448a41b36d97b7cfd9e33d168d777c3f170202e5; base=28244359a4fef2e931772d93486017ab24977af4; tip=448a41b36d97b7cfd9e33d168d777c3f170202e5
$ ONTOSHIP_UNIT=post-merge-review ONTOSHIP_TICKET=02 ONTOSHIP_REVIEW_BASE=28244359a4fef2e931772d93486017ab24977af4 ONTOSHIP_REVIEW_TIP=448a41b36d97b7cfd9e33d168d777c3f170202e5 python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-02/skills/pack/run_gates.py /tmp/pmr02-probe.Qre0n1/green/project --stage post-merge
✓ гейт probe/post-step: exit 0
    post step cwd=/tmp/pmr02-probe.Qre0n1/green/project
✓ гейты паков: 1 пройдено
exit=0
$ записи Статус: влит и синхронизация после зелёного шага
main=fffc79e57f9c8f4de6d4fbf2b4c45b54801cc93a, статус-коммит=Статус: влит 2026-12-22
$ git worktree remove ../t1wt; git branch -d t1
Ветка t1 удалена (была 448a41b).
ветка t1 после сноса: 0 шт.; worktree t1wt: снесён

## Сценарий 2 — красный шаг после слияния и откат
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-02/skills/pack/run_gates.py /tmp/pmr02-probe.Qre0n1/red/project --stage post-merge  (гейт возвращает 3)
✗ гейт probe/post-step: ожидался exit 0, получен 3
    post step cwd=/tmp/pmr02-probe.Qre0n1/red/project
гейты паков: 1 из 1 красные
exit=1
$ защита перед сбросом и сброс к base
$ git rev-parse main
8e6982c2f15eac7c5d67ca2df66977a57a4cd97a
$ git merge-base --is-ancestor 4677f77c25582fba3b639608a791131b04b7dd4f main; echo exit=$?
exit=0
$ git status --porcelain
(пусто)
$ git reset --hard 4677f77c25582fba3b639608a791131b04b7dd4f
Указатель HEAD сейчас на коммите 4677f77 base
guard_exit=0
main после отката: 4677f77c25582fba3b639608a791131b04b7dd4f (base=4677f77c25582fba3b639608a791131b04b7dd4f)
ветка t1 жива: 1; worktree t1wt жив: да

## Сценарий 3 — защита от грязной целевой ветки
$ rollback_guard при грязном status
$ git rev-parse main
8e6982c2f15eac7c5d67ca2df66977a57a4cd97a
$ git merge-base --is-ancestor 4677f77c25582fba3b639608a791131b04b7dd4f main; echo exit=$?
exit=0
$ git status --porcelain
?? dirty.txt
ОСТАНОВ: грязная целевая ветка
guard_exit=1
main остался на 8e6982c2f15eac7c5d67ca2df66977a57a4cd97a: да

## Сценарий 4 — защита от чужого коммита
$ rollback_guard при сдвинутой main
$ git rev-parse main
a9bcdecdd3624fe089fab57abd9d808869afd4e5
$ git merge-base --is-ancestor 4677f77c25582fba3b639608a791131b04b7dd4f main; echo exit=$?
exit=0
$ git status --porcelain
(пусто)
ОСТАНОВ: последний коммит a9bcdecdd3624fe089fab57abd9d808869afd4e5 не равен результату слияния 8e6982c2f15eac7c5d67ca2df66977a57a4cd97a
guard_exit=1
чужой коммит на месте: чужой коммит

## Сценарий 5 — прерывание между слиянием и записью статуса
статус не записан; проверка следующего прохода:
$ git merge-base --is-ancestor 448a41b36d97b7cfd9e33d168d777c3f170202e5 main; echo exit=$?
exit=0
$ if git merge-base --is-ancestor 448a41b36d97b7cfd9e33d168d777c3f170202e5 main; then echo 'ОСТАНОВ: tip уже в main, статус не записан — вопрос оператору'; fi
ОСТАНОВ: tip уже в main, статус не записан — вопрос оператору
$ git merge t1  # не выполняется до ответа оператора

## Сценарий 6 — без объявления шага после слияния
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-02/skills/pack/run_gates.py /tmp/pmr02-probe.Qre0n1/nodecl/project --stage post-merge
гейтов фазы post-merge: 0
✓ гейты паков: 0 пройдено
exit=0
шаг после слияния не объявлен: пост-гейтов нет, фаза не исполняется

## Прежний порядок: фаза pre-merge
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-02/skills/pack/run_gates.py /tmp/pmr02-probe.Qre0n1/nodecl/project
✓ гейт probe/pre-ok: exit 0
    pre ok
✓ гейты паков: 1 пройдено
exit=0
```
