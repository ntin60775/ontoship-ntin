#!/usr/bin/env bash
# Сборка снимка старого потребителя: копирует tree/ в целевой каталог и
# заводит там git-репозиторий с одним коммитом.
#
# usage: build.sh <target-dir>
#
# Каталог назначения должен быть пустым или отсутствовать. Сборка
# воспроизводима: байты дерева те же самые (cp -a переносит и mtime),
# коммит создаётся заново. AGENTS.fixture.md копируется в AGENTS.md:
# в репозитории продюсера вложенный AGENTS.md не должен подменять
# инструкции хоста.
set -euo pipefail

here=$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
target=${1:-}
[[ -n $target ]] || { printf 'usage: build.sh <target-dir>\n' >&2; exit 2; }
if [[ -e $target ]] && [[ -n $(ls -A -- "$target" 2>/dev/null) ]]; then
  printf 'build: каталог не пуст: %s\n' "$target" >&2
  exit 1
fi

mkdir -p -- "$target"
cp -a -- "$here/tree/." "$target/"
mv -- "$target/AGENTS.fixture.md" "$target/AGENTS.md"
git -C "$target" init -q
git -C "$target" config user.email probe@ontoship.invalid
git -C "$target" config user.name probe
git -C "$target" add -A
git -C "$target" commit -qm "probe: снимок старого потребителя"
printf '%s\n' "$target"
