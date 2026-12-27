"""Contract for the deliver skill (deliver unit, ticket 01; upgrade-engine T09).

The update path moved to the upgrade engine: an installed project takes
`upgrade apply` with the session executing briefs and asks, the engine writes
the `upgrade` act under flock, and the fresh rollout protocol stays as it was.


The bundle is the intent carrier «поставить/обновить OntoShip в проекте»:
the full delivery/update protocol lives in the skill, the init block only
names the command (decision 1). These checks pin the shipped artifact
against the spec sections «Протокол deliver» and «Контракт акта» and the
connector branches of decision 7 as revised 2026-11-23: the registry
bundle in the core checkout — follow its rules, the file absent — start
the ledger then write the act, the bundle absent or unreadable — a named
gap, no fallback record; the session catalog plays no role. The description carries the
delivery/update semantics without the paraphrase literals «раскатай ядро
в X» (triage G-24); model invocation stays open — the catalog routes the
intent by description. The bundle names no project facts: it installs
into foreign repositories.

spec: docs/plans/deliver.md#Г1 — «Готово» 1: бандл существует, несёт
      протокол и текст коннектора, description семантики поставки/обновления
spec: docs/plans/deliver.md#Г1 — шаги: источник,
      поиск X, состояние, канал, установка/обновление, init, акт, отчёт
spec: docs/plans/deliver.md#Г1 — поля акта, followups,
      журнал приёмок не ведётся, deployed.json не заводится
spec: docs/plans/deliver.md#Г1 — решения 1, 7: носитель интента —
      скилл + строка блока; коннектор начинает ведение при отсутствующем файле
spec: docs/plans/delegation-presets.md#Г7 — K4.3: на акте поставки deliver
      проверяет плагин раскладок и покрытие ролей активной раскладкой и
      называет активный профиль
invariant: docs/reference/text-style.md#смысловое-направление — проектных
      фактов в бандле нет: абсолютные пути, имена сессий, порты, дисплеи
invariant: docs/decisions/ontoship-core.md#одно правило качества — the
      contract check can fail
"""
from __future__ import annotations

import re
from pathlib import Path

import utr_report_rules

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "deliver" / "SKILL.md"

# The routing carrier: the description must match the intent semantically
# («Готово» 1) — delivery, update and deploy of OntoShip in a project.
DESCRIPTION_NEEDLES = (
    "Поставка и обновление OntoShip в проекте",
    "поставить OntoShip в проект",
    "обновить установку",
    "деплой и обновление",
)
# G-24: the paraphrase «раскатай ядро в X» shares no words with the
# carriers — its literals must not leak into the description.
DESCRIPTION_FORBIDDEN = ("раскатай", "ядро")
# Revision 2026-11-23: the connector resolves in the core checkout, never in
# the session catalog — the retired resolution must not come back next to
# the new clause (a second path would resurrect the absent-act failure).
CONNECTOR_FORBIDDEN = (
    "скилл в каталоге — загрузи его",
    "скилла нет — запись не делается",
)

