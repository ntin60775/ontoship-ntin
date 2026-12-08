# order — Г2 влит строго после вычистки 05/06

Дата: 2026-12-08. Тикет: [07-revision-mechanism.md](../07-revision-mechanism.md),
критерий К7.4. Спека: [dry-contract.md](../../../docs/plans/dry-contract.md),
«Ограничения»: «Г7 (вычистка корпуса) до Г2 (упразднение чтения приписок) —
Г2 последний механизм-тикет репо (строго после вычистки)».

## База среза — после 05 и 06

```
$ git log --merges --oneline 8227c29
672fe31 merge: тикет 06 dry-contract — вычистка партии B и общий нулевой скан хроники
4c5a57b merge: тикет 05 dry-contract — assertion-diff и вычистка партии A
20d98a2 merge: тикет 04 dry-contract — контракт входа по ролям ...
```

```
$ git merge-base --is-ancestor 4c5a57b 8227c29; echo $?
0
$ git merge-base --is-ancestor 672fe31 8227c29; echo $?
0
```

Базовый коммит среза `8227c29` — потомок обоих merge-коммитов: ветка
`dry-contract-07` заведена от него (`enter_worktree` с `from 8227c29`).
Значит, работа Г2 начата строго после того, как 05 и 06 влиты в `main`.
## Merge 07

```
$ git log --merges --oneline -3
f14a627 merge: тикет 07 dry-contract — критик читает текущую правду, приписки упразднены
672fe31 merge: тикет 06 dry-contract — вычистка партии B и общий нулевой скан хроники
4c5a57b merge: тикет 05 dry-contract — assertion-diff и вычистка партии A
```

```
$ git merge-base --is-ancestor 672fe31 f14a627; echo $?
0
$ git merge-base --is-ancestor 4c5a57b f14a627; echo $?
0
```

Merge 07 (`f14a627`) — потомок merge 05 и 06: Г2 влит строго после
вычистки корпуса.
