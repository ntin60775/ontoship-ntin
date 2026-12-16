#!/usr/bin/env bash
# Пакет operator-text-rule: правило текста оператору в управляемом блоке
# AGENTS.md и снятие отдельного файла формы.
#
# usage: apply.sh <migrate|check> <consumer>
#
# migrate — обновить внутренний текст управляемого блока AGENTS.md по
#           шаблону init (или вставить блок, если маркеров нет) и удалить
#           старую копию файла формы у потребителя; повтор — no-op.
# check   — вердикт перехода: блок AGENTS.md равен шаблону init, старого
#           файла message-form.md у потребителя нет.
#
# Шаблон блока читается из skills/init/SKILL.md чекаута продюсера: полный
# текст правила один и живёт в шаблоне init. Связанный скилл
# (`.agents/skills/ship` — симлинк) не правится: его файлы принадлежат
# чекауту продюсера, и старый файл уходит вместе со ссылкой.
set -euo pipefail

readonly BEGIN='<!-- BEGIN ontoship -->'
readonly END='<!-- END ontoship -->'
readonly HEADING='## Правило текста оператору'
readonly OLD_REL='.agents/skills/ship/references/message-form.md'

usage() {
  printf 'usage: apply.sh <migrate|check> <consumer>\n' >&2
  exit 2
}

mode=${1:-}
consumer=${2:-}
[[ -n $mode && -n $consumer ]] || usage
case $mode in
  migrate | check) ;;
  *) printf 'operator-text-rule: неизвестный режим: %s\n' "$mode" >&2; exit 2 ;;
esac
[[ -d $consumer ]] || {
  printf 'operator-text-rule: consumer не каталог: %s\n' "$consumer" >&2
  exit 2
}

here=$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
producer=${UPGRADE_PRODUCER:-$(CDPATH= cd -- "$here/../../.." && pwd -P)}
consumer=$(CDPATH= cd -- "$consumer" && pwd -P)

die() { printf 'operator-text-rule: %s\n' "$*" >&2; exit 2; }
fail_check() { printf 'operator-text-rule: %s\n' "$*" >&2; exit 1; }

[[ -f $producer/skills/init/SKILL.md ]] ||
  die "нет шаблона init: $producer/skills/init/SKILL.md"
work=$(mktemp -d) || die "временный каталог не создан"
trap 'rm -rf -- "$work"' EXIT

template=$work/template
awk 'BEGIN { f = 0 }
  /^````markdown$/ { f = 1; next }
  f && /^````$/ { exit }
  f { print }' "$producer/skills/init/SKILL.md" > "$template"
grep -qx -- "$BEGIN" "$template" || die "в шаблоне init нет начала управляемого блока"
grep -qx -- "$END" "$template" || die "в шаблоне init нет конца управляемого блока"
grep -qx -- "$HEADING" "$template" || die "в шаблоне init нет заголовка «$HEADING»"
inner=$work/inner
awk -v b="$BEGIN" -v e="$END" '
  $0 == b { inside = 1; next }
  $0 == e { inside = 0 }
  inside { print }
' "$template" > "$inner"
[[ -s $inner ]] || die "внутренний текст шаблона init пуст"

# markers печатает число BEGIN, число END и 1, когда пара — ровно один BEGIN
# перед одним END (правило init для управляемого блока).
markers() {
  awk -v b="$BEGIN" -v e="$END" '
    { line = $0; sub(/\r$/, "", line) }
    line == b { nb++; if (!bp) bp = NR }
    line == e { ne++; if (!ep) ep = NR }
    END { printf "%d %d %d\n", nb, ne, (nb == 1 && ne == 1 && bp < ep) }
  ' "$1"
}

# inner_of печатает текущее тело блока, по одной физической строке.
inner_of() {
  awk -v b="$BEGIN" -v e="$END" '
    { line = $0; sub(/\r$/, "", line) }
    line == b { inside = 1; next }
    line == e { inside = 0; next }
    inside { print line }
  ' "$1"
}

agents=$consumer/AGENTS.md
old_path=$consumer/$OLD_REL
block_state=already

