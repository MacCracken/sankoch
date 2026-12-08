// adler32_neon.S — the aarch64 NEON kernel behind sankoch's _adler32_neon (src/checksum.cyr, 2.9.12).
//
// This file is the whole asm block: scripts/simd-asm.sh assembles it (GNU as, -march=armv8-a) and
// emits the bytes between the BEGIN / END adler32_neon.S markers, and each `#@` line becomes that
// Cyrius line (param_load: the compiler loads the parameter from its frame slot). Natively the `#@`
// lines are comments and the AAPCS64 argument registers already hold the parameters, so
// docs/sources/adler32-simd/check.c links this same file on an aarch64 host (-DNEON).
//
//   x0 = data     input, no alignment needed (ld1)
//   x1 = nblocks  32-byte blocks to sum, >= 1, at most 173 (ADLER_NMAX / 32, so no lane overflows)
//   x2 = keys     32 bytes: the weights 32..1 as unsigned bytes (the SSSE3 kernel's first 32)
//   x3 = out      48 bytes: [0..16) the byte sums, [16..32) the weighted sums, [32..48) the prefix
//                 sums, each as four u32 lanes
//
// For blocks b_0 .. b_{n-1} of 32 bytes, with B_j the sum of block j's bytes and W_j = Σ (32 - i) b_j[i]:
//   out sums to  S1 = Σ B_j,  S2 = Σ W_j,  S3 = Σ_j Σ_{j' < j} B_j'
// and the caller adds  s2 += 32·n·s1 + 32·S3 + S2,  s1 += S1  (Adler-32's two sums, RFC 1950), as for
// the SSSE3 kernel. Lane bounds at n = 173: a byte-sum lane gets at most 8·255 a block (353 K); a
// weighted lane 2·(255·(32 + 16)) + 2·(255·(24 + 8)) = 40,800 a block (7.1 M); a prefix lane at most
// 173 · 353 K (61 M): all under 2^32. A u16 product lane holds at most 255·(32 + 16) = 12,240.
//
// Touches x0..x3 and v0..v4, v16..v19, v28, v29: never v8..v15, whose low halves AAPCS64 keeps
// callee-saved, nor x18 (the platform register on macOS and Windows).

        .text
        .globl  adler32_neon
adler32_neon:
#@ param_load(x0, 0);
#@ param_load(x1, 1);
#@ param_load(x2, 2);
#@ param_load(x3, 3);
        ld1     {v28.16b, v29.16b}, [x2]        // weights 32..17, 16..1
        movi    v16.4s, #0                      // byte sums
        movi    v17.4s, #0                      // weighted sums, bytes 0..7 and 16..23
        movi    v19.4s, #0                      // weighted sums, bytes 8..15 and 24..31
        movi    v18.4s, #0                      // prefix sums
1:
        ld1     {v0.16b, v1.16b}, [x0], #32
        add     v18.4s, v18.4s, v16.4s          // prefix += the byte sums of every earlier block
        uaddlp  v2.8h, v0.16b                   // byte pairs, eight u16
        uadalp  v2.8h, v1.16b
        uadalp  v16.4s, v2.8h
        umull   v3.8h, v0.8b, v28.8b            // bytes 0..7   x 32..25
        umlal   v3.8h, v1.8b, v29.8b            // bytes 16..23 x 16..9
        umull2  v4.8h, v0.16b, v28.16b          // bytes 8..15  x 24..17
        umlal2  v4.8h, v1.16b, v29.16b          // bytes 24..31 x 8..1
        uadalp  v17.4s, v3.8h                   // two accumulators: one uadalp a block on each chain
        uadalp  v19.4s, v4.8h
        subs    x1, x1, #1
        b.ne    1b
        add     v17.4s, v17.4s, v19.4s
        st1     {v16.4s, v17.4s, v18.4s}, [x3]  // no ret: the Cyrius function epilogue follows
