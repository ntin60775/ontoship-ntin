#!/usr/bin/env bash
# Пакет specialist-roles-flow: переход MAJOR v5.0.0.
#
# usage: apply.sh check <consumer>
#
# check — найти активные юниты потребителя (`docs/plans/*.md` с
#         `unit: open`) без вложенных разделов «Архитектурные границы» и
#         «Интерфейсные поверхности», их тикеты без раздела «Граница» и
#         интерфейсные тикеты без `NN-ui-scenario.md`. Найденное печатается
#         путями и даёт код 1; без находок — код 0. Закрытые юниты не
#         проверяются. Скрипт только читает: спеки, тикеты и сценарии он не
#         переписывает.
set -euo pipefail

die() { printf 'specialist-roles-flow: %s\n' "$*" >&2; exit 2; }

usage() { die "usage: apply.sh check <consumer>"; }

action=${1:-}
consumer=${2:-}
[[ -n $action && -n $consumer ]] || usage
[[ $action == check ]] || die "неизвестное действие $action (want check)"
[[ -d $consumer ]] || die "consumer не каталог: $consumer"
consumer=$(CDPATH= cd -- "$consumer" && pwd -P)

# active_unit печатает истину, когда план несёт `unit: open` во frontmatter.
active_unit() {
  awk '
    { line = $0; sub(/\r$/, "", line) }
    line == "---" { fences++; if (fences == 2) exit; next }
    fences == 1 && line ~ /^unit:[[:space:]]*open[[:space:]]*$/ { found = 1 }
    END { exit(found ? 0 : 1) }
  ' "$1"
}

# spec_sections печатает истину, когда в «Рамках» есть оба вложенных раздела.
spec_sections() {
  awk '
    { line = $0; sub(/\r$/, "", line) }
    line ~ /^## / { in_ramki = (line == "## Рамки"); next }
    in_ramki && line ~ /^###[[:space:]]+Архитектурные границы[[:space:]]*$/ { arch = 1 }
    in_ramki && line ~ /^###[[:space:]]+Интерфейсные поверхности[[:space:]]*$/ { iface = 1 }
    END { exit(arch && iface ? 0 : 1) }
  ' "$1"
}

# ticket_boundary печатает истину, когда раздел «Граница» есть и не пуст.
ticket_boundary() {
  awk '
    { line = $0; sub(/\r$/, "", line) }
    line == "## Граница" { inside = 1; next }
    inside && line ~ /^## / { exit }
    inside && line !~ /^[[:space:]]*$/ { found = 1; exit }
    END { exit(found ? 0 : 1) }
  ' "$1"
}

# interface_value печатает значение поля «Интерфейсные поверхности».
# Разбор выровнен с валидатором критериев: якорь начала строки,
# необязательный буллит, регистр не важен.
interface_value() {
  awk '
    { line = $0; sub(/\r$/, "", line) }
    line == "## Граница" { inside = 1; next }
    inside && line ~ /^## / { exit }
    inside && line ~ /^[[:space:]]*[-*]?[[:space:]]*[иИ][нН][тТ][еЕ][рР][фФ][еЕ][йЙ][сС][нН][ыЫ][еЕ][[:space:]]*[пП][оО][вВ][еЕ][рР][хХ][нН][оО][сС][тТ][иИ][[:space:]]*:/ {
      sub(/^[[:space:]]*[-*]?[[:space:]]*[иИ][нН][тТ][еЕ][рР][фФ][еЕ][йЙ][сС][нН][ыЫ][еЕ][[:space:]]*[пП][оО][вВ][еЕ][рР][хХ][нН][оО][сС][тТ][иИ][[:space:]]*:[[:space:]]*/, "", line)
      sub(/[[:space:]]+$/, "", line)
      print line
      exit
    }
  ' "$1"
}

found=0
shopt -s nullglob
for plan in "$consumer"/docs/plans/*.md; do
  [[ -f $plan ]] || continue
  if [[ ! -r $plan ]]; then
    printf '%s\n' "${plan#"$consumer"/}"
    found=1
    continue
  fi
  active_unit "$plan" || continue
  if ! spec_sections "$plan"; then
    printf '%s\n' "${plan#"$consumer"/}"
    found=1
  fi
  slug=$(basename -- "$plan" .md)
  for ticket in "$consumer"/tickets/"$slug"/*.md; do
    [[ -f $ticket ]] || continue
    base=$(basename -- "$ticket")
    if [[ $base =~ ^[0-9]+-ui-scenario\.md$ ]]; then
      continue
    fi
    [[ $base =~ ^[0-9]+-.*\.md$ ]] || continue
    number=${base%%-*}
    (( 10#$number >= 1 )) || continue
    if [[ ! -r $ticket ]]; then
      printf '%s\n' "${ticket#"$consumer"/}"
      found=1
      continue
    fi
    if ! ticket_boundary "$ticket"; then
      printf '%s\n' "${ticket#"$consumer"/}"
      found=1
      continue
    fi
    surfaces=$(interface_value "$ticket")
    if [[ -z $surfaces ]]; then
      printf '%s\n' "${ticket#"$consumer"/}"
      found=1
      continue
    fi
    if [[ $surfaces =~ ^[нН][еЕ][тТ]([^0-9A-Za-zА-Яа-яЁё]|$) ]]; then
      continue
    fi
    scenario="$consumer/tickets/$slug/$number-ui-scenario.md"
    [[ -f $scenario ]] || {
      printf '%s\n' "${ticket#"$consumer"/}"
      found=1
    }
  done
done

if (( found )); then
  printf 'specialist-roles-flow: активные юниты потребителя без новых разделов или UI-сценария найдены\n' >&2
  printf 'specialist-roles-flow: добавьте разделы и NN-ui-scenario.md вручную, закоммитьте правки и повторите upgrade apply --resume; без коммита --resume отвергает ручные правки, после коммита --abort прогон не откатывает\n' >&2
  exit 1
fi
printf 'specialist-roles-flow: ok — активных юнитов с новыми разделами и сценариями нет\n'
