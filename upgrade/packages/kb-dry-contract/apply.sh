#!/usr/bin/env bash
# Пакет kb-dry-contract: жанр спеки, адреса трассировки, вычистка хроники.
#
# usage: apply.sh <corpus|scan> <consumer>
#
# corpus — что предстоит перевести: закрытые спеки (`unit: done`), маркеры
#          старого жанра в каждой (дата в теле, `## Ревизия`/`## Тикеты`,
#          раздел вне жанра, процессное состояние в «Готово», пункт без
#          Г-ID) и не-Г адреса `spec: docs/plans/...` живого корпуса.
#          Печатает список и выходит 0: это вход брифа, а не вердикт.
# scan   — тот же разбор как вердикт: находки в stderr, код 1, если работа
#          есть; код 0 — приводить нечего (это же условие применимости
#          пакета); код 2 — разбор не выполнен. Отказ разбора не равен
#          «чисто»: предикат применимости на код 2 срабатывает, и шаг
#          `corpus` называет причину.
set -euo pipefail

readonly head_re='^## (Цель|Готово|Рамки|Ограничения|Контекст|Решения).*$'
readonly date_re='[0-9]{4}-[0-9]{2}-[0-9]{2}'
readonly item_re='^[-*][[:space:]]'
readonly id_re='Г[0-9]+'
# Предикат процессного состояния — тот же, что у валидатора критериев
# (`skills/to-tickets/validate_criteria.py`, PROCESS_STATE_RE/QUOTED_RE):
# упоминание правила в «ёлочках» строкой доказательства не считается.
readonly state_re='принят[аоы]?|исполнение (впереди|в работе)|включается после|следующий шаг|нарезка (пройдена|впереди|позади)|гейт пройден'
readonly address_re='spec:[[:space:]]*docs/plans/[^#[:space:]]+#[^[:space:]]+'

findings=()
add() { findings+=("$1: $2"); }

die() { printf 'kb-dry-contract: %s\n' "$*" >&2; exit 2; }

# frontmatter_field печатает значение поля из первого YAML-блока.
frontmatter_field() {
  local file=$1 field=$2
  awk -v field="$field" '
    BEGIN { block = 0 }
    /^---$/ { block++; next }
    block == 1 {
      split($0, parts, ":")
      if (parts[1] == field) {
        sub(/^[^:]*:[[:space:]]*/, "")
        print
        exit
      }
    }
  ' "$file"
}

# body печатает документ без frontmatter.
body() {
  awk 'BEGIN { block = 0 } /^---$/ { block++; next } block >= 2 { print }' "$1"
}

# gotovo печатает раздел «Готово» до следующего `## `.
gotovo() {
  awk '
    BEGIN { inside = 0 }
    /^## Готово[[:space:]]*$/ { inside = 1; next }
    inside && /^## / { exit }
    inside { print }
  ' "$1"
}

# scan_spec разбирает одну закрытую спеку. clean=false — вытесненные и
# архивные: им ставятся только Г-ID, текст не переписывается (проза 4.1–4.2).
scan_spec() {
  local file=$1 rel=$2 clean=$3 text item count=0 hits line
  if ! grep -qE '^## Готово[[:space:]]*$' "$file"; then
    add "$rel" "нет раздела «Готово»"
  else
    while IFS= read -r item; do
      count=$((count + 1))
      [[ $item =~ $id_re ]] && continue
      add "$rel" "пункт «Готово» без Г-ID: ${item:0:60}"
    done < <(gotovo "$file" | grep -E -- "$item_re" || true)
    ((count > 0)) || add "$rel" "раздел «Готово» без пунктов"
  fi

  hits=$(gotovo "$file" | sed -E 's/«[^»]*»//g' \
    | grep -inE -- "$state_re" | head -1 || true)
  if [[ -n $hits ]]; then
    add "$rel" "процессное состояние в «Готово» (строка ${hits%%:*}): ${hits#*:}"
  fi

  [[ $clean == true ]] || return 0
  text=$(body "$file") || die "разбор не выполнен: $rel"

  while IFS= read -r line; do
    add "$rel" "дата в теле (строка ${line%%:*}): ${line#*:}"
  done < <(printf '%s\n' "$text" | grep -nE -- "$date_re" | head -5 || true)

  while IFS= read -r line; do
    add "$rel" "раздел вне жанра: $line"
  done < <(printf '%s\n' "$text" \
    | grep -E '^## ' | grep -vE -- "$head_re" | cut -c1-70 || true)

  hits=$(printf '%s\n' "$text" | grep -cE '^## (Ревизия|Тикеты)' || true)
  ((hits == 0)) || add "$rel" "раздел хроники: Ревизия/Тикеты — $hits"
}

