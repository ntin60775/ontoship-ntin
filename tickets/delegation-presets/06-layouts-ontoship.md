# 06 — «Раскладки Онтошип»: замечания приёмки

Блокеры: 05.

Зачем: замечания, накопленные приёмкой 02–05, не должны жить в
переписке. Панель получает имя «Раскладки Онтошип», перестаёт врать о
семействе и терять комментарии файла, запись защищается блокировкой, а
валидатор нарезки ловит дубли номеров тикетов.

## Демо-путь

Открыть сайдбар — пункт «Раскладки Онтошип»; таблица растянута по
ширине содержимого, правые списки не обрезаны; в панели сменить
провайдера и модель роли, семейство правится там же и не остаётся
старым; записать файл с комментариями из панели — комментарии на
месте; параллельная запись отвергнута блокировкой;
`validate_criteria.py --check` отвергает дубль номера тикета.

## Критерии приёмки

| ID | проверяет | артефакт | проверка | ожидание |
|---|---|---|---|---|
| К6.1 | Г6 | `tickets/delegation-presets/06-evidence/rename.png` | `probe tickets/delegation-presets/06-evidence/rename.png` | пункт сайдбара и заголовок страницы — «Раскладки Онтошип»; скриншот снят с живого стенда |
| К6.2 | Г6 | `tickets/delegation-presets/06-evidence/family.log` | `probe tickets/delegation-presets/06-evidence/family.log` | поле `family` редактируется в панели; смена провайдера или модели не оставляет старое семейство молча — либо правится вместе, либо отказ с требованием указать; проверка пула видит новое значение |
| К6.3 | Г6 | `tickets/delegation-presets/06-evidence/comments.log` | `probe tickets/delegation-presets/06-evidence/comments.log` | запись из панели сохраняет комментарии и форматирование файла, меняя только изменённые значения; round-trip файла с комментариями даёт побайтово тот же текст при отсутствии правок |
| К6.4 | Г6 | `tickets/delegation-presets/06-evidence/lock.log` | `probe tickets/delegation-presets/06-evidence/lock.log` | запись держит файловую блокировку от проверки хеша до переименования; параллельная запись отвергается внятной ошибкой, файл не портится |
| К6.5 | Г4 | `tickets/delegation-presets/06-evidence/validator.log` | `probe tickets/delegation-presets/06-evidence/validator.log` | `validate_criteria.py --check` отвергает два тикета с одним номером; в этом юните дублей нет — 001 и 01 сведены в один тикет 01 с одним evidence-каталогом |
| К6.7 | Г6 | `tickets/delegation-presets/06-evidence/width.png` | `probe tickets/delegation-presets/06-evidence/width.png` | контент растягивается по ширине содержимого: выпадающие списки и кнопки не обрезаются краем контейнера; при нехватке места — горизонтальная прокрутка, а не обрезка |
| К6.6 | Г10 | `tickets/delegation-presets/06-evidence/full-suite.log` | `probe tickets/delegation-presets/06-evidence/full-suite.log` | `npm --prefix plugins/dsh-ontoship test`, `python3 -m pytest -q` и `gitmark lint --strict` зелёные |

## Что не входит

Новые возможности панели сверх замечаний, перенос парка, смена
источника данных.
