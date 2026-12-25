#!/usr/bin/env bash
# Пакет criteria-class-runner: переход критериев приёмки на шесть полей и
# поле «вид».
#
# usage: apply.sh check <consumer>
#
# check — найти активные юниты потребителя (`docs/plans/*.md` с `unit: open`)
#         и в их тикетах (`tickets/<slug>/*.md`) таблицы критериев из пяти
#         полей. Найденные тикеты печатаются путями и дают код 1; без них —
#         код 0. Закрытые юниты не проверяются. Скрипт тикеты не переписывает:
#         вид и фразы ожидания требуют содержательного выбора.
set -euo pipefail

die() { printf 'criteria-class-runner: %s\n' "$*" >&2; exit 2; }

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

# old_table печатает истину, когда тикет несёт в «Критериях приёмки» строку
# таблицы с пятью полями: строку критерия с ID или шапку таблицы.
old_table() {
  awk '
    function trim(s) { gsub(/^[ \t]+|[ \t]+$/, "", s); return s }
    { line = $0; sub(/\r$/, "", line) }
    line ~ /^## / {
      section = (line == "## Критерии приёмки")
      next
    }
    !section || line !~ /^[ \t]*\|/ { next }
    {
      row = line
      sub(/^[ \t]*\|/, "", row)
      sub(/\|[ \t]*$/, "", row)
      count = split(row, cells, "|")
      first = trim(cells[1])
      gsub(/`/, "", first)
      if (count == 5 && (first ~ /^К[0-9]+\.[0-9]+$/ ||
                         (first == "ID" && row ~ /проверяет/))) {
        found = 1
        exit
      }
    }
    END { exit(found ? 0 : 1) }
  ' "$1"
}

found=0
shopt -s nullglob
for plan in "$consumer"/docs/plans/*.md; do
  [[ -f $plan ]] || continue
  active_unit "$plan" || continue
  slug=$(basename -- "$plan" .md)
  for ticket in "$consumer"/tickets/"$slug"/*.md; do
    [[ -f $ticket ]] || continue
    if old_table "$ticket"; then
      printf '%s\n' "${ticket#"$consumer"/}"
      found=1
    fi
  done
done

if (( found )); then
  printf 'criteria-class-runner: активные тикеты с таблицей критериев из пяти полей найдены; переведите их на шесть полей с видом вручную\n' >&2
  exit 1
fi
printf 'criteria-class-runner: ok — активных тикетов с пятипольными критериями нет\n'
