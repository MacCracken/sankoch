#!/bin/sh
# simd-asm.sh — provenance for every machine-code routine in src/ (2.9.4; was crc32-clmul-asm.sh,
# 2.8.5). Cyrius has no SSE / NEON mnemonics, so these routines are raw bytes inside `asm { }` blocks.
# Each whole block (the pushes and pops around it included) comes from one source file under
# docs/sources/, assembled by GNU as, never typed by hand. A `#@ <line>` in a source becomes that
# Cyrius line in the block: param_load, which the compiler turns into a load of the parameter from
# its prologue slot. Local only (needs binutils with an aarch64 assembler; gcc for the x86 native
# checks; qemu-aarch64 for the aarch64 one).
#
#   scripts/simd-asm.sh <name>     print the Cyrius byte lines for routine <name>
#   scripts/simd-asm.sh --list     the routines: name, arch, source, file in src/, registers (simd / gpr)
#   scripts/simd-asm.sh --no-simd  C-40: src/lib.cyr built with -D SANKOCH_NO_SIMD contains no routine
#                                  marked simd, for x86_64 and (2.9.12) aarch64 (needs the x86_64
#                                  binutils and binutils-aarch64-linux-gnu; run in CI)
#   scripts/simd-asm.sh --check    for every routine:
#     1. transcription: the lines between `# BEGIN <name>.S` and `# END <name>.S` in its src/ file are
#        exactly what the source assembles to;
#     2. binary: the block, with each param_load assembled as the frame load it must compile to
#        (x86_64 `mov reg, [rbp - 8(i+1)]`, aarch64 `ldur reg, [x29, #-8(i+1)]`), occurs in a binary
#        cyrius builds from src/lib.cyr for that arch, so the compiler emitted the bytes unchanged and
#        the parameters arrive where the routine reads them;
#     3. math: natively where the CPU has the instructions, docs/sources/crc32-pclmul/check.c (fold +
#        table finish == bitwise CRC-32) and docs/sources/adler32-simd/check.c (the kernels' sums ==
#        bytewise Adler-32); and tests/tcyr/checksum.tcyr cross-built for aarch64 under qemu-aarch64
#        (2.9.21: through 2.9.20 this line promised the aarch64 run and the script did not make it).
#
# --no-simd and --check look at a build of src/lib.cyr with CYRIUS_DCE=0 (2.10.8). Nothing in the library is
# reachable from an entry, and from cyrius 6.8.6 on a build leaves such code out unless told not to. So in
# 2.10.7 --check was red, and --no-simd was green whatever the image would have held. The routines that
# --no-simd allows must be in the image now, or it holds no library code to judge.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
W=build/simd
mkdir -p "$W"

# name | arch | source | src file | registers: simd (vector state; compiled out by SANKOCH_NO_SIMD) or gpr
routines() {
    cat <<'EOF'
checksum_cpuid x86_64 docs/sources/cpu/checksum_cpuid.S src/checksum.cyr gpr
crc32_fold x86_64 docs/sources/crc32-pclmul/crc32_fold.S src/checksum.cyr simd
adler32_ssse3 x86_64 docs/sources/adler32-simd/adler32_ssse3.S src/checksum.cyr simd
checksum_isar0 aarch64 docs/sources/cpu/checksum_isar0.S src/checksum.cyr gpr
crc32_arm aarch64 docs/sources/crc32-arm/crc32_arm.S src/checksum.cyr gpr
crc32_arm3 aarch64 docs/sources/crc32-arm/crc32_arm3.S src/checksum.cyr simd
adler32_neon aarch64 docs/sources/adler32-simd/adler32_neon.S src/checksum.cyr simd
EOF
}

field() { routines | awk -v n="$1" -v f="$2" '$1 == n { print $f }'; }

need() { for t in "$@"; do command -v "$t" >/dev/null 2>&1 || { echo "ERROR: missing '$t'"; exit 1; }; done; }

