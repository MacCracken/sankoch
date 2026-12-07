# checksum_cpuid.S — CPUID for sankoch's checksum dispatch: _checksum_cpuid (src/checksum.cyr, 2.9.4;
# 2.8.5's _crc32_cpuid1, generalised to any leaf and taken from this file instead of typed bytes).
#
# This file is the whole asm block: scripts/simd-asm.sh assembles it and emits the bytes between the
# BEGIN / END checksum_cpuid.S markers, and each `#@` line becomes that Cyrius line. Intel syntax.
#
#   rax = leaf    CPUID leaf, sub-leaf 0
#   rdi = out     16 bytes: EBX at [0..8), ECX at [8..16), each zero-extended
#
# cpuid writes rax, rbx, rcx and rdx. rbx is callee-saved everywhere and rdi on Win64, so both are
# pushed around the block; rax, rcx and rdx are caller-saved.

        .intel_syntax noprefix
        .text
        .globl  checksum_cpuid
checksum_cpuid:
        push    rdi
#@ param_load(rax, 0);
#@ param_load(rdi, 1);
        push    rbx
        xor     ecx, ecx
        cpuid
        mov     [rdi], rbx
        mov     [rdi + 8], rcx
        pop     rbx
        pop     rdi