# One anchor per protocol norm («Протокол deliver»); checked on the
# whitespace-flattened text, so an 80-column wrap cannot hide a clause.
PROTOCOL_NEEDLES = (
    "`scripts/install.sh` лежит в корне репо ядра, не в бандле",
    "realpath бандла `.agents/skills/deliver`",
    "copy-продюсер — ask оператора о чекауте ядра",
    "Молчаливого клона и remote нет",
    "Канал продюсера и путь использованного install.sh фиксируйте в доказательствах",
    "имя → реестр потребителей и соседние чекауты",
    "не найден — ask пути, не угадывай",
    "`install.sh --check <X>` до обновления",
    "(legacy-записи, выведенные бандлы)",
    "до утверждения «поставлено»",
    "назовите оператору",
    "Успешная проверка не отменяет предупреждение",
    "ask канала link/copy",
    "обновление — тем же каналом",
    "смена канала — ask оператора",
    "(relink), не деструктив",
    "«copy differs»",
    "останавливается на ask удаления",
    "Legacy-симлинки на продюсера установщик сносит сам при установке",
    "(`removed legacy`)",
    "реальные legacy-копии бандлов сносит сам с архивом",
    "миграция знаний из архива — решением оператора",
    "выведенные бандлы не трогает — называйте и спрашивайте",
    "Дерево решает: `.agents/skills` есть — обновление",
    "нет — свежая раскатка, смешанное состояние — обновление",
    "`upgrade status --consumer <X>` называет",
    "`upgrade plan --consumer <X>`",
    "`upgrade apply --consumer <X>` исполняет поставку ядра",
    "бриф (код 4)",
    "ask (код 3)",
    "`--resume --answer <ответ>`",
    "`--profile <профиль>` и `--roles-check <результат roles_check>`",
    "Акт `upgrade` движок пишет сам в реестр потребителей под",
    "протокол шаги пакетов не повторяет",
    "После свежей установки — скилл init",
    "только между маркерами ontoship",
    "install.sh сам init не запускает",
    "бандл реестра `consumer-registry` в чекауте ядра",
    ".agents/skills/consumer-registry/",
    "Каталог сессии роли не играет",
    "Прочитайте `SKILL.md` бандла и следуйте правилам",
    "Файла реестра нет — начните ведение по правилам бандла",
    "затем напишите акт",
    "Бандла нет в чекауте ядра или он нечитаем — запись не делается",
    "фолбэк-записи в другой носитель нет",
    "deliver не ставит реестр потребителям",
    "файла состояния целевого проекта deliver не пишет",
    "Версия до и после, канал, предупреждения установщика",
)

# The plugin and coverage gate (delegation-presets ticket 04, K4.3;
# spawn-fresh-layout Г5): deliver requires exactly the two plugin tools
# `spawn_role` and `roles_check` before `roles_check`, reloads the plugin or
# restarts the DSH process before the check, names both install channels and
# stops before the act on a gap.
PLUGIN_NEEDLES = (
    "плагин раскладок",
    "ровно из двух",
    "`spawn_role` и `roles_check`",
    "Других инструментов плагина нет",
    "плагин старой версии, не перезагружен или не установлен в профиль",
    "`dsh plugin --profile <профиль> add <каталог бандла>`",
    "`node --import tsx/esm <чекаут DSH>/apps/cli/src/bin.ts plugin --profile <профиль> add <каталог бандла>`",
    "обязательна перезагрузка",
    "активный профиль",
    "активную раскладку",
    "покрытие ролей",
    "непокрытые роли",
    "`note` потребителя называет активный профиль",
)

# The state file's transition lives in the engine's packages now
# (upgrade-engine Т08): the protocol names its home and does not repeat the
# steps.
STATE_MAP_FORBIDDEN = ("continue.md", "legacy-archive/continue",
                       "Карта состояний")

# The act contract («Контракт акта», triage G-6/G-7): every field rule.
CONTRACT_NEEDLES = (
    "`action` = `rollout` (свежая поставка); обновление пишет акт",
    "`actor` = сессия deliver (акт rollout)",
    "`actor` = `upgrade`",
    "тег link-дерева, иначе `git describe`",
    "для copy — версия фактически поставленного снимка",
    "чекаут не резолвится — `unknown` с названным пробелом",
    "прежнюю запись не переносить",
    "`from` = прежнее `consumers[].version`",
    "прежней записи нет — `from` опускается",
    "версия baseline называется в note потребителя",
    "`updated_at` обновляется",
    "открытые followups (`done: false`)",
    "После свежей поставки и после обновления пишите followup",
    "followup «свежая сессия потребителя»",
    "`acceptance[]` не ведётся",
    "deployed.json не заводится",
    "Акт `upgrade` движка несёт `action` = `upgrade`",
    "профиль, раскладку и результат `roles_check`",
    "`action` в реестре — свободная строка",
    "схема реестра не меняется",
)
# T09: the retired act action and the package steps of the engine must not
# come back into the deliver protocol (Г8).
UPDATE_ACTION_FORBIDDEN = (
    "`action` = `rollout` (свежая поставка) | `update` (обновление)",
    "`update` (обновление)",
)
PACKAGE_STEPS_FORBIDDEN = (
    "continue-state",
    "roles-layout",
    "kb-dry-contract",
    "upgrade/packages/",
    "apply.sh",
)