# Assemble <source> for <arch> with each `#@` line replaced by <placeholder mode>:
#   trap   — one trap instruction (int3 / brk #0xcafe), so the emitter can put the Cyrius line back;
#   frame  — the frame load param_load(reg, i) compiles to.
# Writes the object to $W/<name>.<mode>.o.
assemble() {
    name=$1; arch=$2; src=$3; mode=$4
    awk -v arch="$arch" -v mode="$mode" '
        /^#@ / {
            line = substr($0, 4)
            if (mode == "trap") { print (arch == "x86_64") ? "        int3" : "        brk 0xcafe"; next }
            if (line ~ /^param_load\(/) {
                gsub(/[ ;]/, "", line)
                split(line, m, /[(),]/)          # m[2] the register, m[3] the parameter index
                off = 8 * (m[3] + 1)
                if (arch == "x86_64") printf "        mov %s, QWORD PTR [rbp - %d]\n", m[2], off
                else printf "        ldur %s, [x29, #-%d]\n", m[2], off
                next
            }
            print "ERROR: unknown #@ line: " line > "/dev/stderr"; exit 1
        }
        { print }' "$src" > "$W/$name.$mode.S" || return 1
    if [ "$arch" = x86_64 ]; then
        as --64 -o "$W/$name.$mode.o" "$W/$name.$mode.S"
    else
        aarch64-linux-gnu-as -march=armv8-a+crc+crypto -o "$W/$name.$mode.o" "$W/$name.$mode.S"
    fi
}

objdump_for() { if [ "$1" = x86_64 ]; then echo objdump; else echo aarch64-linux-gnu-objdump; fi; }

# The Cyrius lines for routine <name>.
emit() {
    name=$1; arch=$(field "$name" 2); src=$(field "$name" 3)
    [ -n "$src" ] || { echo "ERROR: no routine '$name'" >&2; return 1; }
    assemble "$name" "$arch" "$src" trap || return 1
    grep '^#@ ' "$src" | cut -c4- > "$W/$name.lines"
    if [ "$arch" = x86_64 ]; then dis="objdump -d -M intel --insn-width=16"; else dis="aarch64-linux-gnu-objdump -d"; fi
    $dis "$W/$name.trap.o" | awk -F'\t' -v arch="$arch" -v lines="$W/$name.lines" '
        /^ *[0-9a-f]+:\t/ {
            ins = $3
            for (k = 4; k <= NF; k++) ins = ins " " $k
            sub(/ *\/\/.*$/, "", ins); gsub(/[ \t]+/, " ", ins); sub(/ +$/, "", ins)
            if (ins ~ /^int3/ || ins ~ /^brk #0xcafe/) {
                getline l < lines; print "        " l; next
            }
            out = "        "
            if (arch == "x86_64") {
                n = split($2, b, " ")
                for (i = 1; i <= n; i++) if (b[i] != "") out = out "0x" b[i] "; "
            } else {
                w = $2; gsub(/ /, "", w)
                out = out "0x" substr(w, 7, 2) "; 0x" substr(w, 5, 2) "; 0x" substr(w, 3, 2) "; 0x" substr(w, 1, 2) "; "
            }
            sub(/ $/, "", out)
            printf "%-56s # %s\n", out, ins
        }'
}

# Every byte of <name>'s block with the param_loads as frame loads, as hex.
frame_hex() {
    name=$1; arch=$(field "$name" 2); src=$(field "$name" 3)
    assemble "$name" "$arch" "$src" frame || return 1
    if [ "$arch" = x86_64 ]; then
        objcopy -O binary -j .text "$W/$name.frame.o" "$W/$name.frame.bin"
    else
        aarch64-linux-gnu-objcopy -O binary -j .text "$W/$name.frame.o" "$W/$name.frame.bin"
    fi
    od -An -v -tx1 "$W/$name.frame.bin" | tr -d ' \n'
}

