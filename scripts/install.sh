#!/usr/bin/env bash
# OntoShip core — project-local install.
#
# usage: scripts/install.sh [--dry-run] [--copy | --check] <project>
#        scripts/install.sh [--dry-run] [--copy] --pack <source> <project>
#
# The target layout is <project>/.agents/skills/<name>/SKILL.md — the project-local
# DSH skill root. The default install links the skill bundles to this repository;
# --copy makes a detached copy; --check verifies either form, names every missing
# or drifted skill and validates installed standards packs. Install modes clear
# the legacy DSH root `.dsh` (it shadows the universal install); real directories
# outside that root are never touched.
# --dry-run prints the planned links or copies and runs the same
# preflight checks without writing. --pack <source> installs a standards pack into
# <project>/.agents/packs/<name> after the pack contract validator passes; the
# pack name comes from the manifest. Install modes clear the legacy DSH root
# (.dsh): symlinks pointing into this repository are removed,
# real bundle copies are archived to ~/.dsh/state/ontoship/legacy-archive and
# removed; symlinked roots pointing elsewhere are never followed. Retired
# bundles (chain, migrate) are reported as warnings and never touched. The
# install is idempotent; it writes under <project>/.agents (skills and
# packs), the version stamp <project>/.agents/ontoship.json and the legacy
# archive. Core install modes remove the legacy project role registry
# .agents/config.toml (archived to $DSH_HOME/state/ontoship); --check and
# --dry-run do not write; pack-only installs never touch it. The stamp is
# the same form upgrade apply writes
# (upgrade/stamp.schema.json). It links the skills; it does not run the init
# skill.

set -euo pipefail

readonly SKILLS=(kb-search kb-curate init grilling to-tickets ship orchestrator testing critic onto-doc pack deliver)
readonly GLOBAL_SKILLS=(simplified-technical-russian)
readonly LEGACY_ROOTS=(.dsh)
# Bundles the core no longer ships. An old install may still carry one;
# a retired entry is reported by --check and never touched.
readonly RETIRED_SKILLS=(chain migrate)
# A copy is content, not this machine's bytecode and not VCS internals:
# neither is compared, nor does either stay in a fresh copy (issue #4).
readonly EXCLUDES=(-x __pycache__ -x '*.pyc' -x .git)

here=$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
readonly REPO=$(CDPATH= cd -- "$here/.." && pwd -P)

usage() {
  cat <<'EOF'
usage: scripts/install.sh [--dry-run] [--copy | --check] <project>
       scripts/install.sh [--dry-run] [--copy] --pack <source> <project>

Install the OntoShip core into <project>/.agents/skills, the project-local DSH
skill root.

  (default)  symlink the skill bundles to this repository:
             kb-search, kb-curate, init, grilling, to-tickets, ship,
             orchestrator, testing, critic, onto-doc, pack, deliver
  Global skills (the single copy lives in this repository, linked into
  ~/.agents/skills on the machine, and is not copied into the project):
  simplified-technical-russian. An old project copy is removed on install
  (a real directory is archived first).
  --dry-run  print the planned links (or copies with --copy), the planned legacy
             removals, and run the same preflight checks without writing;
             warn about a consumer pytest config whose norecursedirs drops
             .* and .agents; cannot be combined with --check
  --copy     copy the skill directories instead (detached install)
  --check    verify the install and validate installed packs; read-only: warn about
             legacy .dsh entries (symlinks and real copies), the legacy project
             role registry .agents/config.toml, retired bundles (chain, migrate)
             and a consumer pytest config whose norecursedirs drops .* and
             .agents; exit 1 and name each missing or drifted skill and each
             invalid pack
  --pack <source>
             install a standards pack into <project>/.agents/packs/<name>; the
             source must pass the pack contract validator, the name comes from
             the manifest; link/copy follows the mode; cannot be combined with
             --check; a pack-only run writes no version stamp — the core
             version does not change

Idempotent; writes under <project>/.agents (skills and packs) and the version
stamp <project>/.agents/ontoship.json (schema ontoship-stamp/1, layout unknown,
version from git describe of this checkout); clears legacy .dsh
entries (symlinks removed, real copies archived to
~/.dsh/state/ontoship/legacy-archive and removed) and the legacy project
role registry .agents/config.toml (archived to ~/.dsh/state/ontoship and
removed); --check and --dry-run write no stamp; never runs the init skill.
EOF
}

