# Проекция «окружение» — сырой отчёт

- Маршрут: minimax-high (провайдер `minimax-deepseek`, модель `DeepSeek-Flash`, уровень `high`; запись в `~/.dsh/ontoship/routes.log` по session `3624bfbc-43a2-4247-bdfa-63f1f5f0bd6f`).
- Проекция: окружение.
- Статус: находок 5 (P1 — 1, P2 — 3, P3 — 1).

## 1. Закрытые спеки запрещают правку личного файла, а спека её планирует

- Проекция: вне объявленной проекции (расхождение с действующими закрытыми спеками).
- Приоритет: P1.
- Место: `docs/plans/utr-adoption.md:59-69` (Г2), `:126-131` (Г6), `:265` (решение 7); `docs/plans/operator-text.md:122,138,173-174,189`; `docs/plans/ask-question-readability.md:99,153,167,208`.
- Утверждение спеки: «В `~/.agents/AGENTS.md` добавлен раздел УТР»; закрытые спеки к перезаписи — только `orchestrator-role`, `deliver`, `ask-question-readability` (решение 6 об исключении сверки понимания) и `plan-gate-ask`.
- Утверждение корпуса: закрытая `operator-text` (`unit: done`, `status: active`) постановляет «Личный файл оператора не трогается; правило поставляется через `init`» и «Глобальный файл не трогается решением оператора»; её рамки прямо исключают личный файл. Закрытая `ask-question-readability` (`unit: done`, `status: active`) также несёт «Личный файл инструкций оператора не трогается» и решение 4 «личный файл не трогается».
- Доказательство: `operator-text` не назван ни в Г6, ни в решении 7, ни в списке переписываемых закрытых спек; у `ask-question-readability` Г6 называет только «решение 6», а ограничения с запретом правки личного файла не сняты. Строки спеки Г2 при этом прямо меняют `~/.agents/AGENTS.md`. Спеки закрыты (`unit: done`), пометок «Заменено.» на этих фрагментах нет.
- Что править: добавить `operator-text` и фрагменты `ask-question-readability` о личном файле в перечень переписываемых закрытых спек (решение 7, Г6, «Рамки») либо получить отдельное явное решение оператора на отмену решений 6/4 и отразить его в спеке; переписать закрытые спеки текущей правдой (удалить запрет, история в git). Пока конфликт не снят, Г2 противоречит двум действующим контрактам корпуса.

## 2. Личного клона upstream нет, источник и каталог клона не названы

- Проекция: окружение (пути, источник, версия).
- Приоритет: P2.
- Место: `docs/plans/utr-adoption.md:45-58` (Г1), `:54-55`, `:160`, `:185`.
- Утверждение спеки: «личный клон upstream в `~/home/dev/personal/` на том же коммите остаётся источником обновлений»; доказательство Г1 включает «`git rev-parse` клона».
- Доказательство: в `/home/prog7/home/dev/personal/` (21 каталог) нет репозитория `simplified-technical-russian*` и вообще ничего с `utr`/`simplified`; поиск `find /home/prog7 -maxdepth 10 -iname '*simplified-technical-russian*'` дал только ссылки на спеку, `.gitmark/index.db` и `docs-map.html`; в `~/.agents/skills` симлинка нет; `utr_lint.py` в домашнем каталоге отсутствует. Коммит `6994651c03178d02431fe7f692fdb3c94a5ba825` реально существует в GitHub-репозитории `loadkpi/simplified-technical-russian-skill` (GitHub tree API вернул его дерево), но локального клона нет. Спека не называет URL upstream и точный каталог клона, поэтому доказательство `git rev-parse` сегодня выполнить нечем.
- Что править: назвать upstream URL и точный путь личного клона; либо включить в рамки клонирование/получение коммита и создание клона, либо убрать зависимость доказательства от уже существующего клона. Записать в доказательство Г1 фактический путь клона и проверку SHA; при отсутствии сети/клона назвать это остановкой или пробелом, а не молчанием.

## 3. В закреплённом upstream нет `glossary.json`; формат и путь линтера не заданы

- Проекция: окружение (состав upstream-бандла, пути).
- Приоритет: P2.
- Место: `docs/plans/utr-adoption.md:45-58` (Г1), `:51-52`, `:56`, `:159-160`, `:261` (решение 3).
- Утверждение спеки: текст скилла не правится, при этом «глоссарий метода лежит в бандле скилла (`glossary.json`) и поставляется вместе с ним», «`utr_lint.py --lexicon` читает глоссарий».
- Доказательство: дерево upstream на коммите `6994651c03178d02431fe7f692fdb3c94a5ba825` (GitHub tree API: `https://api.github.com/repos/loadkpi/simplified-technical-russian-skill/git/trees/6994651c03178d02431fe7f692fdb3c94a5ba825?recursive=1`) содержит `SKILL.md`, `LICENSE`, `references/glossary.example.json`, `references/lexicon.md`, `scripts/utr_lint.py`, но файла `glossary.json` нет. `--lexicon` у линтера есть (проверено по `scripts/utr_lint.py` и README upstream), и он ожидает схему образца `references/glossary.example.json` (`terms`, `abbreviations`, `banned`, `allow`, `identifiers`). Значит, `glossary.json` — новый файл, которого в «закреплённой копии upstream» нет; его путь и схема в спеке не названы, как и путь запуска линтера.
- Что править: явно сказать, что `glossary.json` добавляется в бандл методом (а не приходит из upstream), назвать его точный путь и формат, совместимый с `--lexicon` (или указать путь к глоссарию вне закреплённой копии); уточнить, допустимо ли добавление файла при правиле «без правки текста»; назвать путь линтера `skills/simplified-technical-russian/scripts/utr_lint.py`. В доказательство добавить прогон `--lexicon` с этим файлом.