# Occurrences of the bytes given as the hex string $2 in the file $1 (one byte a line through od, so
# any POSIX awk, mawk included, holds it: CI runs --no-simd on ubuntu).
occurrences() {
    od -An -v -tx1 -w1 "$1" | awk -v w="$2" '
        BEGIN { n = length(w) / 2; for (i = 1; i <= n; i++) nd[i] = substr(w, 2 * i - 1, 2) }
        { h[NR] = $1 }
        END {
            c = 0
            for (i = 1; i <= NR - n + 1; i++) {
                if (h[i] != nd[1]) continue
                ok = 1
                for (j = 2; j <= n; j++) if (h[i + j - 1] != nd[j]) { ok = 0; break }
                if (ok) c++
            }
            print c
        }'
}

no_simd() {
    need as objdump objcopy od awk aarch64-linux-gnu-as aarch64-linux-gnu-objcopy
    r=0
    for arch in x86_64 aarch64; do
        bin="$W/sankoch-nosimd-$arch"
        flag=""; [ "$arch" = aarch64 ] && flag="--aarch64"
        if ! CYRIUS_DCE=0 CYRIUS_NO_WARN_PIN_DRIFT=1 cyrius build $flag -D SANKOCH_NO_SIMD src/lib.cyr "$bin" > "$W/build-nosimd-$arch.log" 2>&1; then
            echo "FAIL: cyrius build $flag -D SANKOCH_NO_SIMD src/lib.cyr (see $W/build-nosimd-$arch.log)"; r=1; continue
        fi
        for name in $(routines | awk -v a="$arch" '$2 == a { print $1 }'); do
            want=$(frame_hex "$name") || { r=1; continue; }
            n=$(occurrences "$bin" "$want")
            if [ "$(field "$name" 5)" = simd ]; then
                if [ "$n" -eq 0 ]; then echo "ok: $name: absent from the $arch -D SANKOCH_NO_SIMD image"
                else echo "FAIL: $name: a vector routine is in the $arch -D SANKOCH_NO_SIMD image ($n occurrence(s))"; r=1; fi
            elif [ "$n" -ge 1 ]; then
                echo "ok: $name: general-purpose registers only, allowed ($n occurrence(s))"
            else
                echo "FAIL: $name: not in the $arch image, which it should be: is the library's code in it at all?"; r=1
            fi
        done
    done
    [ "$r" -eq 0 ] && echo "simd-asm --no-simd: PASS" || echo "simd-asm --no-simd: FAIL"
    return $r
}

case "${1:-}" in
    --list) routines; exit 0 ;;
    --check) ;;
    --no-simd) no_simd; exit $? ;;
    "") echo "usage: $0 <name> | --list | --check | --no-simd"; exit 2 ;;
    *) need as objdump awk; emit "$1"; exit $? ;;
esac

need as objdump objcopy od awk aarch64-linux-gnu-as aarch64-linux-gnu-objdump aarch64-linux-gnu-objcopy
rc=0

# 1. Transcription.
for name in $(routines | awk '{ print $1 }'); do
    file=$(field "$name" 4)
    emit "$name" > "$W/$name.expected" || { rc=1; continue; }
    awk -v b="# BEGIN $name.S" -v e="# END $name.S" 'index($0, e) { f = 0 } f { print } index($0, b) { f = 1 }' \
        "$file" > "$W/$name.actual"
    if [ ! -s "$W/$name.actual" ]; then
        echo "FAIL: $name: no BEGIN / END $name.S markers in $file"; rc=1
    elif diff -u "$W/$name.expected" "$W/$name.actual" > "$W/$name.diff"; then
        echo "ok: $name: $file carries exactly the assembled bytes ($(grep -c '0x' "$W/$name.actual") instructions, $(grep -c 'param_load' "$W/$name.actual") param_load)"
    else
        echo "FAIL: $name: $file differs from $(field "$name" 3):"; cat "$W/$name.diff"; rc=1
    fi
done

