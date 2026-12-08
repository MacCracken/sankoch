# Compression — Source Citations

Every algorithm in sankoch traces to a published specification or paper.

## Core Specifications

| Spec | Title | Used By | URL |
|------|-------|---------|-----|
| RFC 1951 | DEFLATE Compressed Data Format Specification v1.3 | deflate.cyr, huffman.cyr | https://www.rfc-editor.org/rfc/rfc1951 |
| RFC 1950 | ZLIB Compressed Data Format Specification v3.3 | zlib.cyr | https://www.rfc-editor.org/rfc/rfc1950 |
| RFC 1952 | GZIP File Format Specification v4.3 | gzip.cyr | https://www.rfc-editor.org/rfc/rfc1952 |
| LZ4 Block Format | LZ4 Block Compression Format Description | lz4.cyr | https://github.com/lz4/lz4/blob/dev/doc/lz4_Block_format.md |
| LZ4 Frame Format | LZ4 Frame Format Description (with content checksum + multi-block; § Legacy frame, read since 2.9.14) | lz4_decode.cyr, lz4.cyr | https://github.com/lz4/lz4/blob/dev/doc/lz4_Frame_format.md |
| xxHash32 Spec | xxHash32 reference specification (stripe accumulators, primes) | checksum.cyr | https://github.com/Cyan4973/xxHash/blob/dev/doc/xxhash_spec.md |
| RFC 8878 | Zstandard Compression and the 'application/zstd' Media Type | zstd.cyr | https://www.rfc-editor.org/rfc/rfc8878 |
| .xz File Format | The .xz File Format Specification + LZMA/LZMA2 (Tukaani) | xz.cyr | https://tukaani.org/xz/xz-file-format.txt |
| .lzma (LZMA_Alone) | The .lzma header (properties, dictionary size, uncompressed size) over one LZMA stream; read as liblzma's `lzma_alone_decoder.c` reads it (2.9.14, ADR 0012) | xz.cyr | https://github.com/tukaani-project/xz/blob/master/doc/lzma-file-format.txt |
| bzip2 Format | bzip2/libbzip2 file format (BWT + MTF/RLE2 + Huffman) | bzip2.cyr | https://sourceware.org/bzip2/manual/manual.html |
| RFC 7932 | Brotli Compressed Data Format (incl. Appendix A dictionary; errata 6977) | brotli.cyr, brotli_dict.cyr | https://www.rfc-editor.org/rfc/rfc7932 |

## Foundational Papers

| Paper | Authors | Year | Relevance |
|-------|---------|------|-----------|
| A Universal Algorithm for Sequential Data Compression | Ziv, Lempel | 1977 | LZ77 — foundation of DEFLATE and LZ4 |
| Compression of Individual Sequences via Variable-Rate Coding | Ziv, Lempel | 1978 | LZ78 — background context |
| A Method for the Construction of Minimum-Redundancy Codes | Huffman | 1952 | Huffman coding — used in DEFLATE |
| Asymmetric Numeral Systems | Duda | 2009 | tANS/FSE — the entropy stage of Zstandard (zstd.cyr): decode shipped 2.5.0, encode 2.5.5 (arXiv:1311.2540) |

## Reference Implementations

| Implementation | Language | Notes |
|----------------|----------|-------|
| zlib (inflate.c, deflate.c) | C | Gailly & Adler — the canonical DEFLATE impl |
| lz4 (lz4.c) | C | Yann Collet — reference LZ4 impl |
| miniz | C | Rich Geldreich — minimal single-file DEFLATE |
| google/brotli v1.2.0 (`c/dec/decode.c`, MIT) | C | Brotli cross-check for tables, transforms and edge cases; dictionary and tables in [`brotli/`](brotli/README.md) |
| zlib `examples/enough.c` 1.5 | C | Mark Adler — maximum Huffman table sizes; justifies the Brotli decoder's table caps (`brotli/probe/enough_results.tsv`) |

## Explanatory Resources

| Resource | Author | Notes |
|----------|--------|-------|
| "An Explanation of the Deflate Algorithm" | Antaeus Feldspar | Clearest walkthrough of DEFLATE internals |
| "Understanding zlib" | Mark Adler (Stack Overflow answers) | Authoritative clarifications from zlib's co-author |

## Checksum Algorithms

| Algorithm | Spec | Used By | Notes |
|-----------|------|---------|-------|
| Adler-32 | RFC 1950, Section 2.2; zlib-ng `arch/x86/adler32_ssse3.c` (the SSSE3 method) | zlib.cyr | Two running sums mod 65521; deferred modulo once per NMAX; 128-byte SWAR chunks (2.9.0); on x86_64 with SSSE3 (2.9.4) a `psadbw` / `pmaddubsw` kernel over 32-byte blocks, source in [`adler32-simd/`](adler32-simd/adler32_ssse3.S) |
| CRC-32   | RFC 1952, Section 8; Gopal et al., "Fast CRC Computation for Generic Polynomials Using PCLMULQDQ Instruction" (Intel, 2009) | gzip.cyr, zip.cyr | Polynomial 0xEDB88320 (reflected); slice-by-8 table; on x86_64 with PCLMULQDQ (2.8.5) a 4-lane carry-less-multiply fold, constants as in Linux `crc32-pclmul_asm.S`, source in [`crc32-pclmul/`](crc32-pclmul/README.md); on aarch64 (2.9.4) the CRC32X instruction (Arm ARM, FEAT_CRC32; ID_AA64ISAR0_EL1.CRC32, read through Linux's EL0 emulation, `Documentation/arch/arm64/cpu-feature-registers.rst`), source in [`crc32-arm/`](crc32-arm/crc32_arm.S) |
| xxHash32 | xxHash spec (Cyan4973) | lz4.cyr (frame format), tests | 4-parallel-stripe accumulator for len ≥ 16; short path for len < 16. PRIME4 in the 4-byte tail — omitting it is a spec-divergent bug we shipped pre-v1.6.1 and have regression-tested against `xxh32sum` since |
| SHA-256 | FIPS 180-4, Secure Hash Standard (NIST, 2015), § 6.2 | xz.cyr (`--check=sha256`, 2.9.14) | Private (`_sha256*`): an integrity check here, not a crypto API. Eight rounds unrolled with the variables renamed; the round constants written to the stack per call, no table; checked against the FIPS examples and `hashlib` |

Adler-32, CRC-32 and xxHash32 are also exposed as incremental APIs (`<name>_init` /
`_update` / `_final`) for streaming consumers; SHA-256's are private.
