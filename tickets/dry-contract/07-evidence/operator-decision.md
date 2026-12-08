# Решение оператора по Р5 — полный и частичный съём контракта

Дата: 2026-12-08. Тикет: [07-revision-mechanism.md](../07-revision-mechanism.md),
Г2. Спека: [dry-contract.md](../../../docs/plans/dry-contract.md),
«Ограничения»: расхождение корпуса Р5 решает оператор до правки скилла;
[00-projection-report.md](../00-projection-report.md) — Р5 названо
расхождением корпуса.

## Формулировка (вариант A)

- «Заменено.», называющая фрагмент, — частичный съём: фрагмент
  контрактом не является, спека остаётся в корпусе и читается по
  действующему тексту.
- Полный съём — `status: archived`/`deprecated`, `Superseded:`,
  `supersedes` в frontmatter спеки-замены (онтология I6) либо
  «Заменено.», объявляющая текст спеки историей.
- Корпус не правится; в скилле одно правило на два случая.

## Основание

Пометок вытеснения в корпусе четыре, и они уже двух видов:

| спека | пометка | вид | корпус |
|---|---|---|---|
| `review-slices` | `status: archived`, `Superseded:` | полный | вне корпуса |
| `entry-and-continuity` | «Заменено.», «Текст спеки остаётся историей» | полный | вне корпуса |
| `evidence-verification` | «Заменено.», назван дом чек-листа | частичный | в корпусе |
| `formal-convergence` | «Заменено.», назван новый дом носителя | частичный | в корпусе |

Классификация вычистки 05/06 совпадает с вариантом A:
[06-evidence/archived-preserved.md](../../06-evidence/archived-preserved.md)
держит вытесненными две спеки,
[05-evidence/basis-exclusions.md](../../05-evidence/basis-exclusions.md)
(«Механика вычистки», п. 10) сохраняет правило исключения вытесненного по
пометке и чистит остальные как живые. «Ограничения» спеки dry-contract
ссылаются на «Решение 1 formal-convergence в силе» — эта спека остаётся
в корпусе, что вариант B исключает.

## Носитель

`skills/critic/SKILL.md`, раздел «Первый проход»; якоря —
`tests/test_skill_critic.py::test_critic_reads_current_truth_no_addenda`
(К7.1) и
`tests/test_skill_critic.py::test_supersession_marks_preserved_and_distinguished`
(К7.2).