#!/usr/bin/env bash
# Пакет unit-worktree: остановка обновления при открытом юните потребителя.
#
# usage: apply.sh check <consumer>
#
# check — найти поле `unit: open` во frontmatter файлов `docs/plans/*.md`
#         потребителя. Найденные спеки печатаются путями и дают код 1;
#         без них — код 0. Закрытые спеки и старые спеки без поля `unit:`
#         обновление не блокируют. Скрипт файлы потребителя не меняет.
set -euo pipefail

die() { printf 'unit-worktree: %s\n' "$*" >&2; exit 2; }

usage() { die "usage: apply.sh check <consumer>"; }

[[ $# -eq 2 ]] || usage
action=$1
consumer=$2
[[ $action == check ]] || die "неизвестное действие $action (want check)"
[[ -d $consumer ]] || die "consumer не каталог: $consumer"
consumer=$(CDPATH= cd -- "$consumer" && pwd -P)

# active_unit печатает "1", когда план несёт `unit: open` во frontmatter,
# и "0" иначе. Ошибка чтения плана завершает скрипт кодом 2.
active_unit() {
  local out
  if ! out=$(awk '
    {
      line = $0
      sub(/\r$/, "", line)
      if (NR == 1) {
        in_front = (line == "---") ? 1 : 2
        next
      }
      if (in_front == 1) {
        if (line == "---") { in_front = 2; next }
        if (line ~ /^unit:[[:space:]]*open[[:space:]]*$/) { found = 1 }
      }
    }
    END { print (found ? "1" : "0") }
  ' "$1"); then
    die "не удалось прочитать план $1"
  fi
  [[ $out == 1 ]]
}

found=0
shopt -s nullglob
for plan in "$consumer"/docs/plans/*.md; do
  [[ -f $plan ]] || continue
  if active_unit "$plan"; then
    printf '%s\n' "${plan#"$consumer"/}"
    found=1
  fi
done

if (( found )); then
  printf 'unit-worktree: сначала закройте или отмените открытый юнит на прежней версии метода\n' >&2
  exit 1
fi
printf 'unit-worktree: ok — открытых юнитов с unit: open в docs/plans потребителя нет\n'
