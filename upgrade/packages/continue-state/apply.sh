#!/usr/bin/env bash
# Пакет continue-state: снять у потребителя файл состояния и мёртвые ссылки.
#
# usage: apply.sh <archive|links> <consumer>
#
# archive — файл docs/ops/continue.md уходит в архив под DSH_HOME
#           (state/ontoship/legacy-archive/continue/<проект>-<дата>) и
#           только после записи архива удаляется из проекта: архив —
#           единственный носитель карты состояний прежней версии.
# links   — мёртвые ссылки на файл снимаются из markdown-файлов проекта,
#           включая relates_to: ссылка в прозе остаётся текстом, пункт
#           списка, который был только ссылкой, уходит; фразы не
#           правятся. Остаток ссылки — отказ шага, а не молчание.
set -euo pipefail

readonly state=docs/ops/continue.md
readonly link_re='\]\(([^()]*/)?continue\.md'
readonly item_re='^[[:space:]]*-[[:space:]]+([^[:space:]]*/)?continue\.md[[:space:]]*$'
readonly array_re='^[[:space:]]*relates_to:[[:space:]]*\[[^]]*continue\.md'

die() { printf 'continue-state: %s\n' "$*" >&2; exit 1; }

archive() {
  local consumer=$1 home project date base dest n
  [[ -f $consumer/$state ]] || die "нет файла состояния: $consumer/$state"
  project=$(basename -- "$consumer")
  date=$(date +%F)
  home=${DSH_HOME:-${HOME:+$HOME/.dsh}}
  [[ -n $home ]] || die "не задан DSH_HOME и пуст HOME"
  base=$home/state/ontoship/legacy-archive/continue/$project-$date
  # Два потребителя с одинаковым именем каталога в один день не затирают
  # архив друг друга: занятый каталог получает суффикс -2, -3, ...
  dest=$base
  n=2
  while [[ -e $dest ]]; do
    dest=$base-$n
    n=$((n + 1))
  done
  mkdir -p -- "$dest/$(dirname -- "$state")" ||
    die "каталог архива не создан: $dest"
  cp -p -- "$consumer/$state" "$dest/$state" ||
    die "архив не записан: $dest/$state"
  # Файл уходит из проекта только после записи архива: потеря карты
  # состояний — стоп, а не тихая уборка.
  rm -- "$consumer/$state" || die "файл не снят: $consumer/$state"
  printf 'archived %s -> %s\n' "$state" "$dest/$state"
  printf 'removed %s\n' "$state"
}

links() {
  local consumer=$1 file before after hits failed=0 status=0
  while IFS= read -r -d '' file; do
    if grep -qE -- "$link_re|$item_re|$array_re" "$file"; then
      before=$(cksum <"$file") || die "cksum: $file"
      sed -i -E \
        -e '/^[[:space:]]*-[[:space:]]+\[[^][]*\]\(([^()]*\/)?continue\.md\)/d' \
        -e 's/\[([^][]*)\]\(([^()]*\/)?continue\.md\)/\1/g' \
        -e '/^[[:space:]]*relates_to:[[:space:]]*\[/ s/([^][,[:space:]]*\/)?continue\.md[[:space:]]*,[[:space:]]*//g' \
        -e '/^[[:space:]]*relates_to:[[:space:]]*\[/ s/[[:space:]]*,[[:space:]]*([^][,[:space:]]*\/)?continue\.md//g' \
        -e '/^[[:space:]]*relates_to:[[:space:]]*\[/ s/\[([^][,[:space:]]*\/)?continue\.md\]/[]/g' \
        -e '/^[[:space:]]*-[[:space:]]+([^[:space:]]*\/)?continue\.md[[:space:]]*$/d' \
        -- "$file" || die "sed: $file"
      after=$(cksum <"$file") || die "cksum: $file"
      [[ $before == "$after" ]] || printf 'edited %s\n' "${file#"$consumer"/}"
    else
      case $? in
        1) continue ;;
        *) die "grep не прочитал $file: код $?" ;;
      esac
    fi
    # Остаток ссылки — отказ шага: шаг не объявляет чистым то, что не
    # проверил.
    hits=$(grep -nE -- "$link_re|$item_re|$array_re" "$file") || status=$?
    if (( status > 1 )); then
      die "проверка остатка не выполнена: $file, код $status"
    fi
    if [[ -n $hits ]]; then
      printf '%s: %s\n' "$file" "$hits" >&2
      failed=1
    fi
    status=0
  done < <(find "$consumer" -type f -name '*.md' \
    -not -path '*/.git/*' -not -path '*/.agents/*' -print0)

  (( failed == 0 )) || die "ссылки на $state остались — сними вручную"
  printf 'links: остатка ссылок на %s нет вне .agents (установленное ядро не сканируется)\n' "$state"
}

main() {
  local action=${1:-} consumer=${2:-}
  [[ -n $action && -n $consumer ]] || die "usage: apply.sh <archive|links> <consumer>"
  [[ -d $consumer ]] || die "нет каталога потребителя: $consumer"
  case $action in
    archive) archive "$consumer" ;;
    links) links "$consumer" ;;
    *) die "неизвестное действие $action (want archive или links)" ;;
  esac
}

main "$@"
