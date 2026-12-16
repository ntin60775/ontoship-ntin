#!/usr/bin/env bash
# Пакет roles-layout: проектный реестр ролей снимается; живой файл хоста —
# единственный источник раскладок. Матрица — только шаблон первого старта.
#
# usage: apply.sh <check|equal|copy|seed> <consumer>
#
# check  — проверяет живой файл (или шаблон, когда файла нет) по инвариантам
#          пакета и печатает отчёт roles_check по этому файлу.
# equal  — 0, когда проектного реестра ролей нет: мигрировать нечего.
# copy   — именованные копии живого файла и реестра до миграции.
# seed   — ничего не меняет в существующем живом файле; при его отсутствии
#          проверяет шаблон и засевает файл; затем снимает реестр ролей.
set -euo pipefail

readonly template_rel=plugins/dsh-ontoship/layouts.example.yaml
readonly roles_rel=skills/init/roles.py
readonly registry_rel=.agents/config.toml

# parse — YAML файла раскладки в записи: L(раскладка), A(active),
# P(pool), U(purpose), R(роль), T(маршрут), V(поле маршрута).
readonly parse='
function trim(s) { sub(/^[[:space:]]+/, "", s); sub(/[[:space:]]+$/, "", s); return s }
function indent(s) { match(s, /^ */); return RLENGTH }
function value(s,   v) {
  v = s; sub(/^[^:]*:[[:space:]]*/, "", v); v = trim(v)
  sub(/^"/, "", v); sub(/"$/, "", v)
  return v
}
BEGIN { section = ""; layout = ""; roles_indent = -1; route = "" }
{
  line = $0
  if (line ~ /^[[:space:]]*(#|$)/) next
  if (line ~ /^[a-zA-Z_]/) {
    section = line; sub(/:.*/, "", section)
    layout = ""; roles_indent = -1; route = ""
    next
  }
  if (section == "peak_windows") next
  if (section == "routes") {
    if (line ~ /^[[:space:]]*-[[:space:]]*name:/) {
      route = value(line)
      printf "T\t%s\n", route
      next
    }
    if (route != "" && line ~ /^[[:space:]]*(provider|model|effort|family|peak|peak_target|peak_windows):/) {
      printf "V\t%s\t%s\t%s\n", route, trim(substr(line, 1, index(line, ":") - 1)), value(line)
    }
    next
  }
  if (section != "layouts") next
  depth = indent(line)
  if (line ~ /^[[:space:]]*-[[:space:]]*name:/) {
    layout = value(line)
    roles_indent = -1
    printf "L\t%s\n", layout
    next
  }
  if (layout == "") next
  if (line ~ /^[[:space:]]*roles:[[:space:]]*$/) { roles_indent = depth; next }
  if (roles_indent >= 0 && depth > roles_indent) {
    printf "R\t%s\t%s\t%s\n", layout, trim(substr(line, 1, index(line, ":") - 1)), value(line)
    next
  }
  roles_indent = -1
  if (line ~ /^[[:space:]]*active:/)  { printf "A\t%s\t%s\n", layout, value(line); next }
  if (line ~ /^[[:space:]]*pool:/)    { printf "P\t%s\t%s\n", layout, value(line); next }
  if (line ~ /^[[:space:]]*purpose:/) {
    v = value(line)
    gsub(/\\"/, "\"", v); gsub(/\\\\/, "\\", v)
    printf "U\t%s\t%s\n", layout, v
    next
  }
}
'

declare -A f_active=() f_pool=() f_purpose=() f_role=() f_roles_of=() f_route_of=()
declare -a f_layouts=() f_routes=()

consumer=""
template=""
roles_file=""
home=""
live=""
registry=""
state=""

die() { printf 'roles-layout: %s\n' "$*" >&2; exit 1; }

clear_parsed() {
  f_active=(); f_pool=(); f_purpose=(); f_role=(); f_roles_of=(); f_route_of=()
  f_layouts=(); f_routes=()
}

# parse_file <file>: записи файла в f_*.
parse_file() {
  local file=$1 kind a b c
  [[ -f $file ]] || die "файл раскладки не найден: $file"
  clear_parsed
  while IFS=$'\t' read -r kind a b c; do
    case $kind in
      L) f_layouts+=("$a"); f_roles_of[$a]="" ;;
      T) f_routes+=("$a") ;;
      A) f_active[$a]=$b ;;
      P) f_pool[$a]=$b ;;
      U) f_purpose[$a]=$b ;;
      R) f_role[$a/$b]=$c; f_roles_of[$a]+="$b"$'\n' ;;
      V) case $b in
           provider|model|effort) f_route_of[$a/$b]=$c ;;
         esac ;;
    esac
  done < <(awk "$parse" "$file")
}

