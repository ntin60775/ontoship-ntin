# База-краснота якорей К7.1/К7.2 — воспроизведение

Дата: 2026-12-08. Прогон: [pytest-base-red.log](pytest-base-red.log).

```
$ git archive 8227c29 | tar -x -C /tmp/dry-contract-07-probe/base-tree
$ cp <срез>/tests/test_skill_critic.py /tmp/dry-contract-07-probe/base-tree/tests/
$ cd /tmp/dry-contract-07-probe/base-tree
$ python3 -m pytest tests/test_skill_critic.py::test_critic_reads_current_truth_no_addenda \
    tests/test_skill_critic.py::test_supersession_marks_preserved_and_distinguished -q
2 failed in 0.19s
```

Якоря — из среза, скилл — базовый (`8227c29`): оба красны, причина
названа в логе (старые формулировки приписок на месте, новых нет).