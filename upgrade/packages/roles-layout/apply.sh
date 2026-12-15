#!/usr/bin/env bash
# Пакет roles-layout: реестр ролей проекта превращается в раскладку хоста,
# раскладка приводится к матрице целевой версии, реестр снимается.
#
# usage: apply.sh <check|equal|copy|seed> <consumer>
#
# check  — сверка матрицы целевой версии и живого файла: роли ядра покрыты в
#          каждой раскладке, набор ролей одинаков, `crisis-dry` нет, окна
#          пика на месте; печатает отчёт `roles_check` по целевому файлу и
#          список расхождений. Неразрешимое живое состояние — отказ шага.
# equal  — код 0, когда живая раскладка уже равна результату приведения
#          (менять нечего); любой другой исход — «не равна»: пакет применим,
#          причину назовут шаги. Это предикат применимости.
# copy   — именованные копии файлов вне git до правки: раскладка хоста и
#          реестр ролей проекта. Имя копии печатается строкой `artifact:` и
#          попадает в журнал прогона; откат идёт только из копии.
# seed   — пишет раскладку, равную матрице, переносит из живого файла
#          `active` и `purpose` раскладок и роли вне матрицы (роли паков:
#          маршрут обязан быть в матрице), снимает реестр ролей.
#
# Матрица — единственный источник маршрутов, уровней, пула и окон пика:
# значения живого файла с ней не спорят. Раскладка вне матрицы, кроме
# снимаемой по имени `crisis-dry`, и роль вне матрицы с маршрутом вне
# матрицы — отказ с названной причиной, а не тихая правка или догадка.
set -euo pipefail

readonly matrix_rel=plugins/dsh-ontoship/layouts.example.yaml
readonly roles_rel=skills/init/roles.py
readonly retired_layout=crisis-dry
readonly registry_rel=.agents/config.toml

# parse — YAML раскладки в записи: L(раскладка), A(active), P(pool),
# U(purpose), R(роль), T(маршрут), V(поле маршрута), W(окно пика).
# Файл плоский и пишется плагином с отступом в два пробела; незнакомые поля
# вне ролей и маршрутов пропускаются, роль без маршрута отказом шага.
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
  if (section == "peak_windows") {
    if (line ~ /^[[:space:]]*-[[:space:]]*name:/) printf "W\t%s\n", value(line)
    next
  }
  if (section == "routes") {
    if (line ~ /^[[:space:]]*-[[:space:]]*name:/) {
      route = value(line)
      printf "T\t%s\n", route
      next
    }
    if (route != "" && line ~ /^[[:space:]]*(provider|model|effort|family|peak|peak_target|peak_windows):/)
      printf "V\t%s\t%s\t%s\n", route, trim(substr(line, 1, index(line, ":") - 1)), value(line)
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

declare -A m_active m_pool m_purpose m_role m_roles_of m_route_of
declare -a m_layouts=() m_routes=() m_windows=()
declare -A l_active l_pool l_purpose l_role l_roles_of
declare -a l_layouts=()
declare -a carried=()

consumer=""
matrix=""
roles_file=""
home=""
live=""
registry=""
state=""

die() { printf 'roles-layout: %s\n' "$*" >&2; exit 1; }

# parse_into <file> <m|l>: записи файла в массивы матрицы или живого файла.
parse_into() {
  local file=$1 side=$2 kind a b c
  [[ -f $file ]] || die "файл раскладки не найден: $file"
  while IFS=$'\t' read -r kind a b c; do
    case $kind in
      L) if [[ $side == m ]]; then
           m_layouts+=("$a"); m_roles_of[$a]=""
         else
           l_layouts+=("$a"); l_roles_of[$a]=""
         fi ;;
      A) if [[ $side == m ]]; then m_active[$a]=$b; else l_active[$a]=$b; fi ;;
      P) if [[ $side == m ]]; then m_pool[$a]=$b; else l_pool[$a]=$b; fi ;;
      U) if [[ $side == m ]]; then m_purpose[$a]=$b; else l_purpose[$a]=$b; fi ;;
      R) if [[ $side == m ]]; then
           m_role[$a/$b]=$c; m_roles_of[$a]+="$b"$'\n'
         else
           l_role[$a/$b]=$c; l_roles_of[$a]+="$b"$'\n'
         fi ;;
      T) [[ $side == m ]] && m_routes+=("$a") ;;
      W) [[ $side == m ]] && m_windows+=("$a") ;;
      V) if [[ $side == m ]]; then
           case $b in
             provider) m_route_of[$a/provider]=$c ;;
             model) m_route_of[$a/model]=$c ;;
             effort) m_route_of[$a/effort]=$c ;;
           esac
         fi ;;
    esac
  done < <(awk "$parse" "$file")
}

