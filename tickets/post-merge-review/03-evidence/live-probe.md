# Живая проба тикета 03 — ссылки обзора, чистка, прежний порядок

Временный git-репозиторий и пустой удалённый репозиторий в /tmp. Команды и вывод:

```sh
probe_root=/tmp/pmr03-probe.9MKUHs

## Ссылки обзора base и tip (локальные)
$ git rev-parse main = 19a5fc3e08c2ee14187da07b2acf3cc8834d2ccb; git rev-parse t1 = f673ad059f7d78e1d1ee2e165401f0937dfc8592
$ git update-ref refs/ontoship/review/unit-03/ticket-03/base 19a5fc3e08c2ee14187da07b2acf3cc8834d2ccb
$ git update-ref refs/ontoship/review/unit-03/ticket-03/tip f673ad059f7d78e1d1ee2e165401f0937dfc8592
$ git for-each-ref --format='%(refname) %(objectname)' refs/ontoship/review/
refs/ontoship/review/unit-03/ticket-03/base 19a5fc3e08c2ee14187da07b2acf3cc8834d2ccb
refs/ontoship/review/unit-03/ticket-03/tip f673ad059f7d78e1d1ee2e165401f0937dfc8592

## Ссылки не уходят в удалённый репозиторий
$ git push -q origin main; git push -q origin t1
$ git ls-remote origin | grep refs/ontoship || echo 'в origin ссылок обзора нет'
в origin ссылок обзора нет

## Дифф по ссылкам после сноса worktree и ветки
$ git worktree remove ../t1wt; git branch -D t1
Ветка t1 удалена (была f673ad0).
$ git branch --list t1; git worktree list
ветка t1: 0 шт.
/tmp/pmr03-probe.9MKUHs/project  19a5fc3 [main]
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
удалено ссылок: 2
$ git for-each-ref --format='%(refname)' refs/ontoship/review/unit-03/  # повторно
повторно найдено: 0
очистка идемпотентна: повторный проход удаляет 0 ссылок

## Прежний порядок без объявления шага после слияния
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-03/skills/pack/validate_pack.py /tmp/pmr03-probe.9MKUHs/project/.agents/packs/probe
✓ пак probe (team, 1.0.0) валиден
exit=0
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-03/skills/pack/run_gates.py /tmp/pmr03-probe.9MKUHs/project  # фаза pre-merge по умолчанию
✓ гейт probe/pre-ok: exit 0
    pre ok
✓ гейты паков: 1 пройдено
exit=0
$ python3 /home/prog7/home/dev/contrib/forks/ontoship-ntin/.agents/worktrees/post-merge-review-03/skills/pack/run_gates.py /tmp/pmr03-probe.9MKUHs/project --stage post-merge  # шаг не объявлен
гейтов фазы post-merge: 0
✓ гейты паков: 0 пройдено
exit=0
```
