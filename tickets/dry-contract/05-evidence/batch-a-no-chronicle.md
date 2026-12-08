# batch-a-no-chronicle — нулевой скан хроники

Спека: [dry-contract.md](../../../docs/plans/dry-contract.md), Г7;
критерий К5.5. Скан по 11 спекам партии A. Вытесненные/архивные спеки
(`review-slices`, `entry-and-continuity`) в партию не входят и не
сканируются.

Что краснит: ISO-дата в теле документа (frontmatter `updated:` — машинное
поле, не проза); раздел `## Ревизия…`; раздел `## Тикеты`; процессное
состояние в «Готово» (`принят…`, `исполнение впереди`, `включается после`,
`следующий шаг`, `нарезка пройдена/впереди`, `гейт пройден`). Текст в
«ёлочках» — упоминание правила, а не строка доказательства: снимается до
проверки тем же приёмом, что у валидатора Г5
(`skills/to-tickets/validate_criteria.py`).

Повтор в наборе:
`tests/test_assertion_diff.py::test_batch_a_has_no_chronicle`.

## Команда

```sh
python3 - <<'PY'
import re
from pathlib import Path
ISO = re.compile(r"\b20\d{2}-\d{2}-\d{2}\b")
QUOTED = re.compile(r"«[^»]*»")
STATE = re.compile(
    r"\bпринят[аоы]?\b|исполнение (?:впереди|в работе)|включается после|"
    r"следующий шаг|нарезка (?:пройдена|впереди|позади)|гейт пройден",
    re.IGNORECASE)
def body(text):
    return text.split("---", 2)[2] if text.startswith("---") else text
def section(b, title):
    m = re.search(rf"^## {title}\n(.*?)(?=^## )", b, re.M | re.S)
    return m.group(1) if m else ""
SPECS = ("review-output deliver harness-agnostic review-config "
         "standards-autoship dsh-adaptation formal-convergence "
         "evidence-verification critic-canon continue-removal "
         "review-loose-ends").split()
total = 0
for slug in SPECS:
    b = body(Path(f"docs/plans/{slug}.md").read_text("utf-8"))
    dates = ISO.findall(b)
    rev = re.findall(r"^##\s+Ревизия.*$", b, re.M)
    tik = re.findall(r"^##\s+Тикеты.*$", b, re.M)
    states = STATE.findall(QUOTED.sub("", section(b, "Готово")))
    verdict = "чисто" if not (dates or rev or tik or states) else "НЕ ЧИСТО"
    total += verdict != "чисто"
    print(f"{slug:22} даты={len(dates)} ^##Ревизия={len(rev)} ^##Тикеты={len(tik)} "
          f"процессных_в_Готово={len(states)} -> {verdict}")
    for d in dates:
        print(f"    дата: {d}")
    for s in states:
        print(f"    состояние: {s}")
print(f"\nспек партии A: {len(SPECS)}; нечистых: {total}")
PY
```

## Прогон

```
review-output          даты=1 ^##Ревизия=0 ^##Тикеты=0 процессных_в_Готово=2 -> НЕ ЧИСТО
    дата: 2026-11-25
    состояние: приняты
    состояние: исполнение впереди
deliver                даты=0 ^##Ревизия=0 ^##Тикеты=0 процессных_в_Готово=0 -> чисто
harness-agnostic       даты=1 ^##Ревизия=0 ^##Тикеты=0 процессных_в_Готово=0 -> НЕ ЧИСТО
    дата: 2026-11-02
review-config          даты=0 ^##Ревизия=0 ^##Тикеты=0 процессных_в_Готово=0 -> чисто
standards-autoship     даты=0 ^##Ревизия=0 ^##Тикеты=0 процессных_в_Готово=0 -> чисто
dsh-adaptation         даты=0 ^##Ревизия=0 ^##Тикеты=0 процессных_в_Готово=0 -> чисто
formal-convergence     даты=0 ^##Ревизия=0 ^##Тикеты=0 процессных_в_Готово=0 -> чисто
evidence-verification  даты=0 ^##Ревизия=0 ^##Тикеты=0 процессных_в_Готово=0 -> чисто
critic-canon           даты=0 ^##Ревизия=0 ^##Тикеты=0 процессных_в_Готово=0 -> чисто
continue-removal       даты=0 ^##Ревизия=0 ^##Тикеты=0 процессных_в_Готово=0 -> чисто
review-loose-ends      даты=0 ^##Ревизия=0 ^##Тикеты=0 процессных_в_Готово=0 -> чисто

спек партии A: 11; нечистых: 2
```

## Остаток: два пункта ждут решения оператора

Скан не нулевой ровно по двум пунктам, и оба — точки остановки прохода,
а не дефекты вычистки (классификация —
[basis-exclusions.md](basis-exclusions.md)):

1. **`harness-agnostic`, приписка 2026-11-02** (строка 1 таблицы
   «Что требует решения»): канал
   плагина `.zcode/skills`, шесть строк `.gitignore`, плейсхолдер
   «навыковый корень». Канал выведен с ZCode-рельсами, `init` запрещает
   `.zcode` (тест `FORBIDDEN`), `init` пишет пять строк. Рекомендация —
   вывести приписку из базиса и снять; без решения оператора текст
   остаётся, и дата в нём держит скан красным.
2. **`review-output`, пункт «Готово» Г7** (строка 2 той же таблицы): пункт
   требует, чтобы `docs/ops/continue.md` и `docs/plans/README.md` несли
   состояние на дату («план-гейт, гейт проекций и нарезка пройдены
   2026-11-25, тикеты 01–02 приняты, исполнение впереди»). Это
   процессное состояние в «Готово»; `continue.md` удалён юнитом
   continue-removal. Рекомендация — снять пункт; снятие пункта «Готово» —
   решение оператора (решение 5 спеки), поэтому проход стоит.

Снять этот остаток можно одним решением по таблице классификации: после
него скан нулевой, `tests/test_assertion_diff.py::test_batch_a_has_no_chronicle`
зелёный, и проход завершается merge.