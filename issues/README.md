# Ишью — локальный трекер

Ишью — отдельный запрос на улучшение или дефект вне среза юнита. Источник
истины — этот каталог: markdown под git. Платформенные ишью (GitHub,
GitLab, Bitbucket) — опциональная проекция при наличии remote, не второй
источник; ветки «если remote иначе» нет.

## Файл

Один ишью — один файл `issues/NN-<slug>.md`: `NN` — номер в трекере,
`<slug>` — короткое имя через дефис. Ишью, импортированный с платформы,
сохраняет её номер; новый берёт следующий свободный. Шапка после
заголовка:

- `Статус:` — `open` или `closed`;
- `Метки:` — через запятую; нет меток — `—`;
- `Источник:` — отчёт, тикет, сессия или `GitHub #N`;
- `Проекция:` — URL платформенного ишью; нет проекции — `—`.

Тело — что не так и что сделать; ссылка на доказательство вместо
пересказа.

## Индекс

Одна строка на файл: `- [NN — заголовок](NN-slug.md) — open; метки: bug`.
Новый ишью добавляет строку; закрытие меняет статус в файле и в строке.

## Ишью

- [01 — gitmark: корпус линта берёт не-KB markdown — 19 ERR I4 и 119 WARN I5 в consumer-репозитории](01-gitmark-corpus-non-kb-markdown.md) — closed; метки: —
- [02 — init: новые файлы без завершающего перевода строки (рецидив исполнения)](02-init-new-file-trailing-newline.md) — closed; метки: —
- [03 — Контракт акта deliver: from без прежней записи, followup на свежей поставке](03-deliver-act-contract.md) — closed; метки: —
- [04 — install.sh --copy --pack: копия пака несёт .git источника — ложный «copy differs» и вложенный репозиторий](04-pack-copy-nested-git.md) — closed; метки: —
- [14 — init: шаблоны блока AGENTS.md и скелета continue.md ломают verify-md-wrap в DSH-проектах](14-init-block-wrap-md-wrap.md) — closed; метки: bug
- [15 — continue.md разрастается в хронику: скелет init предписывает закрытые юниты, у файла нет владельца](15-continue-runbook-chronicle.md) — closed; метки: bug, documentation
- [16 — Матрица ролей: перевести GLM-маршрут на glm-5.4](16-role-matrix-glm-5-4.md) — closed; метки: enhancement
- [17 — Человечная читаемость вопросов на подтверждение (ask-инструмент)](17-ask-question-readability.md) — open; метки: enhancement
- [18 — закрытые спеки зовут удалённый `docs/ops/continue.md`](18-dead-continue-md-pointers.md) — open; метки: documentation
- [19 — dsh-adaptation: «стандартная раскладка» маршрутов против живого реестра](19-role-layout-divergence.md) — open; метки: bug, documentation
- [20 — партия A: вне-канонические разделы остались секциями](20-batch-a-extra-sections.md) — open; метки: documentation
- [21 — harnesses.md: датированная пометка о ревизии legacy-архива](21-harnesses-dated-note.md) — open; метки: documentation