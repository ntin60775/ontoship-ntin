# 01 — форма ask-вопроса во всех носителях, проверки и живая проба

Блокеры: нет.
Статус: влит 15.12.2026.

**Спека:** [docs/plans/ask-question-readability.md](../../docs/plans/ask-question-readability.md)

**Что построить:** один срез вводит жанр ask-вопроса в
`docs/reference/text-style.md`, одинаковый блок «Форма ask-вопроса» в шесть
скиллов (grilling, to-tickets, critic, deliver, ship, pack), строку в
`AGENTS.md` и проверки. Срезанные старые лимиты снимаются, фразы сути
сохраняются; новая форма проводящего вопроса проверяется живой пробой
четырёх замороженных вопросов; ишью 8 закрывается после зелёного контура.

## Демо-путь

После среза: `docs/reference/text-style.md` несёт жанр «ask-вопрос»; шесть
скиллов держат дословно одинаковый блок и указатель; `AGENTS.md` несёт
строку о жанре; `python3 -m pytest tests/test_ask_form_sync.py
tests/test_canon_sync.py tests/test_bundle_references.py -q` зелёный;
полный `pytest tests/ -q` и `lint --strict` зелёные; живая проба
четырёх вопросов из `00-probe-questions.md` пройдена; ишью 8 и строка индекса
закрыты.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К1.1 | Г1 | `tickets/ask-question-readability/01-evidence/g1-genre.log` | `pytest tests/test_ask_form_sync.py::test_genre_section_and_old_limits` | тест зелёный: раздел «Жанр ask-вопроса» в `text-style.md` держит якоря; старые лимиты отсутствуют в каноне и зеркале с нормализацией переносов; на базе тест падает; remove-/replace-мутации краснят; отметка о прочтении раздела — в evidence |
| К1.2 | Г1 | `tickets/ask-question-readability/01-evidence/g1-parity.log` | `pytest tests/test_canon_sync.py::test_anchor_in_every_carrier` | новый якорь жанра в `METHOD_ANCHORS`; канон и зеркало держат его; на базе якоря нет — тест падает |
| К1.3 | Г2 | `tickets/ask-question-readability/01-evidence/g2-blocks.log` | `pytest tests/test_ask_form_sync.py::test_six_skill_blocks_and_pointers` | блок одинаков в шести скиллах; указатель есть в каждом месте с ask-вопросом, кроме закреплённого пункта «План-гейт» и формы сверки понимания; на базе тест падает; удаление указателя краснит |
| К1.4 | Г2 | `tickets/ask-question-readability/01-evidence/g2-docs.log` | `pytest tests/test_ask_form_sync.py::test_blocks_have_no_docs_paths` | в блоке шести скиллов и в ссылке зеркала нет пути `docs/`; вставка `docs/reference/text-style.md` краснит; блок самодостаточен |
| К1.5 | Г3 | `tickets/ask-question-readability/01-evidence/g3-agents.log` | `pytest tests/test_ask_form_sync.py::test_agents_digest_line` | в `AGENTS.md`, раздел «Форма», есть якорь «жанр ask-вопроса»; на базе тест падает |
| К1.6 | Г4 | `tickets/ask-question-readability/01-evidence/g4-anchors.log` | `pytest tests/test_ask_form_sync.py::test_old_limits_gone_and_core_anchors_kept` | старые лимиты сняты в скиллах; фразы сути сохранены; на базе тест падает; мутации краснят |
| К1.7 | Г4 | `tickets/ask-question-readability/01-evidence/g4-contour.log` | `probe tickets/ask-question-readability/01-evidence/g4-contour.log` | полный `python3 -m pytest tests/ -q` зелёный; `python3 skills/kb-search/gitmark.py index` выполнен; `lint --strict` чист; `test_canon_sync.py` и `test_bundle_references.py` зелёные |
| К1.8 | Г4 | `tickets/ask-question-readability/01-evidence/g4-mutation.log` | `pytest tests/test_skill_to_tickets.py::test_contract_check_can_fail` | мутационная проба переписана на новый литерал «одно решение» и краснит при удалении нового лимита; тест зелёный |
| К1.9 | Г5 | `tickets/ask-question-readability/01-evidence/g5-probe.md` | `probe tickets/ask-question-readability/01-evidence/g5-probe.md` | четыре вопроса версии 1 из `00-probe-questions.md` (или версии 2 после повтора) поняты свежим читателем без переспроса; роль `mechanic`; не более двух проходов; версии вопросов (при повторе обе) и ответы — в evidence |
| К1.10 | Г6 | `tickets/ask-question-readability/01-evidence/g6-issue.log` | `probe tickets/ask-question-readability/01-evidence/g6-issue.log` | `issues/08-ask-question-readability.md` и строка индекса — `closed`; тело ссылается на юнит и спеку |

## Разбор расхождений

Ожидание/факт: живая проба версии 1 дала переспросы по вопросам 1, 3 и 4 —
термины «срез», «роль», «досье», «жанр спеки», «запись версии» и «корпус
потребителя» читателю незнакомы. Вопросы переписаны простыми словами
(версия 2), второй проход свежим читателем прошёл без переспроса; предел
двух проходов не превышен. В спеке «на трёх представителях» — три вида
ask-вопроса (приёмка среза, снятие устаревших правил, сверка понимания),
вопросов при этом четыре; в тикете «трёх» исправлено на «четырёх».
Остальные критерии без расхождений ожидания и факта.

## Ревью-панель

Панель: reviewer-spec → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-tests → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-code → cash-latest-high (deepseek-account/deepseek-flash), high; reviewer-kb → q38 (qwen-token-plan/qwen3.8-flash), xhigh.

P1/P2 закрыты правками этого прохода; P3 вне носителей тикета — ишью 22;
остальные P3 исправлены в этом проходе.