die() {
  printf 'install: %s\n' "$*" >&2
  exit 1
}

usage_error() {
  printf 'install: %s\n' "$*" >&2
  usage >&2
  exit 2
}

mode=link
dry_run=0
project=
pack_source=
pack_requested=0
while (($# > 0)); do
  arg=$1
  shift
  case $arg in
    --dry-run)
      dry_run=1
      ;;
    --pack)
      (($# >= 1)) || usage_error "--pack expects a <source> directory"
      ((pack_requested == 0)) || usage_error "--pack given twice"
      [[ -n $1 ]] || usage_error "--pack expects a non-empty <source>"
      pack_source=$1
      pack_requested=1
      shift
      ;;
    --copy | --check)
      if [[ $mode != "link" && $mode != "${arg#--}" ]]; then
        usage_error "--copy and --check are mutually exclusive"
      fi
      mode=${arg#--}
      ;;
    -h | --help)
      usage
      exit 0
      ;;
    --)
      (($# == 1)) || usage_error "-- expects exactly one <project>"
      project=$1
      shift
      ;;
    -*)
      usage_error "unknown option: $arg"
      ;;
    *)
      [[ -z $project ]] || usage_error "unexpected argument: $arg"
      project=$arg
      ;;
  esac
done

[[ -n $project ]] || usage_error "missing <project>"
[[ -d $project ]] || usage_error "not a project directory: $project"
if ((dry_run)); then
  [[ $mode != "check" ]] || usage_error "--dry-run and --check are mutually exclusive"
fi
if [[ -n $pack_source && $mode == "check" ]]; then
  usage_error "--pack and --check are mutually exclusive"
fi
project=$(CDPATH= cd -- "$project" && pwd -P)
readonly dest=$project/.agents/skills
readonly packs_dest=$project/.agents/packs
readonly config_dest=$project/.agents/config.toml
readonly pack_validator=$REPO/skills/pack/validate_pack.py

# The pack channel validates the source before any write: a refused pack
# installs nothing. The name comes from the validated manifest; the
# contract requires it to equal the source directory name.
pack_name=
if ((pack_requested)); then
  command -v python3 >/dev/null 2>&1 || die "required tool not found: python3"
  [[ -f $pack_validator ]] || die "pack validator missing: $pack_validator"
  [[ -d $pack_source ]] || usage_error "not a pack directory: $pack_source"
  pack_source=$(CDPATH= cd -- "$pack_source" && pwd -P)
  if ! python3 "$pack_validator" "$pack_source" >/dev/null; then
    die "pack refused by contract: $pack_source"
  fi
  pack_name=$(python3 -c \
    'import json, sys; print(json.loads(open(sys.argv[1], encoding="utf-8").read())["name"])' \
    "$pack_source/manifest.json")
fi

for tool in awk basename cp date diff find ln mkdir readlink rm; do
  command -v "$tool" >/dev/null 2>&1 || die "required tool not found: $tool"
done

for name in "${SKILLS[@]}"; do
  [[ -f $REPO/skills/$name/SKILL.md ]] ||
    die "source skill missing: $REPO/skills/$name/SKILL.md"
done

# A correct link resolves to the source directory; a correct copy has the same files.
is_link_to() {
  local path=$1 src=$2 want
  [[ -L $path ]] || return 1
  want=$(readlink -f -- "$src") || return 1
  [[ $(readlink -f -- "$path" 2>/dev/null) == "$want" ]]
}

is_copy_of() {
  local path=$1 src=$2
  [[ -d $path && ! -L $path ]] || return 1
  diff -rq "${EXCLUDES[@]}" -- "$src" "$path" >/dev/null 2>&1
}

describe_entry() {
  local path=$1
  if [[ -L $path ]]; then
    printf 'wrong symlink -> %s' "$(readlink -- "$path" 2>/dev/null || printf '?')"
  elif [[ -d $path ]]; then
    printf 'directory differs from the source'
  elif [[ -e $path ]]; then
    printf 'not a directory'
  else
    printf 'missing'
  fi
}

