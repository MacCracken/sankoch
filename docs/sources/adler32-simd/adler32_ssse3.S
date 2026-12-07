# adler32_ssse3.S — the x86_64 SSSE3 kernel behind sankoch's _adler32_ssse3 (src/checksum.cyr, 2.9.4).
#
# This file is the whole asm block: scripts/simd-asm.sh assembles it and emits the bytes between the
# BEGIN / END adler32_ssse3.S markers in src/checksum.cyr, and a `#@` line becomes the Cyrius line
# after it (param_load: the compiler loads that parameter from its prologue slot). Natively the `#@`
# lines are comments and the System V argument registers already hold the parameters, so
# docs/sources/adler32-simd/check.c links this same file. Intel syntax, GNU as.
#
#   rdi = data     input, no alignment needed (every data load is movdqu)
#   rsi = nblocks  32-byte blocks to sum, >= 1, at most 173 (ADLER_NMAX / 32, so no lane overflows)
#   rdx = keys     48 bytes, 16-byte aligned (pmaddubsw / pmaddwd read them as memory operands):
#                  the weights 32..17 and 16..1 as signed bytes, then eight 16-bit ones
#   rcx = out      48 bytes: [0..16) the byte sums as two u64 lanes; [16..32) the weighted sums as
#                  four u32 lanes; [32..48) the prefix sums as two u64 lanes
#
# For blocks b_0 .. b_{n-1} of 32 bytes, with B_j the sum of block j's bytes and W_j = Σ (32 - i) b_j[i]:
#   out sums to  S1 = Σ B_j,  S2 = Σ W_j,  S3 = Σ_j Σ_{j' < j} B_j'
# and the caller adds  s2 += 32·n·s1 + 32·S3 + S2,  s1 += S1  (Adler-32's two sums, RFC 1950).
# Lane bounds at n = 173: a u32 lane of the weighted sums holds at most 173 · 4 · 255 · 32 = 5.6 M;
# pmaddubsw's i16 pairs at most 255 · (32 + 31) = 16,065 (no saturation).
#
# Only xmm0..xmm5 and rcx / rdx / rsi / rdi are touched: Win64 keeps xmm6..15, rsi and rdi
# callee-saved, and the block pushes rsi and rdi around itself.
#
#   xmm0 = byte sums (u64 lanes)   xmm1 = weighted sums (u32 lanes)   xmm2 = prefix sums (u64 lanes)
#   xmm3 = zero (psadbw)           xmm4, xmm5 = data

        .intel_syntax noprefix
        .text
        .globl  adler32_ssse3
adler32_ssse3:
        push    rsi
        push    rdi
#@ param_load(rdi, 0);
#@ param_load(rsi, 1);
#@ param_load(rdx, 2);
#@ param_load(rcx, 3);
        pxor    xmm0, xmm0
        pxor    xmm1, xmm1
        pxor    xmm2, xmm2
        pxor    xmm3, xmm3
1:
        paddq   xmm2, xmm0              # prefix += the byte sums of every earlier block
        movdqu  xmm4, [rdi]             # bytes 0..15
        movdqa  xmm5, xmm4
        psadbw  xmm5, xmm3              # their sum, two u64 lanes
        paddq   xmm0, xmm5
        pmaddubsw xmm4, [rdx]           # b[i] * (32 - i), pairs added: eight i16
        pmaddwd xmm4, [rdx + 32]        # pairs again: four i32
        paddd   xmm1, xmm4
        movdqu  xmm4, [rdi + 16]        # bytes 16..31
        movdqa  xmm5, xmm4
        psadbw  xmm5, xmm3
        paddq   xmm0, xmm5
        pmaddubsw xmm4, [rdx + 16]      # weights 16..1
        pmaddwd xmm4, [rdx + 32]
        paddd   xmm1, xmm4
        add     rdi, 32
        dec     rsi
        jnz     1b
        movdqu  [rcx], xmm0
        movdqu  [rcx + 16], xmm1
        movdqu  [rcx + 32], xmm2
        pop     rdi
        pop     rsi
