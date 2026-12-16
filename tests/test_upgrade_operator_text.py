"""The operator-text-rule transition package (operator-text ticket 03).

spec: docs/plans/operator-text.md#Г5 — пакет вида migrate обновляет
      управляемый блок AGENTS.md под правило текста оператору и удаляет
      старый файл message-form.md у потребителя
"""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PACKAGE = REPO / "upgrade" / "packages" / "operator-text-rule"
SCRIPT = PACKAGE / "apply.sh"
MANIFEST = PACKAGE / "manifest.yaml"
BEGIN = "<!-- BEGIN ontoship -->"
END = "<!-- END ontoship -->"
OLD_REL = Path(".agents") / "skills" / "ship" / "references" / "message-form.md"


def _template() -> str:
    text = (REPO / "skills" / "init" / "SKILL.md").read_text("utf-8")
    match = re.search(r"^````markdown\n(.*?)^````$", text,
                      re.MULTILINE | re.DOTALL)
    assert match, "the init block template is missing"
    return match.group(1)


def _run(consumer: Path, mode: str) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ, UPGRADE_PRODUCER=str(REPO),
               UPGRADE_CONSUMER=str(consumer))
    return subprocess.run(["bash", str(SCRIPT), mode, str(consumer)],
                          capture_output=True, text=True, env=env)


def _consumer(root: Path) -> Path:
    old_form = root / OLD_REL
    old_form.parent.mkdir(parents=True)
    old_form.write_text("старая форма\n", encoding="utf-8")
    agents = root / "AGENTS.md"
    agents.write_text(
        f"{BEGIN}\n## Старое правило\nстарый текст\n{END}\n\n# Проект\n",
        encoding="utf-8")
    return agents


def test_manifest_is_a_migrate_package_with_run_and_check():
    """spec: docs/plans/operator-text.md#Г5 — manifest вида migrate с шагами
    migrate и check; evidence — собственный скрипт пакета."""
    text = MANIFEST.read_text("utf-8")
    for needle in ("id: operator-text-rule", "kind: migrate",
                   'apply.sh" migrate', 'apply.sh" check',
                   "evidence: upgrade/packages/operator-text-rule/apply.sh"):
        assert needle in text, needle


def test_migrate_updates_block_and_removes_the_old_form(tmp_path: Path):
    """spec: docs/plans/operator-text.md#Г5 — блок AGENTS.md становится
    шаблоном init, старый файл формы исчезает; повтор — no-op."""
    consumer = tmp_path / "consumer"
    agents = _consumer(consumer)
    template = _template()

    before = _run(consumer, "check")
    assert before.returncode == 1, before.stderr
    assert "message-form.md" in before.stderr or "шаблону" in before.stderr

    migrated = _run(consumer, "migrate")
    assert migrated.returncode == 0, migrated.stderr
    assert agents.read_text("utf-8") == template + "\n# Проект\n"
    assert not (consumer / OLD_REL).exists()
    assert _run(consumer, "check").returncode == 0

    after = agents.read_text("utf-8")
    repeated = _run(consumer, "migrate")
    assert repeated.returncode == 0, repeated.stderr
    assert agents.read_text("utf-8") == after
    assert "блок уже равен шаблону" in repeated.stdout

    old_form = consumer / OLD_REL
    old_form.parent.mkdir(parents=True, exist_ok=True)
    old_form.write_text("старая форма\n", encoding="utf-8")
    stale = _run(consumer, "check")
    assert stale.returncode == 1
    assert "старый файл формы на месте" in stale.stderr


def test_migrate_refuses_to_delete_a_file_of_a_linked_skill(tmp_path: Path):
    """invariant: docs/plans/operator-text.md#ограничения — связанный скилл
    принадлежит чекауту продюсера; пакет не удаляет его файл."""
    source = tmp_path / "source" / "ship" / "references"
    source.mkdir(parents=True)
    (source / "message-form.md").write_text("старая форма\n", encoding="utf-8")
    consumer = tmp_path / "consumer"
    (consumer / ".agents" / "skills").mkdir(parents=True)
    (consumer / ".agents" / "skills" / "ship").symlink_to(source.parent)
    agents = consumer / "AGENTS.md"
    agents.write_text(f"{BEGIN}\nстарый текст\n{END}\n", encoding="utf-8")

    result = _run(consumer, "migrate")
    assert result.returncode == 2, result.stdout + result.stderr
    assert "связанном скилле" in result.stderr
    assert (source / "message-form.md").read_text("utf-8") == "старая форма\n"
    assert agents.read_text("utf-8") == f"{BEGIN}\nстарый текст\n{END}\n"
    assert _run(consumer, "check").returncode == 1
