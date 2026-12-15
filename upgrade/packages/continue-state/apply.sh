#!/usr/bin/env bash
# Пакет continue-state: снять у потребителя файл состояния и мёртвые ссылки.
#
# usage: apply.sh <archive|links> <consumer>
#
# archive — файл docs/ops/continue.md уходит в архив под DSH_HOME
#           (state/ontoship/legacy-archive/continue/<проект>-<дата>) и
#           только после записи архива удаляется из проекта: архив —
#           единственный носитель карты состояний старой эры.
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
  local consumer=$1 home project date dest
  [[ -f $consumer/$state ]] || die "нет файла состояния: $consumer/$state"
  project=$(basename -- "$consumer")
  date=$(date +%F)
  home=${DSH_HOME:-${HOME:+$HOME/.dsh}}
  [[ -n $home ]] || die "не задан DSH_HOME и пуст HOME"
  dest=$home/state/ontoship/legacy-archive/continue/$project-$date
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
  local consumer=$1 file leftover before after
  while IFS= read -r -d '' file; do
    grep -qE -- "$link_re|$item_re|$array_re" "$file" || continue
    before=$(cksum <"$file")
    sed -i -E \
      -e '/^[[:space:]]*-[[:space:]]+\[[^][]*\]\(([^()]*\/)?continue\.md\)/d' \
      -e 's/\[([^][]*)\]\(([^()]*\/)?continue\.md\)/\1/g' \
      -e 's/\[([^][]*)\]\(continue\.md\)/\1/g' \
      -e '/^[[:space:]]*relates_to:[[:space:]]*\[/ s/([^][,[:space:]]*\/)?continue\.md[[:space:]]*,[[:space:]]*//g' \
      -e '/^[[:space:]]*relates_to:[[:space:]]*\[/ s/[[:space:]]*,[[:space:]]*([^][,[:space:]]*\/)?continue\.md//g' \
      -e '/^[[:space:]]*relates_to:[[:space:]]*\[/ s/\[([^][,[:space:]]*\/)?continue\.md\]/[]/g' \
      -e '/^[[:space:]]*-[[:space:]]+([^[:space:]]*\/)?continue\.md[[:space:]]*$/d' \
      -- "$file"
    after=$(cksum <"$file")
    [[ $before == "$after" ]] && continue
    printf 'edited %s\n' "${file#"$consumer"/}"
  done < <(find "$consumer" -type f -name '*.md' \
    -not -path '*/.git/*' -not -path '*/.agents/*' -print0)

  leftover=$(find "$consumer" -type f -name '*.md' \
    -not -path '*/.git/*' -not -path '*/.agents/*' -print0 |
    xargs -0 -r grep -nE -- "$link_re|$item_re|$array_re" || true)
  if [[ -n ${leftover//[[:space:]]/} ]]; then
    printf '%s\n' "$leftover" >&2
    die "ссылки на $state остались — сними вручную"
  fi
  printf 'links: остатка ссылок на %s нет\n' "$state"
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
