# T1 — тексты четырёх закрытых планов

Блокеры: нет.
Статус: влит 2026-12-14.

Зачем: закрытые спеки продолжают утверждать «ядро — шесть» как текущую
правду, хотя реестр — девять. Числительное уходит из утверждений о
маршрутах и раскладке ролей, а две фразы о составе меняют перечень и число
на указатель машинного источника.

## Демо-путь

`grep -nE "(шесть|шести|девять|девяти) (ролей|роли|маршрутов)"` по
`docs/plans/dsh-adaptation.md` и `docs/plans/registry-source.md` даёт
десять строк на базе и ни одной после правки;
`grep -nE "Роли (ядра — (шесть|девять|шести)|сегодня:)"` и
`grep -nE "базового набора, критик|шесть ролей ядра"` по
`docs/plans/review-config.md` и `docs/plans/standards-autoship.md` — по две
строки на базе и пусто после; `grep -c "roles.py"` показывает указатель в
обоих файлах.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г1 | `tickets/core-roles-count/01-evidence/g1-base.log` | `probe tickets/core-roles-count/01-evidence/g1-base.log` | грep падает, если база уже чиста: на базовом коммите он даёт десять строк — четыре в `dsh-adaptation.md` («Маршруты шести ролей» дважды, «все шесть маршрутов», «все шесть ролей») и шесть в `registry-source.md` («раскладка шести ролей») |
| К1.2 | Г1 | `tickets/core-roles-count/01-evidence/g1-after.log` | `probe tickets/core-roles-count/01-evidence/g1-after.log` | после правки тот же грep пуст; в diff — «Маршруты ролей ядра», «все роли ядра», «раскладка ролей ядра»; «шесть строк» ZCode-ветки в `dsh-adaptation.md` не тронуто |
| К1.3 | Г2 | `tickets/core-roles-count/01-evidence/g2-base.log` | `probe tickets/core-roles-count/01-evidence/g2-base.log` | грep падает, если база уже чиста: первый — две строки (`review-config.md`, «Роли ядра — шесть»; `standards-autoship.md`, «Роли сегодня»), второй — две строки; `grep -c "roles.py"`: `review-config.md` — 0, `standards-autoship.md` — 2 |
| К1.4 | Г2 | `tickets/core-roles-count/01-evidence/g2-after.log` | `probe tickets/core-roles-count/01-evidence/g2-after.log` | оба грeпа пусты; `grep -c "roles.py"`: `review-config.md` — 1, `standards-autoship.md` — 2; в обеих строках указатель на машинный источник, «сегодня» нет |
| К1.5 | Г1, Г2 | `tickets/core-roles-count/01-evidence/suite.log` | `probe tickets/core-roles-count/01-evidence/suite.log` | `python3 -m pytest tests/test_assertion_diff.py -q` зелёный (сторожевая проба скана — `test_chronicle_scan_reddens_on_seeded_prose`), `python3 skills/kb-search/gitmark.py lint --strict` чист: гигиена хроники четырёх планов цела, дат и разделов «Ревизия»/«Тикеты» правка не завела |

## Что не входит

История закрытых юнитов (`role-registry.md`, `onto-doc.md`,
`review-loose-ends.md`, `delegation-roles.md`); числа не о ролях
(`.gitignore` ZCode-ветки, «шесть граней» чек-листа); закрытие юнита и ишью
— тикет 02.