## 4. Состав установки стерегут машинные пины, которых нет в критериях

- Проекция: окружение (скрипты, пути, механические гейты).
- Приоритет: P2.
- Место: `docs/plans/utr-adoption.md:45-58` (Г1), `:98-121` (Г5), `:136-143` (Г7), `:158-173` (Рамки); `skills/README.md:49-53`; `scripts/install.sh:32`; `tests/test_install.py:44,130-165`; `tests/test_pack_channel.py:288-296`.
- Утверждение спеки: «`install.sh` ставит её потребителю», якоря обновляются в `tests/test_canon_sync.py`, `pytest` в Г5/Г7 зелёный.
- Доказательство: состав бандлов задан машинно в четырёх носителях: массив `readonly SKILLS=(...)` в `scripts/install.sh:32`, кортеж `SKILLS` в `tests/test_install.py:44`, паритетный тест `tests/test_install.py:130-165` сверяет установщик, кортеж и `skills/README.md`, а `tests/test_pack_channel.py:295` пинит точную строку `readonly SKILLS=...`. `skills/README.md:49-53` требует заводить новый скилл сразу в `scripts/install.sh`, строкой в README, кортежем в `tests/test_install.py` и пином в `tests/test_pack_channel.py`. В критериях Г1/Г5 эти два тестовых носителя не названы; установка `install.sh` в temp-проект без них паритет не проверяет и полный `pytest` покраснеет.
- Что править: назвать в Г1/Г5 обновление `tests/test_install.py` и `tests/test_pack_channel.py` вместе со строкой в `skills/README.md`; в доказательство добавить `pytest tests/test_install.py tests/test_pack_channel.py` (или полный `pytest`) и прогон `install.sh --check` в temp-проекте.

## 5. Версия хоста не названа, а «только `(Recommended)`» шире фактического поведения хоста и гейта

- Проекция: окружение (хост, версии, плагин).
- Приоритет: P3.
- Место: `docs/plans/utr-adoption.md:213-219` (Контекст), `:71-81` (Г3), `:188-189` (Ограничения); `plugins/dsh-ontoship/src/ask-format.ts:12,67`; DSH `packages/client/ui-user-questions/src/client/QuestionComposer.tsx:37-38` и `locales.ts:227`.
- Утверждение спеки: «Хост-инструмент ask и UI распознают только `(Recommended)`»; «Гейт плагина (ишью 35) тоже снимает только `(Recommended)`»; UI показывает значок «Рекомендуется» с предвыбором.
- Доказательство: в текущем хосте DSH `0.3.0-rc.2` регэксп `parseRecommendedLabel` в `QuestionComposer.tsx:38` принимает `(Recommended)`, `(推荐)` и полноширинные скобки без учёта регистра; тот же регэксп стоит в гейте `plugins/dsh-ontoship/src/ask-format.ts:12`, и гейт проверяет только позицию найденного суффикса (`:67`). Значок локализуется как «Рекомендуется» (`locales.ts:227`), предвыбор работает (`recommendedOptions`, `QuestionComposer.tsx:48-51`). То есть проектное правило «ровно `(Recommended)`» допустимо, но утверждение спеки о том, что хост и гейт распознают только его, ложно для наблюдаемой версии; версия DSH и плагина (`dsh-ontoship 0.1.0`, `engines.dsh: ^0.3.0-0`) в спеке не зафиксирована.
- Что править: переформулировать «только» в «канонический литерал проекта — `(Recommended)`; хост и гейт распознают также `(推荐)`» либо зафиксировать версию хоста/плагина, на которой проверено поведение; сохранить требование Г3/решения 5 к литералу `(Recommended)`.

## Проверено без находок

- Хост DSH `0.3.0-rc.2`, плагин `dsh-ontoship 0.1.0` (совместим по `engines.dsh: ^0.3.0-0`); `node test/run.ts` — 146 тестов, 0 падений (Node `v24.22.3`, Python `3.13.5`, Go `1.27.1`).
- Глобальный `~/.agents/AGENTS.md` существует и загружается хостом; `~/.agents/glossary.json` и `~/.agents/skills/simplified-technical-russian` сейчас отсутствуют — это ожидаемое состояние до реализации, путь `~/.agents/skills` DSH поддерживает как пользовательский корень (`skill-filesystem/src/index.ts`, `execHostHomeRoots`).
- `upgrade verify --release` и реестр `upgrade/ledger.yaml` на месте; поставляемая поверхность `skills/**` распознаётся движком (`upgrade/engine/surface.go:24`); `tests/model-bench/**` существует; внешний гейт DSH `verify-md-wrap` в репозитории DSH присутствует (`scripts/verify-md-wrap.ts`).
- Все пути из Г5 на месте (`docs/decisions/ontoship-core.md`, `skills/**`, `docs/reference/**`, `AGENTS.md`, `.agents/redpolitika.md`, `skills/init/SKILL.md`, `tests/test_canon_sync.py`, `tests/test_assertion_diff.py`, `issues/37-utr-consumer-rule-migration.md`).
- Проверка вёлась по текущему рабочему дереву `/home/prog7/home/dev/contrib/forks/ontoship-ntin`; отчёты других членов и сводка не читались.