old_exists=0
if [[ -e $old_path || -L $old_path ]]; then
  old_exists=1
  if [[ -L $consumer/.agents/skills/ship ]]; then
    if [[ $mode == check ]]; then
      fail_check "устаревший файл формы живёт в связанном скилле: $old_path"
    fi
    die "старый файл формы в связанном скилле — не удаляю источник: $old_path"
  fi
fi

if [[ ! -e $agents ]]; then
  [[ $mode == migrate ]] || fail_check "AGENTS.md отсутствует"
  cp -- "$template" "$agents"
  block_state=created
else
  [[ -r $agents ]] || {
    if [[ $mode == check ]]; then
      fail_check "AGENTS.md не читается: $agents"
    fi
    die "AGENTS.md не читается: $agents"
  }
  if ! marker_line=$(markers "$agents"); then
    if [[ $mode == check ]]; then
      fail_check "AGENTS.md не читается: $agents"
    fi
    die "AGENTS.md не читается: $agents"
  fi
  read -r nb ne ok <<< "$marker_line"
  if (( nb == 0 && ne == 0 )); then
    [[ $mode == migrate ]] || fail_check "AGENTS.md не несёт управляемый блок"
    awk -v tpl="$template" '
      BEGIN {
        n = 0
        while ((getline t < tpl) > 0) { sub(/\r$/, "", t); line[++n] = t }
        close(tpl)
      }
      { raw[NR] = $0 }
      END {
        cr = (NR > 0 && raw[1] ~ /\r$/)
        for (i = 1; i <= NR; i++) print raw[i]
        if (NR > 0) printf "%s\n", (cr ? "\r" : "")
        for (i = 1; i <= n; i++) printf "%s%s\n", line[i], (cr ? "\r" : "")
      }
    ' "$agents" > "$work/AGENTS.new"
    mv -- "$work/AGENTS.new" "$agents"
    block_state=inserted
  elif (( ok != 1 )); then
    if [[ $mode == check ]]; then
      fail_check "маркеры управляемого блока AGENTS.md не в паре BEGIN/END"
    fi
    die "маркеры управляемого блока AGENTS.md не в паре BEGIN/END: $agents"
  else
    inner_of "$agents" > "$work/current-inner"
    if cmp -s "$work/current-inner" "$inner"; then
      block_state=actual
    else
      if [[ $mode == check ]]; then
        fail_check "управляемый блок AGENTS.md не равен шаблону init"
      fi
      awk -v b="$BEGIN" -v e="$END" -v tpl="$inner" '
        BEGIN {
          n = 0
          while ((getline t < tpl) > 0) { sub(/\r$/, "", t); line[++n] = t }
          close(tpl)
        }
        { raw[NR] = $0; bare[NR] = $0; sub(/\r$/, "", bare[NR]) }
        END {
          cr = (NR > 0 && raw[1] ~ /\r$/)
          for (i = 1; i <= NR; i++) if (bare[i] == b) { bp = i; break }
          for (i = NR; i >= 1; i--) if (bare[i] == e) { ep = i; break }
          for (i = 1; i <= bp; i++) print raw[i]
          for (i = 1; i <= n; i++) printf "%s%s\n", line[i], (cr ? "\r" : "")
          for (i = ep; i <= NR; i++) print raw[i]
        }
      ' "$agents" > "$work/AGENTS.new"
      mv -- "$work/AGENTS.new" "$agents"
      block_state=updated
    fi
  fi
fi

if (( old_exists )); then
  [[ $mode == migrate ]] || fail_check "старый файл формы на месте: $old_path"
  rm -f -- "$old_path"
  old_state=removed
else
  old_state=absent
fi

if [[ $mode == check ]]; then
  printf 'operator-text-rule: ok — блок AGENTS.md равен шаблону init, message-form.md отсутствует\n'
else
  case $block_state in
    created) printf 'AGENTS.md: создан с управляемым блоком\n' ;;
    inserted) printf 'AGENTS.md: управляемый блок вставлен\n' ;;
    actual) printf 'AGENTS.md: блок уже равен шаблону\n' ;;
    updated) printf 'AGENTS.md: управляемый блок обновлён\n' ;;
  esac
  case $old_state in
    removed) printf 'message-form.md: удалён\n' ;;
    absent) printf 'message-form.md: отсутствует\n' ;;
  esac
fi