# scan_addresses проверяет живой корпус трассировки: адрес — пункт «Готово»
# своей спеки, а не секция. Исторические трекеры (`tickets/`, `.scratch/`)
# — записи прошлых прогонов, они адресов не считают (проза 4.3).
scan_addresses() {
  local consumer=$1 hit file rest line spec anchor target n
  local -a hits=()
  mapfile -t hits < <(grep -RnoE \
    --include='*.py' --include='*.md' --include='*.go' --include='*.sh' \
    --exclude-dir=.git --exclude-dir=.agents --exclude-dir=.gitmark \
    --exclude-dir=tickets --exclude-dir=.scratch --exclude-dir=vendor \
    -- "$address_re" "$consumer" || true)
  for hit in "${hits[@]}"; do
    file=${hit%%:*}
    rest=${hit#*:}
    line=${rest%%:*}
    spec=${rest#*:}
    file=${file#"$consumer"/}
    anchor=${spec##*#}
    [[ $anchor == *'<'* ]] && continue
    if [[ ! $anchor =~ ^Г([0-9]+)$ ]]; then
      add "$file:$line" "адрес не на пункт «Готово»: #$anchor"
      continue
    fi
    n=${BASH_REMATCH[1]}
    target=${spec#*docs/plans/}
    target=${target%%#*}
    if [[ ! -f $consumer/docs/plans/$target ]]; then
      add "$file:$line" "адрес ведёт на отсутствующий план: docs/plans/$target"
    elif ! grep -qE -- "(^|[^0-9])Г$n([^0-9]|$)" "$consumer/docs/plans/$target"; then
      add "$file:$line" "адрес #Г$n не найден в docs/plans/$target"
    fi
  done
}

# collect разбирает корпус потребителя; отсутствие KB — не находка, но и не
# прочитанный корпус: corpus это называет, scan выходит 0 только с названной
# причиной.
collect() {
  local consumer=$1 file rel unit status clean closed=0
  if [[ ! -d $consumer/docs/plans ]]; then
    printf 'KB нет: docs/plans не найден — переводить нечего\n'
    return 0
  fi
  while IFS= read -r -d '' file; do
    unit=$(frontmatter_field "$file" unit)
    [[ $unit == done ]] || continue
    status=$(frontmatter_field "$file" status)
    rel=${file#"$consumer"/}
    clean=true
    case $status in archived | deprecated) clean=false ;; esac
    # Вытеснение заменяет контракт документа целиком: текст остаётся
    # историей, ставятся только Г-ID и адреса (проза 4.1–4.3).
    if grep -qE '^> (\*\*Заменено\.\*\*|Superseded:)' "$file"; then
      clean=false
    fi
    closed=$((closed + 1))
    scan_spec "$file" "$rel" "$clean"
  done < <(find "$consumer/docs/plans" -maxdepth 1 -type f -name '*.md' -print0)
  printf 'корпус: закрытых спек %d\n' "$closed"
  scan_addresses "$consumer"
}

report() {
  local consumer=$1 entry
  collect "$consumer"
  if ((${#findings[@]} == 0)); then
    printf 'start: приводить нечего — жанр, адреса и Г-ID в порядке\n'
    return 0
  fi
  printf 'находок: %d\n' "${#findings[@]}"
  for entry in "${findings[@]}"; do
    printf 'находка: %s\n' "$entry"
  done
}

verdict() {
  local consumer=$1 entry
  collect "$consumer"
  ((${#findings[@]} == 0)) && return 0
  for entry in "${findings[@]}"; do
    printf 'kb-dry-contract: %s\n' "$entry" >&2
  done
  return 1
}

main() {
  local action=${1:-} consumer=${2:-}
  [[ -n $action && -n $consumer ]] || die "usage: apply.sh <corpus|scan> <consumer>"
  [[ -d $consumer ]] || die "нет каталога потребителя: $consumer"
  case $action in
    corpus) report "$consumer" ;;
    scan) verdict "$consumer" ;;
    *) die "неизвестное действие $action (want corpus или scan)" ;;
  esac
}

main "$@"