# 2. Binary: every block, param_loads as frame loads, inside a binary cyrius built from src/lib.cyr.
for arch in x86_64 aarch64; do
    names=$(routines | awk -v a="$arch" '$2 == a { print $1 }')
    [ -n "$names" ] || continue
    bin="$W/sankoch-$arch"
    flag=""; [ "$arch" = aarch64 ] && flag="--aarch64"
    if ! CYRIUS_DCE=0 CYRIUS_NO_WARN_PIN_DRIFT=1 cyrius build $flag src/lib.cyr "$bin" > "$W/build-$arch.log" 2>&1; then
        echo "FAIL: cyrius build $flag src/lib.cyr (see $W/build-$arch.log)"; rc=1; continue
    fi
    for name in $names; do
        want=$(frame_hex "$name") || { rc=1; continue; }
        n=$(occurrences "$bin" "$want")
        if [ "$n" -ge 1 ]; then
            echo "ok: $name: the block occurs in the $arch binary as assembled ($n occurrence(s), $(( ${#want} / 2 )) bytes, param_loads as frame loads)"
        else
            echo "FAIL: $name: the $arch binary does not contain the assembled block (param_load slot layout changed, or the compiler altered the bytes)"; rc=1
        fi
    done
done

# 3. Math, natively.
if command -v gcc >/dev/null 2>&1 && grep -q pclmulqdq /proc/cpuinfo 2>/dev/null; then
    { awk '!/^#@ /' docs/sources/crc32-pclmul/crc32_fold.S; printf '        ret\n'; } > "$W/fold_ret.S"
    if gcc -O2 -o "$W/crc_check" docs/sources/crc32-pclmul/check.c "$W/fold_ret.S" && "$W/crc_check"; then
        echo "ok: crc32_fold: fold + table finish == bitwise CRC-32 (native)"
    else
        echo "FAIL: crc32_fold native check"; rc=1
    fi
else
    echo "SKIP: crc32_fold native check (needs gcc and a PCLMULQDQ CPU)"
fi
if command -v gcc >/dev/null 2>&1 && grep -qw ssse3 /proc/cpuinfo 2>/dev/null; then
    { awk '!/^#@ /' docs/sources/adler32-simd/adler32_ssse3.S; printf '        ret\n'; } > "$W/ssse3_ret.S"
    if gcc -O2 -o "$W/ssse3_check" docs/sources/adler32-simd/check.c "$W/ssse3_ret.S" && "$W/ssse3_check"; then
        echo "ok: adler32_ssse3: the kernel's sums == bytewise Adler-32 (native)"
    else
        echo "FAIL: adler32_ssse3 native check"; rc=1
    fi
else
    echo "SKIP: adler32_ssse3 native check (needs gcc and an SSSE3 CPU)"
fi

# The aarch64 routines' math (2.9.21, audit A10-5: the header promised it, and through 2.9.20 only
# CI's separate qemu step ran it): tests/tcyr/checksum.tcyr cross-built for aarch64 under qemu-aarch64,
# whose ID-register emulation chooses CRC32X, the PMULL merge and the NEON Adler-32 kernel, each held
# by the suite to the portable path's result. qemu's timing is its translator's; only the results count.
if command -v qemu-aarch64 >/dev/null 2>&1; then
    if CYRIUS_NO_WARN_PIN_DRIFT=1 cyrius build --aarch64 tests/tcyr/checksum.tcyr "$W/checksum-aarch64" >/dev/null 2>&1 \
      && qemu-aarch64 "$W/checksum-aarch64" > "$W/checksum-aarch64.out" 2>&1; then
        echo "ok: crc32_arm / crc32_arm3 / adler32_neon: tests/tcyr/checksum.tcyr under qemu-aarch64 ($(grep -E 'passed' "$W/checksum-aarch64.out" | tail -1))"
    else
        echo "FAIL: tests/tcyr/checksum.tcyr cross-built for aarch64 under qemu-aarch64"; rc=1
    fi
else
    echo "SKIP: the aarch64 math (needs qemu-aarch64)"
fi

[ "$rc" -eq 0 ] && echo "simd-asm: PASS" || echo "simd-asm: FAIL"
exit $rc
