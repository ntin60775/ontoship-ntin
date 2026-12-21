# К5.4 — тег MINOR v3.4.0, ишью 37 и потребители

## Тег на tip main
$ git cat-file -t v3.4.0
tag
$ git rev-parse v3.4.0
41aa441bb4e994e6d3f6ff1346bda185039a42e8
$ git rev-parse v3.4.0^{commit}
902366afebadc905e162d0b753e2cdf26399e600
$ git rev-parse main
902366afebadc905e162d0b753e2cdf26399e600
$ git ls-remote origin refs/heads/main refs/tags/v3.4.0
902366afebadc905e162d0b753e2cdf26399e600	refs/heads/main
41aa441bb4e994e6d3f6ff1346bda185039a42e8	refs/tags/v3.4.0

Тег аннотированный, локальный и удалённый SHA совпадают. Тег стоит на
коммите 902366a; следующий docs-коммит идёт после тега и тег не двигает.

Выпуск прошёл по регламенту версий: коммит записи → локальный тег →
`upgrade verify --release` → push. Вывод гейта — в `release.log`.
Проба с чистого клона тега — `tag-probe.log`: `install.sh --check: ok`,
1203 теста, KB-линт чист.

Push:
$ git push origin main
71d24ac..902366a  main -> main
$ git push origin v3.4.0
 * [new tag]         v3.4.0 -> v3.4.0

## Ишью 37: список потребителей и followups
$ git log -1 --format="%h %s" -- issues/37-utr-consumer-rule-migration.md
f22e09f fix(utr-adoption): тикет 05 — находки панели: якоря формы и запись выпуска
$ grep -n "^Активные\|^Запланированные\|^Снятые\|^### Followups" issues/37-utr-consumer-rule-migration.md
48:Активные, ядро установлено (14):
64:Запланированные, ядро не поставлено (28):
67:Снятые (2), не трогать:
70:### Followups
$ python3 -c "..."  # счёт имён в списке
имён в списке активных: 14
записей planned в списке: 28

## Реестр потребителей: followups
$ python3 .agents/skills/consumer-registry/scripts/registry_check.py .agents/registry.local.json
OK: .agents/registry.local.json (consumer-registry/1)
$ python3 -c "..."  # состояние и followups
состояния: {'active': 14, 'planned': 28, 'removed': 2}
followups utr-adoption: 14

Followups добавлены в последние акты 14 активных потребителей. Реестр
вне git; состояния и версии потребителей не менялись. Массовой
миграции нет: коммиты тикета меняют только файлы продюсера.

## Файлы выпуска
$ git diff --name-only 71d24ac..v3.4.0
issues/37-utr-consumer-rule-migration.md
tests/test_operator_text_rule.py
tests/test_skill_init.py
tests/test_utr_release.py
tickets/utr-adoption/00-obligations.md
tickets/utr-adoption/05-evidence/contour.log
tickets/utr-adoption/05-evidence/gates.log
tickets/utr-adoption/05-evidence/release.log
tickets/utr-adoption/05-release-consumers.md
upgrade/ledger.yaml