# core_roles печатает роли ядра из машинного источника.
core_roles() {
  [[ -f $roles_file ]] || die "нет реестра ролей ядра: $roles_file"
  awk '/^CORE_ROLES *= *\(/,/\)/' "$roles_file" |
    grep -oE '"[a-z0-9][a-z0-9-]*"' | tr -d '"' ||
    die "роли ядра не прочитаны: $roles_file"
}

in_list() {
  local needle=$1 item
  shift
  for item in "$@"; do
    [[ $item == "$needle" ]] && return 0
  done
  return 1
}

# validate_parsed <file> — инварианты пакета: одна активная раскладка,
# одинаковый набор ролей, объявленные маршруты, покрытие ролей ядра.
validate_parsed() {
  local file=$1 name role route key active_count=0
  local -a reference=() difference=() core=()
  (( ${#f_layouts[@]} > 0 )) || die "файл раскладки без раскладок: $file"
  for name in "${f_layouts[@]}"; do
    [[ ${f_active[$name]:-false} == true ]] && active_count=$((active_count + 1))
  done
  (( active_count == 1 )) ||
    die "файл раскладки: активных раскладок $active_count, нужна ровно одна: $file"
  name=${f_layouts[0]}
  for role in ${f_roles_of[$name]}; do reference+=("$role"); done
  for name in "${f_layouts[@]:1}"; do
    difference=()
    for role in ${f_roles_of[$name]}; do
      in_list "$role" "${reference[@]}" || difference+=("$role")
    done
    (( ${#difference[@]} == 0 )) ||
      die "файл раскладки: набор ролей раскладок разный ($name:+${difference[*]}): $file"
    difference=()
    for role in "${reference[@]}"; do
      in_list "$role" ${f_roles_of[$name]} || difference+=("$role")
    done
    (( ${#difference[@]} == 0 )) ||
      die "файл раскладки: набор ролей раскладок разный ($name:-${difference[*]}): $file"
  done
  for name in "${f_layouts[@]}"; do
    for role in ${f_roles_of[$name]}; do
      key=$name/$role
      route=${f_role[$key]:-}
      [[ -n $route && $route != null ]] ||
        die "файл раскладки: $name, роль $role без маршрута: $file"
      in_list "$route" "${f_routes[@]}" ||
        die "файл раскладки: $name, роль $role ведёт на незаявленный маршрут $route: $file"
    done
  done
  mapfile -t core < <(core_roles)
  (( ${#core[@]} > 0 )) || die "роли ядра пусты: $roles_file"
  for name in "${f_layouts[@]}"; do
    for role in "${core[@]}"; do
      key=$name/$role
      [[ -n ${f_role[$key]:-} ]] ||
        die "файл раскладки: $name не покрывает роль ядра $role: $file"
    done
  done
}

# report_from <file> <label> печатает отчёт покрытия файла в форме roles_check.
report_from() {
  local file=$1 label=$2 name role route active="" pool=""
  for name in "${f_layouts[@]}"; do
    [[ ${f_active[$name]:-false} == true ]] && active=$name
  done
  [[ -n $active ]] || die "файл раскладки: нет активной раскладки: $file"
  pool=${f_pool[$active]:-}
  pool=${pool#[}; pool=${pool%]}
  [[ -n $pool ]] || pool="?"
  printf 'roles_check: раскладка %s — отчёт пакета roles-layout по файлу %s\n' \
    "$active" "$label"
  printf 'layout: %s\n' "$active"
  printf 'pool: %s\n' "$pool"
  printf 'roles:\n'
  for role in $(printf '%s\n' ${f_roles_of[$active]} | sort); do
    route=${f_role[$active/$role]}
    printf '  %s -> %s (%s/%s, %s)\n' "$role" "$route" \
      "${f_route_of[$route/provider]:-?}" "${f_route_of[$route/model]:-?}" \
      "${f_route_of[$route/effort]:-?}"
  done
  printf 'gaps: none\n'
}

action_check() {
  if [[ -f $live ]]; then
    parse_file "$live"
    validate_parsed "$live"
    report_from "$live" "$live"
  else
    [[ -f $template ]] || die "шаблон не найден: $template"
    parse_file "$template"
    validate_parsed "$template"
    report_from "$template" "$template"
    printf 'live: файла нет — будет засеян шаблоном: %s\n' "$live"
  fi
}

action_equal() {
  [[ ! -f $registry ]]
}

# unique_name: занятое имя копии получает суффикс -2, -3.
unique_name() {
  local base=$1 candidate=$1 n=2
  while [[ -e $candidate ]]; do
    candidate=$base-$n
    n=$((n + 1))
  done
  printf '%s\n' "$candidate"
}

action_copy() {
  local stamp dest copied=0
  stamp=$(date -u +%Y%m%dT%H%M%SZ) || die "дата копии не получена"
  mkdir -p -- "$state" || die "каталог копий не создан: $state"
  if [[ -f $live ]]; then
    dest=$(unique_name "$state/layouts.$stamp.yaml")
    cp -p -- "$live" "$dest" || die "копия раскладки не снята: $dest"
    printf 'copied раскладка: %s\n' "$dest"
    printf 'artifact: %s\n' "$dest"
    copied=1
  fi
  if [[ -f $registry ]]; then
    dest=$(unique_name "$state/$(basename -- "$consumer").config.toml.$stamp.toml")
    cp -p -- "$registry" "$dest" || die "копия реестра ролей не снята: $dest"
    printf 'copied реестр ролей: %s\n' "$dest"
    printf 'artifact: %s\n' "$dest"
    copied=1
  fi
  if (( copied == 0 )); then
    printf 'copy: снимать нечего — ни раскладки хоста, ни реестра ролей\n'
  fi
}

action_seed() {
  if [[ ! -f $registry && ! -f $live ]]; then
    printf 'seed: ни реестра ролей, ни живого файла — засев не нужен\n'
    return 0
  fi
  if [[ -f $live ]]; then
    parse_file "$live"
    validate_parsed "$live"
    printf 'seed: живой файл — источник, не меняется: %s\n' "$live"
  else
    [[ -f $template ]] || die "шаблон не найден: $template"
    parse_file "$template"
    validate_parsed "$template"
    mkdir -p -- "$(dirname -- "$live")" ||
      die "каталог раскладки не создан: $(dirname -- "$live")"
    # Раскладка — один файл на машину и данные вне git: два прогона на разных
    # проектах одной машины не должны перемежать запись.
    exec 9>"$(dirname -- "$live")/.layouts.lock" ||
      die "замок раскладки не открыт"
    flock -w 10 9 || die "замок раскладки занят: $(dirname -- "$live")/.layouts.lock"
    if [[ -f $live ]]; then
      parse_file "$live"
      validate_parsed "$live"
      printf 'seed: живой файл появился, не меняется: %s\n' "$live"
    else
      cp -- "$template" "$live.tmp" && mv -- "$live.tmp" "$live" ||
        die "раскладка не записана: $live"
      printf 'seeded %s: шаблон первого старта\n' "$live"
    fi
  fi
  if [[ -f $registry ]]; then
    rm -- "$registry" || die "реестр ролей не снят: $registry"
    printf 'removed %s: реестр ролей снят\n' "$registry_rel"
  else
    printf 'registry: реестра ролей нет — снимать нечего\n'
  fi
  parse_file "$live"
  validate_parsed "$live"
  report_from "$live" "$live"
}

main() {
  local action=${1:-}
  consumer=${2:-}
  [[ -n $action && -n $consumer ]] ||
    die "usage: apply.sh <check|equal|copy|seed> <consumer>"
  [[ -d $consumer ]] || die "нет каталога потребителя: $consumer"
  consumer=$(cd -- "$consumer" && pwd -P)
  template=${UPGRADE_PRODUCER:?не задан UPGRADE_PRODUCER}/$template_rel
  roles_file=$UPGRADE_PRODUCER/$roles_rel
  home=${DSH_HOME:-${HOME:+$HOME/.dsh}}
  [[ -n $home ]] || die "не задан DSH_HOME и пуст HOME"
  live=$home/ontoship/layouts.yaml
  state=$home/state/ontoship
  registry=$consumer/$registry_rel
  case $action in
    check) action_check ;;
    equal) action_equal ;;
    copy) action_copy ;;
    seed) action_seed ;;
    *) die "неизвестное действие $action (want check, equal, copy или seed)" ;;
  esac
}

main "$@"
