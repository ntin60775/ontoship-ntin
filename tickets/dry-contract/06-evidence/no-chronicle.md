# no-chronicle — общий нулевой скан хроники

Спека: [dry-contract.md](../../../docs/plans/dry-contract.md), Г7;
критерий К6.2. Скан по ВСЕМ вычищаемым спекам: 26 = партия A (11) +
партия B (15). Вытесненные/архивные (`review-slices`,
`entry-and-continuity`) в корпус не входят и не сканируются
([archived-preserved.md](archived-preserved.md)).

Что краснит: ISO-дата в теле документа (frontmatter `updated:` — машинное
поле, не проза); раздел `## Ревизия…`; раздел `## Тикеты`; процессное
состояние в «Готово» (`принят…`, `исполнение впереди`, `включается после`,
`следующий шаг`, `нарезка пройдена/впереди`, `гейт пройден`). Текст в
«ёлочках» — упоминание правила, а не строка доказательства: снимается до
проверки тем же регексом, что у валидатора Г5
(`skills/to-tickets/validate_criteria.py`); корпус собирается живьём по
frontmatter (`unit: done` минус `status: archived` и два вытесненных имени).

Повтор в наборе:
`tests/test_assertion_diff.py::test_cleanable_specs_have_no_chronicle`
(общий скан, корпус 26 = партии A и B),
`tests/test_assertion_diff.py::test_batch_a_has_no_chronicle` (К5.5),
`tests/test_assertion_diff.py::test_chronicle_scan_reddens_on_seeded_prose`
(негативная проба).

## Команда

Скрипт — тот же предикат, что в тесте; самодостаточен, внешних путей не
держит: argparse нет, корень — cwd (или аргумент для негативной пробы).
Запуск: `python3 - <<'PY' ... PY` из корня репозитория.

```python
import importlib.util
import re
import sys
from pathlib import Path

REPO = Path.cwd()
ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO
VALIDATOR = REPO / "skills" / "to-tickets" / "validate_criteria.py"
spec = importlib.util.spec_from_file_location("validate_criteria", VALIDATOR)
module = importlib.util.module_from_spec(spec)
sys.modules["validate_criteria"] = module
spec.loader.exec_module(module)
ISO = re.compile(r"\b20\d{2}-\d{2}-\d{2}\b")

def body(text):
    return text.split("---", 2)[2] if text.startswith("---") else text

def gotovo(text):
    m = re.search(r"^## Готово\n(.*?)(?=^## )", text, re.MULTILINE | re.DOTALL)
    return m.group(1) if m else ""

def violations(text):
    b = body(text)
    out = []
    d = ISO.findall(b)
    if d: out.append(f"даты={len(d)}")
    if re.search(r"^##\s+Ревизия", b, re.MULTILINE): out.append("^##Ревизия")
    if re.search(r"^##\s+Тикеты", b, re.MULTILINE): out.append("^##Тикеты")
    states = module.PROCESS_STATE_RE.findall(module.QUOTED_RE.sub("", gotovo(b)))
    if states: out.append(f"состояния={states}")
    return out

def corpus(root):
    slugs = []
    for path in sorted((root / "docs" / "plans").glob("*.md")):
        text = path.read_text("utf-8")
        front = text.split("---", 2)[1] if text.startswith("---") else ""
        if re.search(r"^unit:\s*done\s*$", front, re.MULTILINE) is None: continue
        if re.search(r"^status:\s*archived\s*$", front, re.MULTILINE): continue
        if path.stem in ("entry-and-continuity", "review-slices"): continue
        slugs.append(path.stem)
    return slugs

slugs = corpus(ROOT)
total = 0
for slug in slugs:
    text = (ROOT / "docs" / "plans" / f"{slug}.md").read_text("utf-8")
    v = violations(text)
    total += bool(v)
    print(f"{slug:26} {' '.join(v) if v else 'чисто'}")
print(f"\nспек в корпусе: {len(slugs)}; нечистых: {total}")
```

## Прогон

```
bundle-references          чисто
canon-section-in-bundles   чисто
continue-removal           чисто
core-kb                    чисто
core-team-boundaries       чисто
critic-canon               чисто
critic-consilium           чисто
deliver                    чисто
dsh-adaptation             чисто
evidence-verification      чисто
formal-convergence         чисто
harness-agnostic           чисто
install-dry-run            чисто
kb-scope                   чисто
onto-doc                   чисто
plan-gate-ask              чисто
registry-source            чисто
review-config              чисто
review-loose-ends          чисто
review-output              чисто
role-registry              чисто
ship-isolation             чисто
standards-autoship         чисто
to-tickets-agent           чисто
understanding-check        чисто
workflow-skills            чисто

спек в корпусе: 26; нечистых: 0
```

## Красное на базисе: скан не no-op

Тот же предикат на выгрузке базиса `9f85335` (`git archive 9f85335 |
tar -x -C /tmp/basis-tree`) — 15 из 15 спек партии B грязны:

```
bundle-references          даты=3 ревизия=False тикеты=False состояний=0
canon-section-in-bundles   даты=13 ревизия=False тикеты=False состояний=0
core-kb                    даты=4 ревизия=False тикеты=False состояний=0
core-team-boundaries       даты=36 ревизия=False тикеты=False состояний=0
critic-consilium           даты=21 ревизия=False тикеты=False состояний=0
install-dry-run            даты=8 ревизия=False тикеты=True состояний=0
kb-scope                   даты=14 ревизия=False тикеты=False состояний=0
onto-doc                   даты=19 ревизия=False тикеты=False состояний=0
plan-gate-ask              даты=7 ревизия=False тикеты=False состояний=0
registry-source            даты=10 ревизия=False тикеты=False состояний=0
role-registry              даты=5 ревизия=False тикеты=False состояний=0
ship-isolation             даты=5 ревизия=False тикеты=True состояний=0
to-tickets-agent           даты=6 ревизия=False тикеты=False состояний=0
understanding-check        даты=11 ревизия=False тикеты=False состояний=0
workflow-skills            даты=7 ревизия=True тикеты=True состояний=0

спек партии B: 15; грязных: 15
```

Разница «базис 15/15 грязны → после вычистки 0/26» и есть доказательство
нуля: скан краснел на старом корпусе и позеленел не от ослабления
предиката, а от удаления хроники.

## Негативная проба: посев краснит

Копия `ship-isolation` в `/tmp/scan-probe/docs/plans/` с посевом: дата в
прозе, `## Ревизия 2026-12-01`, `## Тикеты`, «Гейт пройден» в «Готово».

```
ship-isolation             даты=2 ^##Ревизия ^##Тикеты состояния=['Гейт пройден']

спек в корпусе: 1; нечистых: 1
```

Приём тот же, что у партии A: скан не no-op — тот же предикат на посеве
даёт все четыре класса нарушений, на живом корпусе — ноль. Тест
`test_chronicle_scan_reddens_on_seeded_prose` держит это в наборе.

## Исход: ноль

Ноль по всем 26 вычищаемым спекам: дат в прозе, разделов
«Ревизия»/«Тикеты» и процессных состояний в «Готово» нет. Партия B
(15 спек) дала ноль с первого полного прохода; два остатка партии A были
сняты решением оператора в тикете 05 и в этот проход не входят.
