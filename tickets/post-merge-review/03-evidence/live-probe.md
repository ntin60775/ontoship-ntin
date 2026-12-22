# Живая проба тикета 03 — ссылки обзора, чистка, прежний порядок

Временный git-репозиторий и пустой удалённый репозиторий в /tmp. Команды и вывод:

```sh
probe_root=/tmp/pmr03-probe.LGmOic

## Ссылки обзора base и tip (локальные)
$ git rev-parse main = c12a58903bdbba6f287d1307d5398d9744a0c5a3; git rev-parse t1 = 1a6088d30233fe4efb1b8f57eb637e3c2445c609
$ git update-ref refs/ontoship/review/unit-03/ticket-03/base c12a58903bdbba6f287d1307d5398d9744a0c5a3
$ git update-ref refs/ontoship/review/unit-03/ticket-03/tip 1a6088d30233fe4efb1b8f57eb637e3c2445c609
$ git for-each-ref --format='%(refname) %(objectname)' refs/ontoship/review/
refs/ontoship/review/unit-03/ticket-03/base c12a58903bdbba6f287d1307d5398d9744a0c5a3
refs/ontoship/review/unit-03/ticket-03/tip 1a6088d30233fe4efb1b8f57eb637e3c2445c609

## Ссылки не уходят в удалённый репозиторий
$ git push -q origin main; git push -q origin t1
$ git ls-remote origin | grep refs/ontoship || echo 'в origin ссылок обзора нет'
в origin ссылок обзора нет

## Дифф по ссылкам после сноса worktree и ветки
$ git worktree remove ../t1wt; git branch -D t1
Ветка t1 удалена (была 1a6088d).
$ git branch --list t1; git worktree list
ветка t1: 0 шт.
/tmp/pmr03-probe.LGmOic/project  c12a589 [main]
$ git diff --stat refs/ontoship/review/unit-03/ticket-03/base..refs/ontoship/review/unit-03/ticket-03/tip
 file.txt | 1 +
 1 file changed, 1 insertion(+)
$ git diff --name-only refs/ontoship/review/unit-03/ticket-03/base..refs/ontoship/review/unit-03/ticket-03/tip
file.txt

## Чистка после записи unit: done
$ echo 'unit: done' >> spec.md  # основной сессии перед чисткой
$ git for-each-ref --format='%(refname)' refs/ontoship/review/unit-03/
refs/ontoship/review/unit-03/ticket-03/base
refs/ontoship/review/unit-03/ticket-03/tip
найдено ссылок: 2
$ git update-ref -d refs/ontoship/review/unit-03/ticket-03/base
$ git update-ref -d refs/ontoship/review/unit-03/ticket-03/tip
удалено ссылок: 2
$ git for-each-ref --format='%(refname)' refs/ontoship/review/unit-03/  # повторно
повторно найдено: 0
очистка идемпотентна: повторный проход удаляет 0 ссылок

## Прежний порядок без объявления шага после слияния
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-03/skills/pack/validate_pack.py /tmp/pmr03-probe.LGmOic/project/.agents/packs/probe
✓ пак probe (team, 1.0.0) валиден
exit=0
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-03/skills/pack/run_gates.py /tmp/pmr03-probe.LGmOic/project  # фаза pre-merge по умолчанию
✓ гейт probe/pre-ok: exit 0
    pre ok
✓ гейты паков: 1 пройдено
exit=0
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-03/skills/pack/run_gates.py /tmp/pmr03-probe.LGmOic/project --stage post-merge  # шаг не объявлен
гейтов фазы post-merge: 0
✓ гейты паков: 0 пройдено
exit=0
```
