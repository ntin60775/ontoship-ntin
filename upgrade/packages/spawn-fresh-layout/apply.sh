#!/usr/bin/env bash
# Пакет spawn-fresh-layout: переход с пачек спавна.
#
# usage: apply.sh check <consumer>
#
# check ищет активные юниты потребителя (`docs/plans/*.md` с `unit: open`).
# В тикетах этих юнитов (`tickets/<slug>/*`) скрипт ищет снятые инструменты
# пачек спавна spawn_batch_begin и spawn_batch_end. При находке скрипт
# печатает путь тикета и даёт код 1. Без находок он даёт код 0. Скрипт
# пропускает закрытые юниты, отчёты 00-*, файлы *-ui-scenario.md, leads.md,
# notes.txt и подкаталоги evidence. Если скрипт не может прочитать план или
# тикет, он отказывает с кодом 2 и причиной в stderr.
set -euo pipefail

die() { printf 'spawn-fresh-layout: %s\n' "$*" >&2; exit 2; }

usage() { die "usage: apply.sh check <consumer>"; }

[[ $# -eq 2 ]] || usage
action=$1
consumer=$2
[[ $action == check ]] || die "неизвестное действие $action (want check)"
[[ -d $consumer ]] || die "consumer не каталог: $consumer"
consumer=$(CDPATH= cd -- "$consumer" && pwd -P)

# active_unit возвращает 0 для плана с `unit: open` во frontmatter и 1 для
# неактивного плана. При ошибке чтения он возвращает другой код. Цикл
# проверяет этот код отдельно.
active_unit() {
  awk '
    { line = $0; sub(/\r$/, "", line) }
    line == "---" { fences++; if (fences == 2) exit; next }
    fences == 1 && line ~ /^[[:space:]]*unit:[[:space:]]+open[[:space:]]*$/ { found = 1 }
    END { exit(found ? 0 : 1) }
  ' "$1"
}

# ticket_hit возвращает 0 при упоминании снятого инструмента пачки спавна
# и 1 при отсутствии находки. Литерал из находки остаётся в HIT. Скрипт
# удаляет CR в конце строки, поэтому файлы CRLF дают тот же результат, что
# и файлы LF. Последнюю строку без перевода строки скрипт тоже учитывает.
ticket_hit() {
  local line
  HIT=
  while IFS= read -r line || [[ -n $line ]]; do
    line=${line%$'\r'}
    if [[ $line == *spawn_batch_begin* ]]; then
      HIT=spawn_batch_begin
      return 0
    fi
    if [[ $line == *spawn_batch_end* ]]; then
      HIT=spawn_batch_end
      return 0
    fi
  done < "$1"
  return 1
}

found=0
shopt -s nullglob
for plan in "$consumer"/docs/plans/*.md; do
  [[ -f $plan ]] || continue
  [[ -r $plan ]] || die "не читается план: ${plan#"$consumer"/}"
  if active_unit "$plan"; then
    :
  else
    rc=$?
    (( rc == 1 )) || die "ошибка чтения плана: ${plan#"$consumer"/}"
    continue
  fi
  slug=$(basename -- "$plan" .md)
  for ticket in "$consumer"/tickets/"$slug"/*; do
    [[ -f $ticket ]] || continue
    name=$(basename -- "$ticket")
    [[ $name =~ ^[0-9] ]] || continue
    [[ $name == 00-* ]] && continue
    [[ $name == *-ui-scenario.md ]] && continue
    rel=${ticket#"$consumer"/}
    [[ -r $ticket ]] || die "не читается тикет: $rel"
    if ticket_hit "$ticket"; then
      printf '%s: снятый инструмент пачки спавна: %s\n' \
        "$rel" "$HIT"
      found=1
    else
      rc=$?
      (( rc == 1 )) || die "ошибка чтения тикета: $rel"
    fi
  done
done

if (( found )); then
  exit 1
fi
printf 'spawn-fresh-layout: в активных тикетах открытых юнитов нет снятых инструментов пачек спавна\n'
