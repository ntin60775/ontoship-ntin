# Живая проба тикета 02 — слияние, шаг после слияния, откат

Временные git-репозитории в /tmp. Команды и вывод:

```sh
probe_root=/tmp/pmr02-probe.KsWxoT

## Сценарий 1 — зелёный шаг после слияния
$ git merge --ff-only t1  (слияние без принудительного merge-коммита)
$ git worktree list
/tmp/pmr02-probe.KsWxoT/green/project  c164afb [main]
/tmp/pmr02-probe.KsWxoT/green/t1wt     c164afb [t1]
$ git rev-parse main = c164afbf27c6ba80c386ec66dad66921388d909b; base=542399b2a4fab1346b6e78561f851cb29189a3d5; tip=c164afbf27c6ba80c386ec66dad66921388d909b
$ ONTOSHIP_UNIT=post-merge-review ONTOSHIP_TICKET=02 ONTOSHIP_REVIEW_BASE=542399b2a4fab1346b6e78561f851cb29189a3d5 ONTOSHIP_REVIEW_TIP=c164afbf27c6ba80c386ec66dad66921388d909b python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-02/skills/pack/run_gates.py /tmp/pmr02-probe.KsWxoT/green/project --stage post-merge
✓ гейт probe/post-step: exit 0
    post step cwd=/tmp/pmr02-probe.KsWxoT/green/project
✓ гейты паков: 1 пройдено
exit=0
$ записи Статус: влит и синхронизация после зелёного шага
main=c9adfb2aa4f4963c2c733ada4822acbc6265d534, статус-коммит=Статус: влит 2026-12-22
$ git worktree remove ../t1wt; git branch -d t1
Ветка t1 удалена (была c164afb).
ветка t1 после сноса: 0 шт.; worktree t1wt: снесён

## Сценарий 2 — красный шаг после слияния и откат
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-02/skills/pack/run_gates.py /tmp/pmr02-probe.KsWxoT/red/project --stage post-merge  (гейт возвращает 3)
✗ гейт probe/post-step: ожидался exit 0, получен 3
    post step cwd=/tmp/pmr02-probe.KsWxoT/red/project
гейты паков: 1 из 1 красные
exit=1
$ защита перед сбросом и сброс к base
последний коммит=ticket; base предок (0=да)=0; status пуст=да
ОТКАТ: main сброшен к 2ec048ccae4d765fa33bc589eb74a7ae002ead5d
guard_exit=0
main после отката: 2ec048ccae4d765fa33bc589eb74a7ae002ead5d (base=2ec048ccae4d765fa33bc589eb74a7ae002ead5d)
ветка t1 жива: 1; worktree t1wt жив: да

## Сценарий 3 — защита от грязной целевой ветки
$ rollback_guard при грязном status
последний коммит=ticket; base предок (0=да)=0; status пуст=нет
ОСТАНОВ: грязная целевая ветка
guard_exit=1
main остался на 38ff71ffb8eda6d6558a6d9756c030613d092f66: да

## Сценарий 4 — защита от чужого коммита
$ rollback_guard при сдвинутой main
последний коммит=чужой коммит; base предок (0=да)=0; status пуст=да
ОСТАНОВ: последний коммит не совпадает с результатом слияния
guard_exit=1
чужой коммит на месте: чужой коммит

## Сценарий 5 — прерывание между слиянием и записью статуса
статус не записан; проверка следующего прохода:
tip предок main (0=да): 0
следующий проход останавливается с вопросом, без повторного слияния: git merge запрещён до ответа оператора

## Сценарий 6 — без объявления шага после слияния
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-02/skills/pack/run_gates.py /tmp/pmr02-probe.KsWxoT/nodecl/project --stage post-merge
гейтов фазы post-merge: 0
✓ гейты паков: 0 пройдено
exit=0
шаг после слияния не объявлен: пост-гейтов нет, фаза не исполняется

## Прежний порядок: фаза pre-merge
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-02/skills/pack/run_gates.py /tmp/pmr02-probe.KsWxoT/nodecl/project
✓ гейт probe/pre-ok: exit 0
    pre ok
✓ гейты паков: 1 пройдено
exit=0
```
