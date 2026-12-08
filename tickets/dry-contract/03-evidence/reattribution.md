# 03-evidence — переатрибуция не-Готово plan-маркеров

Критерий К3.3 (Г3). Правило — «Ограничения» спеки: не-Готово
spec:-маркер на планы уходит к пункту «Готово» того же юнита
(переатрибуция доказательства); переклассификация в `invariant:` — только
решением оператора, в этом проходе не делалась.

Живой замер: 52 не-Готово маркера (в замере спеки — 51: критерий
`#готово,` с запятой — опечатка в маркере `harness-agnostic`, замер
счёл его Готово-маркером; живой счёт даёт 52). invariant: (223) и
target: (28) не переклассифицировались — форм не касались.

Правило выбора одного адреса: если маркер называл несколько пунктов
или решений, адрес — ведущий пункт прозы маркера; остальные названы в
колонке «основание».

Решение оператора 2026-12-08 (получено после ревью-панели): два маркера
`core-kb` — модуль `test_skill_kb_curate.py` и тест модели онтологии —
переклассифицированы в `invariant: I2`: пункта «Готово», который нёс бы
их утверждение, у юнита нет. Это единственные две переклассификации;
остальные 50 строк — переатрибуция доказательства к пункту «Готово».

| # | тест | было | стало | основание |
|---|---|---|---|---|
| 1 | test_baseline_standards.py::модуль | standards-autoship#решения | standards-autoship#Г4 | решения 8–9 (приоритет норм, базовые стандарты) — документ `baseline-standards.md` и его утверждение: Г4 |
| 2 | test_bundle_references.py::модуль | bundle-references#рамки | bundle-references#Г1 | секции стоят самостоятельно — свойство тех же `references/`, что вводит Г1 (иначе ссылка бандла не работает у потребителя) |
| 3 | test_bundle_references.py::test_bundle_files_carry_no_repo_paths | bundle-references#рамки | bundle-references#Г1 | то же утверждение в тесте ссылок: самостоятельность файлов `references/` — Г1 |
| 4 | test_pack_gates.py::модуль | standards-autoship#ограничения | standards-autoship#Г8 | исполнитель гейтов пака и его контур отказа — шаг механических гейтов ship, Г8 |
| 5 | test_pack_gates.py::test_usage_refusals_are_named | standards-autoship#ограничения | standards-autoship#Г8 | usage-ошибки исполнителя гейтов — контур Г8 |
| 6 | test_pack_gates.py::test_command_runs_without_shell_interpretation | standards-autoship#ограничения | standards-autoship#Г8 | команда гейта без shell-интерпретации — исполнение гейтов, Г8 |
| 7 | test_pack_gates.py::test_invalid_manifest_is_the_validator_refusal | standards-autoship#ограничения | standards-autoship#Г8 | невалидный манифест останавливает исполнение — контур Г8 |
| 8 | test_pack_gates.py::test_mixed_packs_refuse_before_any_gate_runs | standards-autoship#ограничения | standards-autoship#Г8 | отказ до исполнения на смеси паков — контур Г8 |
| 9 | test_review_roles.py::модуль | standards-autoship#решения | standards-autoship#Г13 | решение 3: регламент паков (стандарты, чек-листы ролей, конфиги гейтов как данные, имена `reviewer-<kontur>-<aspect>`) — регламент паков в `review-roles.md`, Г13 |
| 10 | test_review_roles.py::модуль | review-config#решения | review-config#Г8 | решение 11: роли базового набора с узкими чек-листами — носитель `review-roles.md`, Г8 |
| 11 | test_review_roles.py::test_reference_carries_the_base_set_role_contracts | review-config#решения | review-config#Г8 | то же: договор роли в справочнике — Г8 |
| 12 | test_review_roles.py::test_reference_carries_the_pack_rules | standards-autoship#решения | standards-autoship#Г13 | решение 3: пак несёт стандарты, чек-листы и конфиги гейтов как данные — регламент паков в `review-roles.md`, Г13 |
| 13 | test_skill_deliver.py::модуль | deliver#протокол-deliver | deliver#Г1 | полный протокол — текст бандла (Г1: «несёт протокол и текст коннектора»); исполнимость — Г3 |
| 14 | test_skill_deliver.py::модуль | deliver#контракт-акта | deliver#Г1 | контракт акта — текст коннектора в бандле (Г1); поля акта пишет протокол (Г3/Г6) |
| 15 | test_skill_deliver.py::модуль | deliver#решения | deliver#Г1 | решение 1 — носитель интента скилл и строка блока (Г1/Г2); решение 7 — коннектор (Г6); адрес один — ведущий пункт Г1 |
| 16 | test_skill_grilling.py::модуль | workflow-skills#ограничения | workflow-skills#Г1 | текст grilling — Г1; снятый строгий профиль — ветвь того же текста скилла |
| 17 | test_skill_grilling.py::test_autonomous_flag_is_out_of_scope_for_v1 | workflow-skills#решения | workflow-skills#Г1 | решение план-гейта «флаг отложен»: автономный режим вне рамок v1 — Г1 |
| 18 | test_skill_init.py::test_skill_is_a_discoverable_directory_bundle | core-kb#рамки | core-kb#Г5 | directory bundle с frontmatter — предпосылка видимости скилла в каталоге, Г5 |
| 19 | test_skill_init.py::test_block_is_verbatim_and_has_one_marker_pair | harness-agnostic#готово, | harness-agnostic#Г5 | опечатка критерия (`готово,`); маркер нёс два адреса планов: harness-agnostic Г5 и dsh-adaptation Г2 — раздвоен на два маркера |
| 20 | test_skill_init.py::test_harness_is_dsh_only | dsh-adaptation#решения | dsh-adaptation#Г2 | следствие 2: харнесс определяется инструментом хоста, без него init останавливается — раскладка init на DSH, Г2 |
| 21 | test_skill_init.py::test_bootstrap_carries_the_standard_layout | dsh-adaptation#решения | dsh-adaptation#Г2 | стандартная раскладка шести ролей пишется init — Г2 |
| 22 | test_skill_init.py::test_existing_config_is_untouched_and_a_new_role_is_a_named_gap | review-config#ограничения | review-config#Г3 | новая роль ядра при существующем конфиге — названный пропуск init, Г3 |
| 23 | test_skill_kb_curate.py::модуль | core-kb#рамки | `invariant: I2` | решение оператора 2026-12-08: утверждение (правила куратора и модель онтологии) не несёт ни один пункт «Готово» core-kb; форма `invariant: I2` (словарь типов) его несёт |
| 24 | test_skill_kb_curate.py::test_skill_is_a_discoverable_directory_bundle | core-kb#рамки | core-kb#Г5 | directory bundle с frontmatter — предпосылка видимости, Г5 |
| 25 | test_skill_kb_curate.py::test_invariant_table_is_exactly_the_core_set | core-kb#рамки | core-kb#Г4 | «I7 вне ядра» — утверждение Г4 о урезанном ядре |
| 26 | test_skill_kb_curate.py::test_ontology_resolves_overlapping_types_and_named_sources | core-kb#рамки | `invariant: I2` | решение оператора 2026-12-08: модель онтологии (строки типов, правило приоритета, относительные ссылки, словарь сервиса) не имеет пункта «Готово»; форма `invariant: I2` его несёт |
| 27 | test_skill_kb_search.py::модуль | core-kb#рамки | core-kb#Г5 | bundle `kb-search` с frontmatter — предпосылка видимости в каталоге, Г5 |
| 28 | test_skill_kb_search.py::модуль | core-kb#ограничения | core-kb#Г4 | «никаких inventory/serve/реестров» — Г4; frontmatter — условие видимости (Г5) |
| 29 | test_skill_kb_search.py::test_skill_is_a_discoverable_directory_bundle | core-kb#рамки | core-kb#Г5 | то же: bundle `kb-search` — Г5 |
| 30 | test_skill_kb_search.py::test_skill_names_the_kb_search_commands_and_json_contract | core-kb#цель | core-kb#Г2 | команды движка в temp-репо (index/search/map/stat/version, `--json`) — Г2 |
| 31 | test_skill_kb_search.py::test_skill_omits_a_forbidden_entity | core-kb#ограничения | core-kb#Г4 | запрет registry/inventory/serve/provenance — урезанное ядро, Г4 |
| 32 | test_skill_kb_search.py::test_stat_json_is_honest_about_the_scope_refusal | core-kb#рамки | core-kb#Г2 | `stat --json` в ветке отказа (пустой stdout, exit 2) — контракт Г2 |
| 33 | test_skill_onto_doc.py::модуль | onto-doc#ограничения | onto-doc#Г2 | перевод не пересказ, шаги оригинала — текст скилла в переводе, Г2 |
| 34 | test_skill_onto_doc.py::test_six_steps_of_the_original_in_the_original_order | onto-doc#ограничения | onto-doc#Г2 | шаги 1–6 оригинала в порядке оригинала — Г2 |
| 35 | test_skill_onto_doc.py::test_adaptations_are_limited_to_decision_two | onto-doc#решения-план-гейта | onto-doc#Г2 | решение 2 дословно: адаптации только из списка — Г2 |
| 36 | test_skill_onto_doc.py::test_principle_is_word_for_word | onto-doc#ограничения | onto-doc#Г2 | принцип оригинала дословно — Г2 |
| 37 | test_skill_ship.py::модуль | standards-autoship#решения | standards-autoship#Г8 | решения 10, 11, 15, 16 (автоприёмка, P3-триаж, политика маршрутов, гейт проекций) — ship-исполнитель, Г8 |
| 38 | test_skill_ship.py::модуль | review-config#ограничения | review-config#Г4 | один прогон панели, пропущенная роль названа — Г4 |
| 39 | test_skill_ship.py::test_sync_without_remote_is_honest | workflow-skills#ревизия-2026-11-23 | workflow-skills#Г3 | ревизия 2026-11-23 о готовности без remote — утверждение Г3 |
| 40 | test_skill_ship.py::test_remote_appearing_later_is_caught_up | workflow-skills#ревизия-2026-11-23 | workflow-skills#Г3 | догон при появлении remote — Г3 |
| 41 | test_skill_ship.py::test_auto_acceptance_on_the_green_contour | standards-autoship#решения | standards-autoship#Г8 | решение 10: автоприёмка на зелёном контуре — Г8 |
| 42 | test_skill_ship.py::test_question_form_survives_for_the_operator | standards-autoship#решения | standards-autoship#Г8 | решение 10: форма вопроса оператору при незакрытом — Г8 |
| 43 | test_skill_ship.py::test_reviewer_code_gets_standards_in_priority_order | standards-autoship#решения | standards-autoship#Г3 | решение 8: `reviewer-code` получает источники стандартов в порядке приоритета — дословно Г3 |
| 44 | test_skill_ship.py::test_unavailable_route_stops_the_pass | standards-autoship#решения | standards-autoship#Г8 | решение 15: недоступная пара останавливает проход, фолбэка нет — Г8 |
| 45 | test_skill_ship.py::test_projection_gate_holds_before_the_units_first_ship | standards-autoship#решения | standards-autoship#Г8 | решение 16: гейт проекций до первого ship — Г8 |
| 46 | test_skill_ship.py::test_panel_capacity_refusal_waits_for_a_slot | review-output#ограничения | review-output#Г4 | норма ёмкости `ACTIVATION_LIMIT_REACHED` — дословно Г4 |
| 47 | test_skill_ship.py::test_panel_aggregate_is_dry_and_verdict_stays_with_role | review-output#решения | review-output#Г2 | решение 6: сухой агрегат и вердикт роли — Г2 («Один отчёт») |
| 48 | test_skill_ship.py::test_panel_names_missing_roles | review-config#ограничения | review-config#Г4 | роль без секции в конфиге не запускается, названа пропуском — Г4 |
| 49 | test_ticket_criteria.py::модуль | formal-convergence#ограничения | formal-convergence#Г4 | валидатор проверяет форму юнита — Г4 |
| 50 | test_ticket_criteria.py::test_closure_without_artifact_names_zakrytie | formal-convergence#определения | formal-convergence#Г9 | машинное закрытие `--closure` требует артефакт — Г9 |
| 51 | test_ticket_criteria.py::test_closure_without_test_node_names_test_id | formal-convergence#определения | formal-convergence#Г4 | статическая разрешимость тест-ида — дословно Г4 |
| 52 | test_ticket_criteria.py::test_blockers_word_with_comment_is_no_edge | formal-convergence#определения | formal-convergence#Г4 | рёбра объявляет строка «Блокеры:» — разбор рёбер в `--check`, Г4 |

Вне `tests/` те же основания применены к двум маркерам поставляемых
валидаторов (`run_gates.py` — `#ограничения` → Г8, `validate_criteria.py`
— `#определения` → Г4); они не входят в счёт 52: гейт и замер спеки
читают `tests/`.

Итог: 52 маркера tests/ закрыты — 50 переатрибуцированы к пункту
«Готово» своего юнита, 2 переклассифицированы в `invariant: I2` решением
оператора 2026-12-08. Каждый адрес резолвится: валидатор
`test_spec_markers_use_gotovo_id` — 0 не-Г якорей на `docs/plans/`.