# Project facts never ship in a bundle (text-style, «Смысловое направление»
# 4): absolute paths (the common filesystem roots), session names, ports,
# displays, loopback addresses. A colon-digit token covers both a port
# (:3080) and a display (:0); the bundle prose carries no such tokens.
PROJECT_FACT_RE = re.compile(
    r"(?<![\w.])/(?:home|Users|opt|srv|var|mnt|root|private|tmp|run)/"
    r"|session-[0-9a-f]|dwfrun-"
    r"|127\.0\.0\.1|localhost"
    r"|:\d{1,5}\b"
    r"|\bDISPLAY=")


def _drop_phrase(text: str, phrase: str) -> str:
    """Remove one wrapped phrase; the prose wraps at 80 columns."""
    pattern = re.escape(phrase).replace("\\ ", r"\s+")
    return re.sub(pattern, "", text, flags=re.IGNORECASE)


def _frontmatter(text: str) -> dict[str, str]:
    """Parse the single-line YAML frontmatter the skill uses; values stay
    raw (quotes included), so the quoting rule can be checked."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        if ":" in line:
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip()
    return {}


def _contract_errors(text: str) -> list[str]:
    """Every violated deliver-bundle rule; empty means the carrier is sound."""
    errors: list[str] = []
    fields = _frontmatter(text)
    if fields.get("name") != "deliver":
        errors.append("frontmatter: name is not deliver")
    raw_description = fields.get("description", "")
    quoted = raw_description.startswith('"') and raw_description.endswith('"')
    description = raw_description[1:-1] if quoted else raw_description
    if not 3 <= len(description) <= 500:
        errors.append("frontmatter: description length out of 3..500")
    # The description carries ': ' — YAML requires quoting, or the catalog
    # may fail to parse the skill (the init/kb-search contracts pin this).
    if ": " in description and not quoted:
        errors.append("frontmatter: description contains ': ' and must be quoted")
    # Decision 1: the catalog routes the intent by description — a
    # user-only flag would kill the native routing.
    if "disable-model-invocation" in text:
        errors.append("frontmatter: model invocation must stay open")
    for needle in DESCRIPTION_NEEDLES:
        if needle not in description:
            errors.append(f"description: missing intent semantics {needle!r}")
    for word in DESCRIPTION_FORBIDDEN:
        if word in description.lower():
            errors.append(f"description: paraphrase literal {word!r} (G-24)")
    flat = re.sub(r"\s+", " ", text)
    for needle in PROTOCOL_NEEDLES:
        if needle not in flat:
            errors.append(f"protocol: missing {needle!r}")
    for needle in PLUGIN_NEEDLES:
        if needle not in flat:
            errors.append(f"plugin: missing {needle!r}")
    for needle in CONTRACT_NEEDLES:
        if needle not in flat:
            errors.append(f"act contract: missing {needle!r}")
    for phrase in STATE_MAP_FORBIDDEN:
        if phrase in flat:
            errors.append(f"state map: withdrawn prose is back {phrase!r}")
    for phrase in UPDATE_ACTION_FORBIDDEN:
        if phrase in flat:
            errors.append(f"update action: retired clause {phrase!r}")
    for phrase in PACKAGE_STEPS_FORBIDDEN:
        if phrase in flat:
            errors.append(f"package steps: protocol repeats {phrase!r}")
    lowered = flat.lower()
    for phrase in CONNECTOR_FORBIDDEN:
        if phrase in lowered:
            errors.append(f"connector: retired catalog-resolution phrase {phrase!r}")
    match = PROJECT_FACT_RE.search(text)
    if match:
        errors.append(f"project fact in the bundle: {match.group(0)!r}")
    return errors


def _report_step(text: str, number: int) -> str:
    """One numbered protocol step, up to the next step or section."""
    match = re.search(
        rf"(?ms)^{number}\. \*\*.*?(?=^\d+\. |\n## |\Z)", text)
    return match.group(0) if match else ""


def _report_rule_errors(text: str) -> list[str]:
    """Every report clause must avoid internal counters and names."""
    errors = utr_report_rules.report_rule_errors(text)
    for number in (3, 11):
        step = _report_step(text, number)
        if step:
            errors.extend(utr_report_rules.report_rule_errors(
                step, require_mention=False))
    return errors


def test_bundle_carries_the_protocol_and_the_act_contract():
    """spec: docs/plans/deliver.md#Г1 — «Готово» 1, решения 1, 7:
    skills/deliver/SKILL.md существует и несёт протокол из спеки, текст
    коннектора и контракт акта; на базе падает — файла нет."""
    assert SKILL.is_file(), "the deliver bundle is missing"
    assert SKILL.parent.name == "deliver", "bundle directory must match the skill name"
    assert _contract_errors(SKILL.read_text("utf-8")) == []


def test_deliver_checks_the_plugin_and_names_the_profile():
    """spec: docs/plans/delegation-presets.md#Г7 — K4.3: на акте поставки
    deliver проверяет плагин раскладок и покрытие ролей активной раскладкой,
    называет активный профиль и раскладку в акте; пробел останавливает
    поставку до записи акта. Мутация каждого носителя краснит контракт."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    flat = re.sub(r"\s+", " ", text)
    for needle in PLUGIN_NEEDLES:
        assert needle in flat, f"deliver lost {needle!r}"
    assert "Набор другой — громкий отказ" in flat
    assert "остановите поставку до записи акта" in flat

    for needle in PLUGIN_NEEDLES:
        mutated = _drop_phrase(text, needle)
        assert mutated != text, f"the mutation must remove {needle!r}"
        assert any("plugin: missing" in error
                   for error in _contract_errors(mutated)), needle


