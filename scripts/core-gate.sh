#!/usr/bin/env bash
# sankoch — the kernel-safe source gate (2.9.19, audit A3-4).
#
# The [lib.core] modules (cyrius.cyml, the only list) are what the AGNOS initrd loader links: no
# alloc, no syscalls, no mutex, no stdlib. programs/core_smoke.cyr cannot see a violation, because
# `cyrius build` prepends the [deps] stdlib to every compile, so alloc, mutex_* and sys_* resolve
# and link; through 2.9.18 that invariant was held by review alone. This gate reads the modules'
# source (comments stripped) and fails on:
#   - any call to a name that is neither a [lib.core] function nor a compiler builtin
#     (load8/16/32/64, store8/16/32/64, sizeof): so no stdlib helper, memcpy and memset included;
#   - any mention of alloc, alloc_via, _sankoch_alloc*, syscall, sys_*, mutex_*, _sankoch_lock or
#     _sankoch_unlock, called or not (a function pointer is a dependency too).
#
#   bash scripts/core-gate.sh              # gate the modules as they are
#   bash scripts/core-gate.sh --self-test  # each forbidden form planted in a copy must fail it
#
# No Python (CI rule): bash, awk, sed and grep. Patterns avoid bare parentheses, so ugrep and GNU
# grep read them alike.
set -euo pipefail
cd "$(dirname "$0")/.."

core_modules() {
    awk '/^\[lib\.core\]/ { on = 1; next } /^\[/ { on = 0 } on' cyrius.cyml \
      | grep -o '"src/[^"]*"' | tr -d '"'
}

# The gate over the files named in "$@". Prints what it finds; returns 1 on a violation.
gate() {
    local src fns calls bad deny
    src=$(cat "$@" | sed 's/#.*$//')
    fns=$(printf '%s\n' "$src" | grep -oE '^[[:space:]]*fn [A-Za-z_][A-Za-z0-9_]*' | awk '{ print $2 }' | sort -u)
    calls=$(printf '%s\n' "$src" | grep -oE '[A-Za-z_][A-Za-z0-9_]*[[:space:]]*[(]' \
      | sed -E 's/[[:space:]]*[(]$//' | sort -u)
    bad=""
    for c in $calls; do
        case "$c" in
            if|elif|while|for|return|switch|match|fn|loop) continue ;;
            load8|load16|load32|load64|store8|store16|store32|store64|sizeof) continue ;;
        esac
        if ! printf '%s\n' "$fns" | grep -qx "$c"; then bad="$bad $c"; fi
    done
    deny=$(printf '%s\n' "$src" \
      | grep -noE '\b(alloc|alloc_via|syscall|_sankoch_lock|_sankoch_unlock)\b|\b_sankoch_alloc[A-Za-z0-9_]*|\bsys_[A-Za-z0-9_]+|\bmutex_[A-Za-z0-9_]+' \
      || true)
    if [ -n "$bad" ] || [ -n "$deny" ]; then
        [ -n "$bad" ] && echo "core-gate: calls outside [lib.core] and the builtins:$bad"
        [ -n "$deny" ] && { echo "core-gate: forbidden in [lib.core] (line in the concatenation):"; printf '  %s\n' $deny; }
        return 1
    fi
    return 0
}

mapfile -t MODS < <(core_modules)
[ "${#MODS[@]}" -gt 0 ] || { echo "core-gate: no [lib.core] modules in cyrius.cyml"; exit 1; }

if [ "${1:-}" = "--self-test" ]; then
    mkdir -p build
    tmp=$(mktemp -d build/core-gate.XXXXXX)
    trap 'rm -rf "$tmp"' EXIT
    fails=0
    # Each mutant goes at the top of lz4_decompress's body, the call core_smoke exercises.
    while IFS= read -r line; do
        for m in "${MODS[@]}"; do cp "$m" "$tmp/$(basename "$m")"; done
        awk -v ins="$line" '{ print } /^fn lz4_decompress\(/ { print "    " ins }' \
          src/lz4_decode.cyr > "$tmp/lz4_decode.cyr"
        if gate "$tmp"/*.cyr > /dev/null; then
            echo "core-gate self-test: NOT caught: $line"
            fails=$((fails + 1))
        fi
    done <<'EOF'
var junk = alloc(64);
var j2 = alloc_via(0, 64);
var j3 = _sankoch_alloc(64);
syscall(39);
sys_write(1, dst, 1);
var mm = 0; mutex_lock(&mm);
_sankoch_lock();
memcpy(dst, src, 1);
var f = &alloc;
EOF
    if ! gate "${MODS[@]}" > /dev/null; then
        echo "core-gate self-test: the clean modules fail the gate"
        fails=$((fails + 1))
    fi
    if [ "$fails" -ne 0 ]; then exit 1; fi
    echo "core-gate self-test: every planted form caught, the clean modules pass"
    exit 0
fi

if gate "${MODS[@]}"; then
    echo "core-gate: ${#MODS[@]} [lib.core] modules call only themselves and builtins: no alloc, syscalls or mutex"
else
    exit 1
fi
