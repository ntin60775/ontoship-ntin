# К9.3 — локальный трекер ишью: источник, индекс, зеркало GitHub

Спека: [dry-contract.md](../../../docs/plans/dry-contract.md), Г9,
решения 11/12. Тикет: [09-local-autonomy.md](../09-local-autonomy.md).

## Контракт трекера

- Каталог `issues/` в корне, git-tracked markdown; индекс и контракт
  формата — [issues/README.md](../../../issues/README.md).
- Один ишью — файл `issues/NN-<slug>.md`; шапка `Статус:` (`open`/`closed`),
  `Метки:`, `Источник:`, `Проекция:` (URL платформы или `—`).
- Источник истины — локальный файл всегда; платформенный ишью —
  опциональная проекция при remote, не второй источник.
- Шаблон индекса пишет `init` (четвёртый файл владения, идемпотентно:
  существующий файл не трогает); живой индекс начинается с шаблона —
  паритет сторожит `tests/test_skill_init.py::test_issue_tracker_template_matches_the_live_index`.

## Индекс

`issues/README.md`, 12 строк индекса (8 зеркало + 4 заведены этим тикетом).
Проверка: `grep -c '^- \[' issues/README.md` → 12.

| NN | GitHub | статус | метки | заголовок |
|---|---|---|---|---|
| 01 | #1 | closed | — | gitmark: корпус линта берёт не-KB markdown — 19 ERR I4 и 119 WARN I5 в consumer-репозитории |
| 02 | #2 | closed | — | init: новые файлы без завершающего перевода строки (рецидив исполнения) |
| 03 | #3 | closed | — | Контракт акта deliver: from без прежней записи, followup на свежей поставке |
| 04 | #4 | closed | — | install.sh --copy --pack: копия пака несёт .git источника — ложный «copy differs» и вложенный репозиторий |
| 05 | #14 | closed | bug | init: шаблоны блока AGENTS.md и скелета continue.md ломают verify-md-wrap в DSH-проектах |
| 06 | #15 | closed | bug, documentation | continue.md разрастается в хронику: скелет init предписывает закрытые юниты, у файла нет владельца |
| 07 | #16 | closed | enhancement | Матрица ролей: перевести GLM-маршрут на glm-5.4 |
| 08 | #17 | open | enhancement | Человечная читаемость вопросов на подтверждение (ask-инструмент) |

Нумерация файлов — своя у трекера: `NN` — номер в трекере, новый ишью
берёт следующий свободный; платформенный номер живёт в шапке
(`Источник: GitHub #N`, `Проекция: <url>`) и на имя файла не влияет —
иначе импорт будущего GitHub #18 столкнулся бы с локальным 18.

Зеркало: 8 ишью, статусы и метки взяты из API один в один
(`gh api repos/ntin60775/ontoship-ntin/issues?state=all`), тела
перенесены дословно (снят дублирующий H1 и мета-префикс «Статус: открыто.»
в теле #17). Импорт писал файлы по платформенным номерам; затем они
переименованы в локальную нумерацию 01–08 по правилу трекера — шапка
сохранила `Источник: GitHub #N` и `Проекция: <url>`. Новые локальные
ишью на GitHub не создавались: проекция не запрашивалась.

**Уточнение по «#1–17».** Нумерация GitHub общая для ишью и pull request:
в диапазоне 1–17 ишью — восемь (#1, 2, 3, 4, 14, 15, 16, 17), остальные
девять (#5–13) — слитые PR. PR не ишью и в трекер не зеркалятся: их
история уже в git. Замер — вывод `gh api` (8 issues, 9 pull requests).

## Заведены этим тикетом (пробелы юнита)

| # | источник отчёта | что закрывает |
|---|---|---|
| 09 | 05/06-evidence/review-panel.md | 11 живых указателей на удалённый `docs/ops/continue.md` |
| 10 | 05-evidence/batch-a-diff.md | раскладка маршрутов `dsh-adaptation` против живого реестра |
| 11 | 06-evidence/extra-sections.md | 8 вне-канонических разделов в 5 спеках партии A |
| 12 | 07-evidence/carriers.md | датированная пометка `harnesses.md:226` |

Реестр зацепок юнита — [leads.md](../leads.md): только открытые ишью
ссылками, без пересказа.

## Вне KB-корпуса

`gitmark.scope.json`: `exclude_prefixes` = `["issues/", "tickets/"]`.
Живой прогон:

```
$ python3 skills/kb-search/gitmark.py index
✓ index: 66 файлов · 531 чанков · 155 ссылок → .gitmark/index.db
$ python3 skills/kb-search/gitmark.py lint --strict
scope: 371 файлов исключено по 2 префиксам
✓ чисто  (66 файлов · —)
```

Догфуд-тест `tests/test_scope.py::test_issues_excluded_from_corpus`:
`issues/` в префиксах, трекер непуст, в корпусе пакета нет ни одного пути
`issues/`; на базе красный (`'issues/' in ['tickets/']` — False).
Логи: [pytest-criteria.log](pytest-criteria.log),
[pytest-base-red.log](pytest-base-red.log).

## Команды

```sh
/tmp/mirror-issues/mirror /tmp/gh-issues-raw.json issues   # Go-импорт: файл + строка индекса
gh api "repos/ntin60775/ontoship-ntin/issues?state=all&per_page=100"
grep -c '^- \[' issues/README.md                            # 12
```