def test_deliver_requires_two_tools_and_plugin_reload():
    """spec: docs/plans/spawn-fresh-layout.md#Г5 — K2.2: в шагах 6 и 8
    deliver требует ровно два инструмента плагина `spawn_role` и
    `roles_check` до `roles_check`, перезагрузку плагина или профиля до
    `roles_check`, установку через `node --import tsx/esm` без `dsh` в
    `PATH` и продолжение `upgrade apply --consumer <путь> --resume` после
    перезапуска процесса; снятых имён инструментов в тексте нет."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    assert "spawn_batch_begin" not in text
    assert "spawn_batch_end" not in text
    step8 = re.sub(r"\s+", " ", _report_step(text, 8))
    step6 = re.sub(r"\s+", " ", _report_step(text, 6))
    assert step6 and step8, "steps 6 and 8 are missing"
    for step, label in ((step8, "step 8"), (step6, "step 6")):
        assert "ровно из двух" in step, label
        assert "`spawn_role` и `roles_check`" in step, label
        assert "Других инструментов плагина нет" in step, label
        assert "перезагруз" in step, label
        assert "до вызова `roles_check`" in step, label
    for needle in (
        "плагин старой версии, не перезагружен или не установлен в профиль",
        "`dsh plugin --profile <профиль> add <каталог бандла>`",
        "`node --import tsx/esm <чекаут DSH>/apps/cli/src/bin.ts plugin --profile <профиль> add <каталог бандла>`",
        "обязательна перезагрузка",
    ):
        assert needle in step8, f"step 8 lost {needle!r}"
    for needle in (
        "перезапустите процесс DSH",
        "`upgrade apply --consumer <путь> --resume`",
    ):
        assert needle in step6, f"step 6 lost {needle!r}"
    assert ("При выполнении брифа `init` движка проверка набора инструментов "
            "плагина идёт до вызова `roles_check`") in step6
    for condition in ("Если CLI `dsh` есть в `PATH`",
                      "Если CLI `dsh` нет в `PATH`"):
        assert condition in step8, f"step 8 install condition lost {condition!r}"
    assert step8.index("Если CLI `dsh` есть в `PATH`") < step8.index(
        "`dsh plugin --profile <профиль> add <каталог бандла>`")
    assert step8.index("Если CLI `dsh` нет в `PATH`") < step8.index(
        "`node --import tsx/esm <чекаут DSH>/apps/cli/src/bin.ts plugin --profile <профиль> add <каталог бандла>`")
    assert step8.index("`spawn_role` и `roles_check`") < step8.index(
        "обязательна перезагрузка")
    assert step8.index("обязательна перезагрузка") < step8.index(
        "вызовите `roles_check`")
    assert step8.index("Перезагрузите плагин") < step8.index(
        "вызовите `roles_check`")
    assert "Нет хотя бы одного — громкий отказ" not in text
    assert step6.index("перезапустите процесс DSH") < step6.index(
        "`upgrade apply --consumer <путь> --resume`")
    assert step6.index("Других инструментов плагина нет") < step6.index(
        "Старый набор")
    assert "только после перезагрузки" in step6


def test_description_carries_intent_without_paraphrase_literals():
    """spec: docs/plans/deliver.md#Г1 — «Готово» 1, триаж G-24:
    description несёт семантику поставки/обновления/деплоя и не содержит
    литералов парафраза «раскатай ядро в X»; инъекция литерала краснит."""
    text = SKILL.read_text("utf-8")
    assert SKILL.is_file(), "the deliver bundle is missing"
    description = _frontmatter(text)["description"].strip('"')
    for needle in DESCRIPTION_NEEDLES:
        assert needle in description, f"intent semantics missing: {needle!r}"
    for word in DESCRIPTION_FORBIDDEN:
        assert word not in description.lower(), \
            f"paraphrase literal {word!r} leaked into the description"

    injected = text.replace(
        "Поставка и обновление OntoShip в проекте:",
        "Раскатай ядро в X. Поставка и обновление OntoShip в проекте:", 1)
    assert injected != text
    assert any("paraphrase literal" in error
               for error in _contract_errors(injected))


def test_deliver_update_calls_engine():
    """spec: docs/plans/upgrade-engine.md#Г8 — К9.1/К9.2: обновление зовёт
    движок (`upgrade apply`) и исполняет его брифы и ask'и; свежая раскатка
    остаётся прежней; шаги пакетов и действие `update` в тексте отсутствуют."""
    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == []
    flat = re.sub(r"\s+", " ", text)

    # Update: the engine is the single entry, the session executes its pauses.
    for needle in (
        "`upgrade apply --consumer <X>` исполняет поставку ядра",
        "бриф (код 4)",
        "ask (код 3)",
        "`upgrade apply --consumer <X> --resume`",
        "`--resume --answer <ответ>`",
        "Акт `upgrade` движок пишет сам в реестр потребителей под `flock`",
        "протокол шаги пакетов не повторяет",
    ):
        assert needle in flat, f"update path lost {needle!r}"
    assert "Дерево решает: `.agents/skills` есть — обновление" in flat

    # Rollout: the install, plugin gate, init and rollout act stay unchanged.
    for needle in (
        "`scripts/install.sh` лежит в корне репо ядра, не в бандле",
        "остановите поставку до записи акта",
        "После свежей установки — скилл init",
        "Акт rollout пишется только для свежей раскатки",
    ):
        assert needle in flat, f"rollout path lost {needle!r}"

    # Fresh rollout stays on the rollout path: it does not call the engine.
    _, _, rollout_tail = flat.partition("7. **Раскатка: установка.**")
    assert rollout_tail, "rollout section is missing"
    rollout = rollout_tail.split("## Контракт акта", 1)[0]
    for command in ("upgrade apply", "upgrade status", "upgrade plan"):
        assert command not in rollout, f"rollout calls the engine: {command!r}"

    # Retired update action is gone; package steps are not repeated.
    for phrase in UPDATE_ACTION_FORBIDDEN:
        assert phrase not in flat, f"retired update action: {phrase!r}"
    for phrase in PACKAGE_STEPS_FORBIDDEN:
        assert phrase not in flat, f"package step leaked: {phrase!r}"

    # Every clause is a live contract: removing the engine call, injecting
    # the retired action or a package step must redden the checker.
    for needle in ("`upgrade apply --consumer <X>` исполняет поставку ядра",
                   "бриф (код 4)", "Акт `upgrade` движок пишет сам"):
        mutated = _drop_phrase(text, needle)
        assert mutated != text, needle
        assert any("protocol: missing" in error
                   for error in _contract_errors(mutated)), (needle, _contract_errors(mutated))
    for phrase, error in (
        ("`action` = `rollout` (свежая поставка) | `update` (обновление)",
         "update action:"),
        ("continue-state", "package steps:"),
    ):
        mutated = text + f"\n{phrase}\n"
        assert any(error in item for item in _contract_errors(mutated)), (phrase, error)


def test_contract_can_fail():
    """invariant: docs/decisions/ontoship-core.md#одно правило качества —
    the contract reddens on a lost protocol norm, a lost act-contract
    clause, a seeded project fact, unquoted YAML and on the missing
    bundle (the base commit state); every needle names its own error."""
    # The base commit carries no bundle: the empty carrier reddens the
    # frontmatter and every protocol clause, not a vacuous pass. Checked
    # before the file read, so the branch runs on the base state too.
    errors = _contract_errors("")
    assert any("name is not deliver" in error for error in errors)
    assert any(error.startswith("protocol:") for error in errors)
    assert any(error.startswith("act contract:") for error in errors)

    text = SKILL.read_text("utf-8")
    assert _contract_errors(text) == [], "the unmutated carrier must be clean"

    flat = re.sub(r"\s+", " ", text)
    for needle in PROTOCOL_NEEDLES + CONTRACT_NEEDLES:
        mutated = flat.replace(needle, "", 1)
        assert mutated != flat, needle
        errors = _contract_errors(mutated)
        assert any(needle in error for error in errors), (needle, errors)

    for fact in ("/home/operator/project", "/opt/dsh", "порт :3080",
                 "DISPLAY=:0"):
        factual = text + f"\nПример: {fact}.\n"
        assert any("project fact" in error
                   for error in _contract_errors(factual)), fact

    # The retired catalog-resolution clause returns — red, even next to the
    # new one: one path only (revision 2026-11-23).
    retired = text.replace(
        "Каталог сессии роли не играет:",
        "Скилл в каталоге — загрузи его и следуй правилам. Каталог сессии роли не играет:", 1)
    assert retired != text
    assert any("retired catalog-resolution" in error
               for error in _contract_errors(retired))

    # Unquoting the description reddens: it carries ': ', YAML needs quotes.
    unquoted = text.replace('description: "', "description: ", 1)
    assert unquoted != text
    assert any("must be quoted" in error
               for error in _contract_errors(unquoted))


def test_report_rule_hides_internal_labels():
    """spec: docs/plans/utr-adoption.md#Г6 — финальное сообщение deliver не
    несёт внутренних названий (`check`, `warning`, `roles_check`, профиль,
    раскладка, роль → маршрут); смысл предупреждения до «поставлено»
    сохранён; возврат ярлыка в любом падеже и в новом шаге краснит."""
    text = SKILL.read_text("utf-8")
    assert _report_rule_errors(text) == []
    state_rule = re.sub(r"\s+", " ", _report_step(text, 3))
    report_rule = re.sub(r"\s+", " ", _report_step(text, 11))
    assert "до утверждения «поставлено»" in state_rule
    assert "назовите оператору" in state_rule
    assert "Успешная проверка не отменяет предупреждение" in state_rule
    assert "Версия до и после, канал, предупреждения установщика" in report_rule

    injected_state = re.sub(
        r"Успешная\s+проверка не отменяет предупреждение\.",
        "`check: ok` не отменяет warning.", text, count=1)
    assert injected_state != text
    assert _report_rule_errors(injected_state) != []

    injected_report = re.sub(
        r"Версия до и после, канал, предупреждения\s+установщика",
        "Версия до/после, канал, вывод check, warning, профиль и раскладка",
        text, count=1)
    assert injected_report != text
    assert _report_rule_errors(injected_report) != []

    for label in ("`check`", "warning", "`roles_check`", "профиль",
                  "раскладку", "маршруты", "число доработок"):
        injected_label = re.sub(
            r"финальным\s+сообщением сессии\.",
            f"финальным сообщением сессии. Отчёт называет {label}.",
            text, count=1)
        assert injected_label != text, label
        assert _report_rule_errors(injected_label) != [], label

    new_step = text.replace(
        "## Контракт акта",
        "12. **Отчёт.** Отчёт называет профиль и раскладку.\n\n"
        "## Контракт акта", 1)
    assert new_step != text
    assert _report_rule_errors(new_step) != []