# core_roles печатает роли ядра из реестра ролей init: покрытие сверяется с
# машинным источником, а не с числом, записанным в критерии.
core_roles() {
  [[ -f $roles_file ]] || die "нет реестра ролей ядра: $roles_file"
  awk '/^CORE_ROLES *= *\(/,/\)/' "$roles_file" |
    grep -oE '"[a-z0-9][a-z0-9-]*"' | tr -d '"' ||
    die "роли ядра не прочитаны: $roles_file"
}

route_known() {
  local name
  for name in "${m_routes[@]}"; do
    [[ $name == "$1" ]] && return 0
  done
  return 1
}

in_list() {
  local needle=$1 item
  shift
  for item in "$@"; do
    [[ $item == "$needle" ]] && return 0
  done
  return 1
}

role_count() { printf '%s' "$1" | grep -c . || true; }

# yaml_string — значение в двойных кавычках: purpose живого файла — свободный
# текст, двоеточие с пробелом в нём сломало бы YAML хоста.
yaml_string() {
  local value=$1
  value=${value//\\/\\\\}
  value=${value//\"/\\\"}
  printf '"%s"' "$value"
}

# validate_matrix сверяет матрицу целевой версии: окна пика, маршруты,
# одинаковый набор ролей во всех раскладках, покрытие ролей ядра, отсутствие
# `crisis-dry`.
validate_matrix() {
  [[ -f $matrix ]] || die "матрица не найдена: $matrix"
  parse_into "$matrix" m
  (( ${#m_layouts[@]} > 0 )) || die "матрица без раскладок: $matrix"
  (( ${#m_windows[@]} > 0 )) || die "матрица без окон пика (peak_windows): $matrix"
  (( ${#m_routes[@]} > 0 )) || die "матрица без маршрутов: $matrix"
  if in_list "$retired_layout" "${m_layouts[@]}"; then
    die "матрица несёт $retired_layout: целевая версия её не знает"
  fi
  local name role route key
  local -a reference=() difference=() core=()
  for name in "${m_layouts[@]}"; do
    [[ -n ${m_roles_of[$name]:-} ]] || die "раскладка $name матрицы без ролей"
    for role in ${m_roles_of[$name]}; do
      key=$name/$role
      route=${m_role[$key]:-}
      [[ -n $route ]] || die "матрица: раскладка $name, роль $role без маршрута"
      route_known "$route" ||
        die "матрица: раскладка $name, роль $role ведёт на незаявленный маршрут $route"
    done
  done
  for role in ${m_roles_of[${m_layouts[0]}]}; do reference+=("$role"); done
  for name in "${m_layouts[@]:1}"; do
    difference=()
    for role in ${m_roles_of[$name]}; do
      in_list "$role" "${reference[@]}" || difference+=("$role")
    done
    (( ${#difference[@]} == 0 )) ||
      die "матрица: раскладка $name несёт роли вне набора: ${difference[*]}"
    difference=()
    for role in "${reference[@]}"; do
      in_list "$role" ${m_roles_of[$name]} || difference+=("$role")
    done
    (( ${#difference[@]} == 0 )) ||
      die "матрица: раскладка $name не несёт роли: ${difference[*]}"
  done
  mapfile -t core < <(core_roles)
  (( ${#core[@]} > 0 )) || die "роли ядра пусты: $roles_file"
  for name in "${m_layouts[@]}"; do
    for role in "${core[@]}"; do
      [[ -n ${m_role[$name/$role]:-} ]] ||
        die "матрица: раскладка $name не покрывает роль ядра $role"
    done
  done
  CORE_COUNT=${#core[@]}
}

# validate_live сверяет живой файл с матрицей: раскладка вне матрицы, кроме
# снимаемой по имени, разный набор ролей и роль без маршрута — отказ.
validate_live() {
  parse_into "$live" l
  (( ${#l_layouts[@]} > 0 )) || die "живая раскладка без раскладок: $live"
  local name role route key
  local -a reference=() difference=()
  for name in "${l_layouts[@]}"; do
    in_list "$name" "${m_layouts[@]}" && continue
    if ! in_list "$name" "$retired_layout"; then
      die "раскладка $name вне матрицы целевой версии: решение оператора, не тихая правка"
    fi
  done
  for name in "${l_layouts[@]}"; do
    in_list "$name" "${m_layouts[@]}" || continue
    for role in ${l_roles_of[$name]}; do
      key=$name/$role
      route=${l_role[$key]:-}
      if [[ -z $route || $route == null ]]; then
        die "живая раскладка: раскладка $name, роль $role без маршрута — пробел покрытия"
      fi
    done
  done
  name=${l_layouts[0]}
  for role in ${l_roles_of[$name]}; do reference+=("$role"); done
  for name in "${l_layouts[@]:1}"; do
    for role in "${reference[@]}"; do
      key=$name/$role
      [[ -n ${l_role[$key]+set} ]] || difference+=("$name:-$role")
    done
    # Обратная сторона: роль, которую несут не все раскладки, — тот же
    # разный набор, и она не должна пропасть молча.
    for role in ${l_roles_of[$name]}; do
      in_list "$role" "${reference[@]}" || difference+=("$name:+$role")
    done
  done
  (( ${#difference[@]} == 0 )) ||
    die "живая раскладка: набор ролей раскладок разный (${difference[*]}); плагин откажет"
}

# carried_roles собирает роли живого файла вне матрицы: роль пака переносится
# в каждую раскладку матрицы, маршрут берётся из живой раскладки того же
# имени. Маршрута вне матрицы или живого образца раскладки нет — отказ.
carried_roles() {
  carried=()
  (( ${#l_layouts[@]} > 0 )) || return 0
  local name role route key
  for role in ${l_roles_of[${l_layouts[0]}]}; do
    key=${m_layouts[0]}/$role
    [[ -z ${m_role[$key]+set} ]] || continue
    for name in "${m_layouts[@]}"; do
      key=$name/$role
      route=${l_role[$key]:-}
      [[ -n $route ]] ||
        die "роль вне матрицы $role не имеет маршрута в раскладке $name: назови решение оператора"
      route_known "$route" ||
        die "роль вне матрицы $role ведёт на маршрут $route вне матрицы: правка матрицы, не проекта"
    done
    carried+=("$role")
  done
  (( ${#carried[@]} > 0 )) &&
    mapfile -t carried < <(printf '%s\n' "${carried[@]}" | sort)
  return 0
}

# prepare — общая загрузка для check, equal и seed: без неё шаг seed работал
# бы на пустых массивах.
prepare() {
  validate_matrix
  if [[ -f $live ]]; then
    validate_live
  fi
  carried_roles
}

# build_target пишет раскладку целевой версии: шапка матрицы (окна пика и
# маршруты) дословно, раскладки матрицы с перенесёнными `active`, `purpose`
# и ролями вне матрицы.
build_target() {
  local out=$1 name role key before line
  before=$(grep -n '^layouts:' "$matrix" | head -1 | cut -d: -f1)
  [[ -n $before ]] || die "матрица: секция layouts не найдена: $matrix"
  head -n "$((before - 1))" "$matrix" >"$out" || die "матрица: шапка не прочитана"
  printf 'layouts:\n' >>"$out"
  for name in "${m_layouts[@]}"; do
    printf '  - name: %s\n' "$name" >>"$out"
    printf '    active: %s\n' "${l_active[$name]:-${m_active[$name]:-false}}" >>"$out"
    printf '    pool: %s\n' "${m_pool[$name]:-}" >>"$out"
    printf '    roles:\n' >>"$out"
    for role in ${m_roles_of[$name]}; do
      key=$name/$role
      printf '      %s: %s\n' "$role" "${m_role[$key]}" >>"$out"
    done
    for role in "${carried[@]:-}"; do
      [[ -n $role ]] || continue
      key=$name/$role
      line=${l_role[$key]:-}
      [[ -n $line ]] || continue
      printf '      %s: %s\n' "$role" "$line" >>"$out"
    done
    line=${l_purpose[$name]:-${m_purpose[$name]:-}}
    if [[ -n $line ]]; then
      printf '    purpose: %s\n' "$(yaml_string "$line")" >>"$out"
    fi
  done
}

# validate_target проверяет готовый файл правилами плагина: ровно одна
# активная раскладка, каждая роль на объявленном маршруте, роли ядра покрыты
# в каждой раскладке.
validate_target() {
  local file=$1 name role route key kind a b c actives=0
  local -A roles_of=() role_of=()
  local -a layouts=() core=()
  while IFS=$'\t' read -r kind a b c; do
    case $kind in
      L) layouts+=("$a"); roles_of[$a]="" ;;
      A) if [[ $b == true ]]; then actives=$((actives + 1)); fi ;;
      R) role_of[$a/$b]=$c; roles_of[$a]+="$b"$'\n' ;;
    esac
  done < <(awk "$parse" "$file")
  (( actives == 1 )) ||
    die "целевая раскладка: активных раскладок $actives, нужна ровно одна: $file"
  mapfile -t core < <(core_roles)
  for name in "${layouts[@]}"; do
    for role in ${roles_of[$name]}; do
      key=$name/$role
      route=${role_of[$key]:-}
      [[ -n $route ]] || die "целевая раскладка: $name, роль $role без маршрута"
      route_known "$route" ||
        die "целевая раскладка: $name, роль $role ведёт на незаявленный маршрут $route"
    done
    for role in "${core[@]}"; do
      key=$name/$role
      [[ -n ${role_of[$key]:-} ]] ||
        die "целевая раскладка: $name не покрывает роль ядра $role"
    done
  done
}

# report_from печатает отчёт покрытия целевого файла в форме `roles_check`
# плагина: профиль хоста пакету не виден, его называет вызывающая сессия.
report_from() {
  local file=$1 label=$2 name role route active="" pool="" kind a b c
  local -A roles_of=() role_of=()
  local -a layouts=()
  while IFS=$'\t' read -r kind a b c; do
    case $kind in
      L) layouts+=("$a"); roles_of[$a]="" ;;
      A) if [[ $b == true ]]; then active=$a; fi ;;
      P) if [[ $a == "$active" ]]; then pool=$b; fi ;;
      R) role_of[$a/$b]=$c; roles_of[$a]+="$b"$'\n' ;;
    esac
  done < <(awk "$parse" "$file")
  pool=${pool#[}; pool=${pool%]}
  [[ -n $pool ]] || pool="?"
  printf 'roles_check: раскладка %s — отчёт пакета roles-layout по файлу %s\n' \
    "$active" "$label"
  printf 'layout: %s\n' "$active"
  printf 'pool: %s\n' "$pool"
  printf 'roles:\n'
  for role in $(printf '%s\n' ${roles_of[$active]} | sort); do
    route=${role_of[$active/$role]}
    printf '  %s -> %s (%s/%s, %s)\n' "$role" "$route" \
      "${m_route_of[$route/provider]:-?}" "${m_route_of[$route/model]:-?}" \
      "${m_route_of[$route/effort]:-?}"
  done
  printf 'gaps: none\n'
}

# diff_report называет, что пакет снимает и переносит: копия не заменяет
# названное расхождение.
diff_report() {
  local name role route key count extra="" purposes=""
  count=$(role_count "${m_roles_of[${m_layouts[0]}]}")
  printf 'matrix: раскладки %s; ролей в каждой %s; роли ядра %s покрыты в каждой\n' \
    "${m_layouts[*]}" "$count" "${CORE_COUNT:-0}"
  printf 'matrix: окна пика %d; маршруты %d; раскладки %s нет\n' \
    "${#m_windows[@]}" "${#m_routes[@]}" "$retired_layout"
  if [[ ! -f $live ]]; then
    printf 'live: файла нет — раскладка сеется из матрицы: %s\n' "$live"
    return 0
  fi
  printf 'live: %s\n' "$live"
  for name in "${l_layouts[@]}"; do
    in_list "$name" "${m_layouts[@]}" && continue
    printf 'live: снимается раскладка %s\n' "$name"
  done
  for role in "${carried[@]:-}"; do
    [[ -n $role ]] || continue
    extra=""
    for name in "${m_layouts[@]}"; do
      key=$name/$role
      route=${l_role[$key]:-}
      [[ -n $route ]] && extra+=" $name=$route"
    done
    printf 'live: переносится роль вне матрицы %s:%s\n' "$role" "$extra"
  done
  extra=""
  for name in "${l_layouts[@]}"; do
    in_list "$name" "${m_layouts[@]}" || continue
    for role in ${l_roles_of[$name]}; do
      key=$name/$role
      route=${l_role[$key]:-}
      route_known "$route" || extra+="$route"$'\n'
    done
  done
  if [[ -n $extra ]]; then
    printf 'live: маршруты живого файла вне матрицы снимаются: %s\n' \
      "$(printf '%s' "$extra" | sort -u | paste -sd, -)"
  fi
  for name in "${m_layouts[@]}"; do
    [[ -n ${l_purpose[$name]:-} ]] && purposes+=" $name"
  done
  if [[ -n $purposes ]]; then
    printf 'live: purpose раскладок переносится:%s\n' "$purposes"
  fi
}

action_check() {
  prepare
  local tmp
  tmp=$(mktemp) || die "временный файл не создан"
  trap 'rm -f -- "${tmp:-}"' EXIT
  build_target "$tmp"
  validate_target "$tmp"
  diff_report
  report_from "$tmp" "$live"
}

# action_equal — предикат применимости: 0, когда менять нечего. Любой отказ
# сверки означает «не равна»: причину назовут шаги пакета, а предикат не
# превратит отказ в тихий skip.
action_equal() {
  [[ -f $live ]] || exit 1
  prepare 2>/dev/null || exit 1
  local tmp
  tmp=$(mktemp) || exit 1
  trap 'rm -f -- "${tmp:-}"' EXIT
  build_target "$tmp" 2>/dev/null || exit 1
  cmp -s -- "$tmp" "$live" || exit 1
}

# unique_name: занятое имя копии получает суффикс -2, -3: две пробы в одну
# секунду не затирают копии друг друга.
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
  prepare
  local tmp
  tmp=$(mktemp) || die "временный файл не создан"
  trap 'rm -f -- "${tmp:-}"' EXIT
  build_target "$tmp"
  mkdir -p -- "$(dirname -- "$live")" ||
    die "каталог раскладки не создан: $(dirname -- "$live")"
  # Раскладка — один файл на машину и данные вне git: два прогона на разных
  # проектах одной машины не должны перемежать запись.
  exec 9>"$(dirname -- "$live")/.layouts.lock" ||
    die "замок раскладки не открыт"
  flock -w 10 9 || die "замок раскладки занят: $(dirname -- "$live")/.layouts.lock"
  if [[ -f $live ]] && cmp -s -- "$tmp" "$live"; then
    printf 'seed: раскладка уже равна матрице: %s\n' "$live"
  else
    cp -- "$tmp" "$live.tmp" && mv -- "$live.tmp" "$live" ||
      die "раскладка не записана: $live"
    printf 'seeded %s: раскладки %s\n' "$live" "${m_layouts[*]}"
  fi
  if [[ -f $registry ]]; then
    rm -- "$registry" || die "реестр ролей не снят: $registry"
    printf 'removed %s: маршруты ролей живут в раскладке хоста\n' "$registry_rel"
  else
    printf 'registry: реестра ролей нет — снимать нечего\n'
  fi
  validate_target "$live"
  report_from "$live" "$live"
}

main() {
  local action=${1:-}
  consumer=${2:-}
  [[ -n $action && -n $consumer ]] ||
    die "usage: apply.sh <check|equal|copy|seed> <consumer>"
  [[ -d $consumer ]] || die "нет каталога потребителя: $consumer"
  consumer=$(cd -- "$consumer" && pwd -P)
  matrix=${UPGRADE_PRODUCER:?не задан UPGRADE_PRODUCER}/$matrix_rel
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