# The project role registry is the old project-local layout file. Core install
# clears it after archiving: live layouts exist only in the host file.
legacy_config_warning() {
  local home archive
  [[ -f $config_dest ]] || return 0
  home=${DSH_HOME:-${HOME:+$HOME/.dsh}}
  archive=${home:+$home/state/ontoship}
  if [[ -n $archive ]]; then
    printf 'warning: legacy project layout %s — the next install removes it (archive: %s)\n' \
      "${config_dest#"$project"/}" "$archive" >&2
  else
    printf 'warning: legacy project layout %s — the next install removes it\n' \
      "${config_dest#"$project"/}" >&2
  fi
}

legacy_config_cleanup() {
  local home copy_dest stamp
  [[ -f $config_dest ]] || return 0
  home=${DSH_HOME:-${HOME:+$HOME/.dsh}}
  [[ -n $home ]] || die "DSH_HOME is not set and HOME is empty: cannot archive $config_dest"
  stamp=$(date -u +%Y%m%dT%H%M%SZ) || die "cannot stamp the legacy layout copy"
  copy_dest=$home/state/ontoship/$(basename -- "$project").config.toml.$stamp.$$.toml
  if ((dry_run)); then
    printf 'would remove legacy %s (copy: %s)\n' \
      "${config_dest#"$project"/}" "$copy_dest"
    return 0
  fi
  mkdir -p -- "$home/state/ontoship" ||
    die "cannot create the legacy layout archive: $home/state/ontoship"
  cp -p -- "$config_dest" "$copy_dest" ||
    die "cannot archive the legacy layout: $config_dest -> $copy_dest"
  rm -- "$config_dest" || die "cannot remove the legacy layout: $config_dest"
  printf 'removed legacy %s (copy: %s)\n' \
    "${config_dest#"$project"/}" "$copy_dest"
}

# Legacy harness roots that still point into this repository shadow the universal
# install: DSH ranks .dsh/skills (100) above .agents/skills (200). --check reports
# them read-only (legacy_warnings); install modes clear them (legacy_cleanup):
# symlinks removed, real copies archived and removed.
legacy_warnings() {
  local root base name path tail
  for root in "${LEGACY_ROOTS[@]}"; do
    base=$project/$root/skills
    # Mirror legacy_cleanup's reach: install never follows a symlinked root
    # or a symlinked base pointing elsewhere, so the warning must not promise
    # removal there.
    if [[ -L $project/$root ]] ||
       { [[ -L $base ]] && ! is_link_to "$base" "$REPO/skills"; }; then
      tail='install does not follow symlinked roots; remove it manually'
    else
      tail='the next install removes it'
    fi
    if is_link_to "$base" "$REPO/skills"; then
      if [[ $root == .dsh ]]; then
        printf 'warning: legacy .dsh/skills -> %s; DSH ranks .dsh/skills (100) above .agents/skills (200), so the old entry shadows the universal install — %s\n' \
          "$(readlink -- "$base")" "$tail" >&2
      else
        printf 'warning: legacy %s/skills -> %s — %s\n' \
          "$root" "$(readlink -- "$base")" "$tail" >&2
      fi
    fi
    [[ -d $base ]] || continue
    for name in "${SKILLS[@]}"; do
      path=$base/$name
      if is_link_to "$path" "$REPO/skills/$name"; then
        if [[ $root == .dsh ]]; then
          printf 'warning: legacy .dsh/skills/%s points into this repository; DSH ranks .dsh/skills (100) above .agents/skills (200), so the old entry shadows the universal install — %s\n' \
            "$name" "$tail" >&2
        else
          printf 'warning: legacy %s/skills/%s points into this repository — %s\n' \
            "$root" "$name" "$tail" >&2
        fi
      elif [[ -d $path && ! -L $path && ! -L $project/$root && ! -L $base ]]; then
        printf 'warning: legacy %s/skills/%s is a real copy; it shadows the universal install — the next install removes it (archived)\n' \
          "$root" "$name" >&2
      fi
    done
  done
}

