#!/usr/bin/env bash
# Top-level name census (2.9.0): every name a sankoch bundle declares — fn, var, const, struct,
# enum and enum member — checked against every other leaf of the pinned toolchain's stdlib.
# The stdlib is ONE global namespace, so a name sankoch shares with another leaf breaks any
# program that includes both, and a `const` beside a same-name `var` is a hard error. Run it at
# every pin move and before declaring a new public name (roadmap: "re-run the census at the pin").
#
#   bash scripts/name-census.sh [bundle] [libdir]
#     bundle  default dist/sankoch.cyr
#     libdir  default ~/.cyrius/versions/<cyrius.cyml pin>/lib
#
# Prints each shared name with the leaf that declares it; exit 0 when there is none, 1 otherwise.
set -u
cd "$(dirname "$0")/.." || exit 2
bundle=${1:-dist/sankoch.cyr}
pin=$(sed -n 's/^cyrius = "\([^"]*\)".*/\1/p' cyrius.cyml)
libdir=${2:-$HOME/.cyrius/versions/$pin/lib}
[ -f "$bundle" ] || { echo "name-census: no bundle $bundle" >&2; exit 2; }
[ -d "$libdir" ] || { echo "name-census: no stdlib at $libdir" >&2; exit 2; }

names() {   # top-level declarations of one file, one per line
    awk '
        /^[ \t]*#/ { next }
        inenum {
            if ($0 ~ /}/) { inenum = 0; next }
            if (match($0, /^[ \t]*[A-Za-z_][A-Za-z0-9_]*[ \t]*(=|;|,)/)) {
                s = substr($0, RSTART, RLENGTH); gsub(/[ \t=;,]/, "", s); print s
            }
            next
        }
        match($0, /^(pub[ \t]+)?(fn|var|const|struct|enum)[ \t]+[A-Za-z_][A-Za-z0-9_]*/) {
            s = substr($0, RSTART, RLENGTH); sub(/^(pub[ \t]+)?(fn|var|const|struct|enum)[ \t]+/, "", s); print s
            if ($0 ~ /^(pub[ \t]+)?enum[ \t]/ && $0 !~ /}/) { inenum = 1 }
        }
    ' "$1" | sort -u
}

ours=$(mktemp); theirs=$(mktemp)
trap 'rm -f "$ours" "$theirs"' EXIT
names "$bundle" > "$ours"
total=$(wc -l < "$ours")
hits=0
for leaf in "$libdir"/*.cyr; do
    case "$(basename "$leaf")" in sankoch*.cyr) continue ;; esac
    names "$leaf" > "$theirs"
    while read -r n; do
        [ -n "$n" ] || continue
        echo "shared: $n  ($(basename "$leaf"))"
        hits=$((hits + 1))
    done < <(comm -12 "$ours" "$theirs")
done
echo "name-census: $total top-level names in $bundle; $hits shared with $libdir"
[ "$hits" -eq 0 ]
