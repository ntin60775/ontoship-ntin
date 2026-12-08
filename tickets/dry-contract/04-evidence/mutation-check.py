"""Доказательство Г4: иглы К4.1–К4.4 краснеют на возврат старого входа.

Повторяет мутационные ветки четырёх критериальных тестов теми же
хелперами; печатает первую ошибку контракта на каждую мутацию и падает,
если хоть одна игла осталась зелёной.
"""
from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tests"))


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name,
                                                  REPO / "tests" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


ship = _load("test_skill_ship")
roles = _load("test_review_roles")
critic = _load("test_skill_critic")
ok = True


def expect(name: str, errors: list[str]) -> None:
    global ok
    if errors:
        print(f"RED   {name}: {errors[0]}")
    else:
        ok = False
        print(f"GREEN {name}: mutation did not redden")


text = ship.SKILL.read_text("utf-8")
mutated = ship._body_mutated(text, "Всей спеки исполнитель не получает",
                             "Исполнитель читает тикет и всю спеку")
expect("К4.1 old full-spec input", ship._executor_input_errors(mutated))

mutated = ship._body_mutated(text, "«Рамки» и «Ограничения» дословно",
                             "«Рамки» и «Ограничения» пересказом")
expect("К4.1 paraphrased frames/limits",
       ship._executor_input_errors(mutated))

mutated = ship._body_mutated(text, "## Вход по ролям", "## Вход")
expect("К4.1 executor contract section removed",
       ship._executor_input_errors(mutated))

mutated = ship._body_mutated(text, "инвариант-источник критерия",
                             "ожидание критерия")
expect("К4.4 invariant source dropped",
       ship._executor_input_errors(mutated))

tickets = ship.TICKETS_SKILL.read_text("utf-8")
tickets = tickets.replace("инвариант-источник", "инвариант")
expect("К4.4 ticket drops invariant source",
       [] if "инвариант-источник" in ship._normalized_lower(tickets) else
       ["to-tickets: invariant source is not named"])

reference = roles.PANEL_OUTPUT_CARRIERS[0].read_text("utf-8")
mutated = roles._replace_ws(reference, "у каждой роли своя область",
                            roles.UNIFIED_INPUT_RETIRED)
expect("К4.2 unified input returns", roles._role_input_errors(mutated))

mutated = roles._replace_ws(
    reference, "новые и изменённые тесты, лог прогона, тикет",
    "дифф изменения, тикет, спека юнита")
expect("К4.2 role domain collapses to the spec domain",
       roles._role_input_errors(mutated))

panel = roles.PANEL_OUTPUT_CARRIERS[1].read_text("utf-8")
mutated = roles._replace_ws(panel, "раздел «Область» роли", "общий список")
expect("К4.2 role-domain pointer removed",
       roles._role_input_errors(mutated))

critic_text = critic.SKILL.read_text("utf-8")
narrowed, hits = re.subn(
    re.escape("первый проход читает весь спек и корпус инвариантов")
    .replace(r"\ ", r"\s+"),
    "первый проход читает пункты «Готово» и корпус инвариантов",
    critic_text, count=1)
assert hits == 1
expect("К4.3 first pass narrowed to the Г slice",
       critic._contract_errors(narrowed))

sliced, hits = re.subn(
    re.escape("консилиум читает весь спек и фокус").replace(r"\ ", r"\s+"),
    "консилиум читает фокус", critic_text, count=1, flags=re.IGNORECASE)
assert hits == 1
expect("К4.3 consilium loses the whole spec",
       critic._contract_errors(sliced))

print("RESULT:", "all mutations redden" if ok else
      "SOME MUTATIONS STAYED GREEN")
sys.exit(0 if ok else 1)