# Install modes clear legacy entries that shadow the universal install:
# symlinks into this repository are removed (a symlink carries no local
# content); real bundle copies are archived before removal, so local
# knowledge survives. Symlinked roots/bases pointing elsewhere are never
# followed. --dry-run prints the plan without writing.
legacy_cleanup() {
  local root base name path target archive_dir
  [[ -n ${HOME:-} ]] || die "HOME is not set"
  archive_dir=$HOME/.dsh/state/ontoship/legacy-archive/$(basename -- "$project")-$(date +%s)-$$
  for root in "${LEGACY_ROOTS[@]}"; do
    # A symlinked root or base lives outside the project: never follow it.
    [[ ! -L $project/$root ]] || continue
    base=$project/$root/skills
    if is_link_to "$base" "$REPO/skills"; then
      target=$(readlink -- "$base")
      if ((dry_run)); then
        printf 'would remove legacy %s/skills -> %s\n' "$root" "$target"
      else
        rm -f -- "$base"
        printf 'removed legacy %s/skills -> %s\n' "$root" "$target"
      fi
    fi
    [[ -d $base && ! -L $base ]] || continue
    for name in "${SKILLS[@]}"; do
      path=$base/$name
      if is_link_to "$path" "$REPO/skills/$name"; then
        target=$(readlink -- "$path")
        if ((dry_run)); then
          printf 'would remove legacy %s/skills/%s -> %s\n' "$root" "$name" "$target"
        else
          rm -f -- "$path"
          printf 'removed legacy %s/skills/%s -> %s\n' "$root" "$name" "$target"
        fi
      elif [[ -d $path && ! -L $path ]]; then
        # A real copy may carry local knowledge: archive before removal.
        # The path carries the root: same-named bundles from different roots
        # must never merge in the archive.
        if ((dry_run)); then
          printf 'would remove legacy copy %s/skills/%s (archive: %s)\n' \
            "$root" "$name" "$archive_dir/$root/$name"
        else
          mkdir -p -- "$archive_dir/$root" || die "legacy archive mkdir failed: $archive_dir/$root"
          cp -a -- "$path" "$archive_dir/$root/" || die "legacy archive failed: $path"
          rm -rf -- "$path"
          printf 'removed legacy copy %s/skills/%s (archived: %s)\n' \
            "$root" "$name" "$archive_dir/$root/$name"
        fi
      fi
    done
  done
}

# Global skills live once per machine in ~/.agents/skills, not in projects.
# An old project copy shadows the global one in DSH, so install modes remove
# it: a symlink into this repository is unlinked (the target stays), a real
# copy is archived first, and a symlink pointing elsewhere is named, not
# followed. --check reports a leftover without failing: the next install
# removes it.
global_skill_cleanup() {
  local name path target archive_dir
  [[ -n ${HOME:-} ]] || die "HOME is not set"
  archive_dir=$HOME/.dsh/state/ontoship/legacy-archive/$(basename -- "$project")-$(date +%s)-$$/global-skills
  for name in "${GLOBAL_SKILLS[@]}"; do
    path=$dest/$name
    if is_link_to "$path" "$REPO/skills/$name"; then
      target=$(readlink -- "$path")
      if ((dry_run)); then
        printf 'would remove project copy of global skill %s -> %s\n' "$name" "$target"
      else
        rm -f -- "$path"
        printf 'removed project copy of global skill %s -> %s\n' "$name" "$target"
      fi
    elif [[ -d $path && ! -L $path ]]; then
      if ((dry_run)); then
        printf 'would remove project copy of global skill %s (archive: %s/%s)\n' \
          "$name" "$archive_dir" "$name"
      else
        mkdir -p -- "$archive_dir" || die "global skill archive mkdir failed: $archive_dir"
        cp -a -- "$path" "$archive_dir/" || die "global skill archive failed: $path"
        rm -rf -- "$path"
        printf 'removed project copy of global skill %s (archived: %s/%s)\n' \
          "$name" "$archive_dir" "$name"
      fi
    elif [[ -L $path ]]; then
      printf 'warning: global skill %s points outside this repository: %s — удали вручную\n' \
        "$name" "$path" >&2
    fi
  done
}

