#!/usr/bin/env bash
# Пакет kb-plan-format: собрать planformat и провести переход формата спеки.
#
# usage: apply.sh <build|migrate|check> <consumer>
#
# build   — собрать бинарь planformat из tools/planformat чекаута продюсера;
#           отсутствие Go в PATH — отказ шага, а не тихий skip.
# migrate — механическая миграция проверяемых спек: «Готово» → «Критерии
#           готовности», «Решения» в конец, пустой отсутствующий «Решения».
# check   — проверка формата: разделы, порядок, имена, ISO-даты; остаточные
#           нарушения — ненулевой код и список оператору потребителя.
set -euo pipefail

die() { printf 'kb-plan-format: %s\n' "$*" >&2; exit 1; }

# Бинарь живёт вне дерева потребителя: /tmp не попадает в его коммиты.
# Путь выводится из пути потребителя, чтобы шаги build/migrate/check одной
# серии использовали один и тот же бинарь.
bin_path() {
  local consumer=$1 key
  key=$(printf '%s' "$consumer" | cksum | awk '{print $1}')
  printf '%s/ontoship-kb-plan-format-%s/planformat' "${TMPDIR:-/tmp}" "$key"
}

build() {
  local consumer=$1 dir
  [[ -n ${UPGRADE_PRODUCER:-} ]] ||
    die "не задан UPGRADE_PRODUCER: запуск пакета идёт через движок"
  command -v go >/dev/null 2>&1 || die "Go не найден в PATH: бинарь planformat не собрать"
  [[ -f $UPGRADE_PRODUCER/tools/planformat/go.mod ]] ||
    die "нет модуля tools/planformat в чекауте продюсера: $UPGRADE_PRODUCER"
  dir=$(dirname -- "$(bin_path "$consumer")")
  mkdir -p -- "$dir" || die "каталог сборки не создан: $dir"
  (cd -- "$UPGRADE_PRODUCER/tools/planformat" && go build -o "$dir/planformat" .) ||
    die "сборка planformat не удалась"
  printf 'planformat: %s\n' "$dir/planformat"
}

planformat_bin() {
  local consumer=$1 path
  path=$(bin_path "$consumer")
  [[ -x $path ]] || die "бинарь planformat не собран: $path (нужен шаг build)"
  printf '%s\n' "$path"
}

migrate() {
  local consumer=$1 path
  path=$(planformat_bin "$consumer")
  "$path" migrate "$consumer"
}

check() {
  local consumer=$1 path
  path=$(planformat_bin "$consumer")
  "$path" check "$consumer"
}

main() {
  local action=${1:-} consumer=${2:-}
  [[ -n $action && -n $consumer ]] ||
    die "usage: apply.sh <build|migrate|check> <consumer>"
  [[ -d $consumer ]] || die "нет каталога потребителя: $consumer"
  case $action in
    build) build "$consumer" ;;
    migrate) migrate "$consumer" ;;
    check) check "$consumer" ;;
    *) die "неизвестное действие $action (want build, migrate или check)" ;;
  esac
}

main "$@"