global_skill_warnings() {
  local name path
  for name in "${GLOBAL_SKILLS[@]}"; do
    path=$dest/$name
    if [[ -e $path || -L $path ]]; then
      printf 'warning: global skill %s is present in the project: %s — the next install removes it\n' \
        "$name" "$path" >&2
    fi
  done
}

# Retired bundles: the core stopped shipping them, but an old install may
# still carry one (a link now dangling, or a detached copy with local edits).
# The finding follows legacy_warnings: report, never delete — removal is the
# operator's decision.
retired_warnings() {
  local name path root
  for name in "${RETIRED_SKILLS[@]}"; do
    path=$dest/$name
    if [[ -e $path || -L $path ]]; then
      printf 'warning: %s выведен — удали вручную: %s\n' "$name" "$path" >&2
    fi
    # The legacy roots carried the retired bundle too; keep naming it there.
    for root in "${LEGACY_ROOTS[@]}"; do
      path=$project/$root/skills/$name
      [[ -e $path || -L $path ]] || continue
      printf 'warning: %s выведен — удали вручную: %s\n' "$name" "$path" >&2
    done
  done
}

# The consumer's root pytest config decides whether the walk enters .agents:
# an explicit norecursedirs replaces pytest's defaults, so without `.*` or
# `.agents` a live .agents/worktrees entry breaks the root run with import
# file mismatch. pytest.ini wins over pyproject.toml, hence the fallback only
# when pytest.ini is absent. Report only: the consumer's config is untouched.
pytest_config_warnings() {
  local file mode
  if [[ -f $project/pytest.ini ]]; then
    file=$project/pytest.ini
    mode=ini
  elif [[ -f $project/pyproject.toml ]]; then
    file=$project/pyproject.toml
    mode=pyproject
  else
    return 0
  fi
  awk -v mode="$mode" -v name="${file##*/}" '
    function trim(s) {
      sub(/^[ \t]+/, "", s)
      sub(/[ \t]+$/, "", s)
      return s
    }
    function strip_comment(s,   i, c, q, out) {
      out = ""
      q = ""
      for (i = 1; i <= length(s); i++) {
        c = substr(s, i, 1)
        if (q != "") {
          out = out c
          if (c == "\\" && q == "\"") { i++; out = out substr(s, i, 1); continue }
          if (c == q) q = ""
          continue
        }
        if (c == "\"" || c == "\047") { q = c; out = out c; continue }
        if (c == "#") break
        out = out c
      }
      return out
    }
    function bracket_delta(s,   i, c, q, d) {
      d = 0
      q = ""
      for (i = 1; i <= length(s); i++) {
        c = substr(s, i, 1)
        if (q != "") {
          if (c == "\\" && q == "\"") { i++; continue }
          if (c == q) q = ""
          continue
        }
        if (c == "\"" || c == "\047") { q = c; continue }
        if (c == "[") d++
        else if (c == "]") d--
      }
      return d
    }
    function has_content(s,   t) {
      t = s
      gsub(/["\[\],]/, "", t)
      gsub("\047", "", t)
      gsub(/[ \t\r\n]/, "", t)
      return length(t) > 0
    }
    function has_exclusion(s,   t, n, i, arr) {
      t = s
      gsub(/["\[\],]/, " ", t)
      gsub("\047", " ", t)
      gsub(/[\r\n\t]/, " ", t)
      n = split(t, arr, " ")
      for (i = 1; i <= n; i++) {
        if (arr[i] == ".*" || arr[i] == ".agents" || arr[i] == ".agents/") return 1
      }
      return 0
    }
    function store() {
      k = trim(cur_key)
      if (k == "norecursedirs") {
        no_rec = 1
        no_rec_line = cur_line
        no_rec_val = cur_val
      } else if (k == "testpaths" && has_content(cur_val)) {
        testpaths = 1
      }
      cur_key = ""
      cur_val = ""
      collecting = 0
      depth = 0
    }
    {
      line = $0
      if (mode == "ini") {
        if (line ~ /^[ \t]*\[[^]]*\][ \t]*$/) {
          if (cur_key != "") store()
          inside = 0
          sec = line
          sub(/^[ \t]*\[/, "", sec)
          sub(/\][ \t]*$/, "", sec)
          if (trim(sec) == "pytest") inside = 1
          next
        }
        if (!inside) next
        if (line ~ /^[ \t]*$/) { if (cur_key != "") store(); next }
        if (line ~ /^[ \t]*[#;]/) next
        if (line ~ /^[ \t]+/ && cur_key != "") {
          cur_val = cur_val "\n" line
          next
        }
        if (line ~ /^[ \t]+/) next
        if (cur_key != "") store()
        eq = index(line, "=")
        if (eq > 0) {
          cur_key = substr(line, 1, eq - 1)
          cur_line = NR
          cur_val = substr(line, eq + 1)
        }
        next
      }
      clean = strip_comment(line)
      if (collecting) {
        cur_val = cur_val "\n" clean
        depth += bracket_delta(clean)
        if (depth <= 0) store()
        next
      }
      if (clean ~ /^[ \t]*\[[^]]*\][ \t]*$/) {
        inside = 0
        sec = clean
        sub(/^[ \t]*\[/, "", sec)
        sub(/\][ \t]*$/, "", sec)
        if (trim(sec) == "tool.pytest.ini_options") inside = 1
        next
      }
      if (!inside) next
      if (clean ~ /^[ \t]*$/) next
      if (clean ~ /^[ \t]*[A-Za-z0-9_.-]+[ \t]*=/) {
        eq = index(clean, "=")
        cur_key = substr(clean, 1, eq - 1)
        cur_line = NR
        cur_val = substr(clean, eq + 1)
        depth = bracket_delta(cur_val)
        if (depth > 0) collecting = 1
        else store()
      }
    }
    END {
      if (mode == "ini" && cur_key != "") store()
      if (!no_rec || testpaths || has_exclusion(no_rec_val)) exit
      shown = no_rec_val
      gsub(/[ \t\r\n]+/, " ", shown)
      sub(/^ /, "", shown)
      sub(/ $/, "", shown)
      printf "warning: %s:%d: norecursedirs = %s does not exclude .* or .agents — pytest walks .agents/worktrees, and a live worktree there fails the root run with import file mismatch\n", name, no_rec_line, shown
    }
  ' "$file" >&2
}

check() {
  local drift=0 pack_drift=0 name path entry reason
  legacy_warnings
  legacy_config_warning
  retired_warnings
  global_skill_warnings
  pytest_config_warnings
  for name in "${SKILLS[@]}"; do
    path=$dest/$name
    if is_link_to "$path" "$REPO/skills/$name"; then
      printf 'ok %s (link)\n' "$name"
    elif is_copy_of "$path" "$REPO/skills/$name"; then
      printf 'ok %s (copy)\n' "$name"
    else
      printf 'drift: %s: %s\n' "$name" "$(describe_entry "$path")" >&2
      drift=$((drift + 1))
    fi
  done
  # Installed packs are validated by the contract, not compared to a source:
  # a detached pack outlives its source repository. No packs dir — no packs.
  # A non-directory at the packs root is named, not silently skipped.
  if [[ -e $packs_dest || -L $packs_dest ]]; then
    if [[ ! -d $packs_dest ]]; then
      printf 'drift: packs: not a directory\n' >&2
      pack_drift=$((pack_drift + 1))
    else
      command -v python3 >/dev/null 2>&1 || die "required tool not found: python3"
      [[ -f $pack_validator ]] || die "pack validator missing: $pack_validator"
      for entry in "$packs_dest"/*; do
        [[ -e $entry || -L $entry ]] || continue
        name=$(basename -- "$entry")
        # Имя с ФС недоверено: управляющие символы заменяются маркером,
        # чтобы отчёт оставался построчным (идиома валидатора).
        safe_name=${name//[[:cntrl:]]/·}
        if [[ ! -d $entry ]]; then
          printf 'drift: pack %s: not a directory\n' "$safe_name" >&2
          pack_drift=$((pack_drift + 1))
          continue
        fi
        if reason=$(python3 "$pack_validator" "$entry" 2>&1 >/dev/null); then
          printf 'ok pack %s\n' "$safe_name"
        else
          printf 'drift: pack %s: %s\n' "$safe_name" "${reason#pack: }" >&2
          pack_drift=$((pack_drift + 1))
        fi
      done
    fi
  fi
  if ((drift > 0)); then
    printf 'check: %d skill(s) drifted\n' "$drift" >&2
  fi
  if ((pack_drift > 0)); then
    printf 'check: %d pack(s) drifted\n' "$pack_drift" >&2
  fi
  if ((drift > 0 || pack_drift > 0)); then
    return 1
  fi
  printf 'check: ok\n'
}

# Refuse the whole run rather than half-install or destroy a detached copy.
preflight_install() {
  local name path parent=$project/.agents
  # mkdir -p cannot repair a file or a dangling link on the way to the root.
  if [[ ( -e $parent || -L $parent ) && ! -d $parent ]]; then
    die "refusing to replace a non-directory: $parent"
  fi
  if [[ ( -e $dest || -L $dest ) && ! -d $dest ]]; then
    die "refusing to replace a non-directory: $dest"
  fi
  for name in "${SKILLS[@]}"; do
    path=$dest/$name
    if [[ $mode == copy ]]; then
      if [[ -L $path || ! -e $path ]]; then
        continue
      fi
      [[ -d $path ]] || die "refusing to replace a non-directory: $path"
      is_copy_of "$path" "$REPO/skills/$name" ||
        die "copy differs: $path (remove it to reinstall)"
    else
      if [[ -e $path && ! -L $path ]]; then
        die "refusing to replace a non-symlink: $path (remove it, or use --copy/--check)"
      fi
    fi
  done
}

install_links() {
  local name path src
  for name in "${SKILLS[@]}"; do
    path=$dest/$name
    src=$REPO/skills/$name
    if is_link_to "$path" "$src"; then
      printf 'unchanged %s\n' "$name"
      continue
    fi
    if [[ -L $path ]]; then
      rm -f -- "$path"
    fi
    ln -s -- "$src" "$path"
    printf 'linked %s -> %s\n' "$name" "$src"
  done
}

# Mirror install_links without touching the disk; the wording never claims a write.
plan_links() {
  local name path src
  [[ -d $dest ]] || printf 'would create %s\n' "$dest"
  for name in "${SKILLS[@]}"; do
    path=$dest/$name
    src=$REPO/skills/$name
    if is_link_to "$path" "$src"; then
      printf 'would leave %s unchanged\n' "$name"
    else
      printf 'would link %s -> %s\n' "$name" "$src"
    fi
  done
}

install_copies() {
  local name path src
  for name in "${SKILLS[@]}"; do
    path=$dest/$name
    src=$REPO/skills/$name
    if is_copy_of "$path" "$src"; then
      printf 'unchanged %s\n' "$name"
      continue
    fi
    if [[ -L $path ]]; then
      rm -f -- "$path"
    fi
    cp -a -- "$src" "$path"
    # A detached install carries sources, not this machine's bytecode.
    find "$path" -type d -name __pycache__ -prune -exec rm -rf -- {} +
    find "$path" -type f -name '*.pyc' -delete
    printf 'copied %s -> %s\n' "$name" "$path"
  done
}

# Mirror install_copies without touching the disk; the wording never claims a write.
plan_copies() {
  local name path
  [[ -d $dest ]] || printf 'would create %s\n' "$dest"
  for name in "${SKILLS[@]}"; do
    path=$dest/$name
    if is_copy_of "$path" "$REPO/skills/$name"; then
      printf 'would leave %s unchanged\n' "$name"
    else
      printf 'would copy %s -> %s\n' "$name" "$path"
    fi
  done
}

# Pack channel: one validated pack per run, link or copy by mode. The
# preflight refuses the whole run rather than half-install or destroy a
# detached copy — the same contour as the core channel.
preflight_pack() {
  local parent=$project/.agents target=$packs_dest/$pack_name
  if [[ ( -e $parent || -L $parent ) && ! -d $parent ]]; then
    die "refusing to replace a non-directory: $parent"
  fi
  if [[ ( -e $packs_dest || -L $packs_dest ) && ! -d $packs_dest ]]; then
    die "refusing to replace a non-directory: $packs_dest"
  fi
  if [[ $mode == copy ]]; then
    if [[ -L $target || ! -e $target ]]; then
      return 0
    fi
    [[ -d $target ]] || die "refusing to replace a non-directory: $target"
    is_copy_of "$target" "$pack_source" ||
      die "copy differs: $target (remove it to reinstall)"
  else
    if [[ -e $target && ! -L $target ]]; then
      die "refusing to replace a non-symlink: $target (remove it, or use --copy/--check)"
    fi
  fi
}

install_pack_link() {
  local target=$packs_dest/$pack_name
  if is_link_to "$target" "$pack_source"; then
    printf 'unchanged pack %s\n' "$pack_name"
    return 0
  fi
  if [[ -L $target ]]; then
    rm -f -- "$target"
  fi
  ln -s -- "$pack_source" "$target"
  printf 'linked pack %s -> %s\n' "$pack_name" "$pack_source"
}

install_pack_copy() {
  local target=$packs_dest/$pack_name
  if is_copy_of "$target" "$pack_source"; then
    printf 'unchanged pack %s\n' "$pack_name"
    return 0
  fi
  if [[ -L $target ]]; then
    rm -f -- "$target"
  fi
  cp -a -- "$pack_source" "$target"
  # The source's VCS internals never travel: a fresh copy is content only.
  find "$target" -name .git -prune -exec rm -rf -- {} +
  find "$target" -type d -name __pycache__ -prune -exec rm -rf -- {} +
  find "$target" -type f -name '*.pyc' -delete
  printf 'copied pack %s -> %s\n' "$pack_name" "$target"
}

# Mirror the pack install without touching the disk; the wording never
# claims a write.
plan_pack() {
  local target=$packs_dest/$pack_name
  [[ -d $packs_dest ]] || printf 'would create %s\n' "$packs_dest"
  if [[ $mode == copy ]]; then
    if is_copy_of "$target" "$pack_source"; then
      printf 'would leave pack %s unchanged\n' "$pack_name"
    else
      printf 'would copy pack %s -> %s\n' "$pack_name" "$target"
    fi
  else
    if is_link_to "$target" "$pack_source"; then
      printf 'would leave pack %s unchanged\n' "$pack_name"
    else
      printf 'would link pack %s -> %s\n' "$pack_name" "$pack_source"
    fi
  fi
}

# The version stamp is the same fact upgrade apply writes: the shipped
# version, the channel, the layout (install.sh writes unknown — the active
# layout is the calling session's fact, decision 7), the packages and the
# date. The version is describe of this checkout: a tag, a dev description or
# a bare sha; a checkout without git names it unknown.
producer_version() {
  local value
  if value=$(git -C "$REPO" describe --tags --always 2>/dev/null) && [[ -n $value ]]; then
    printf '%s' "$value"
  else
    printf 'unknown'
  fi
}

write_stamp() {
  local file=$project/.agents/ontoship.json version date content
  version=$(producer_version)
  date=$(date +%F)
  content=$(printf '{\n  "schema": "ontoship-stamp/1",\n  "version": "%s",\n  "channel": "%s",\n  "layout": "unknown",\n  "packages": [],\n  "date": "%s"\n}\n' \
    "$version" "$mode" "$date")
  if [[ -f $file ]] && cmp -s <(printf '%s\n' "$content") "$file"; then
    printf 'unchanged stamp %s\n' "$file"
    return 0
  fi
  printf '%s\n' "$content" > "$file"
  printf 'stamped %s (%s)\n' "$file" "$version"
}

case $mode in
  check)
    check
    ;;
  link | copy)
    if ((dry_run)); then
      pytest_config_warnings
    fi
    if ((pack_requested)); then
      preflight_pack
      if ((dry_run)); then
        plan_pack
      else
        mkdir -p -- "$packs_dest"
        if [[ $mode == copy ]]; then
          install_pack_copy
        else
          install_pack_link
        fi
      fi
    else
      preflight_install
      legacy_cleanup
      legacy_config_cleanup
      global_skill_cleanup
      if ((dry_run)); then
        if [[ $mode == copy ]]; then
          plan_copies
        else
          plan_links
        fi
        printf 'would write %s\n' "$project/.agents/ontoship.json"
      else
        mkdir -p -- "$dest"
        if [[ $mode == copy ]]; then
          install_copies
        else
          install_links
        fi
        write_stamp
      fi
    fi
    ;;
esac
