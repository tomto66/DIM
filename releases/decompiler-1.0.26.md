# DIM decompiler 1.0.26

Released 30 December 2026.

- DIM source language: 1.5
- DIMpl target language: 1.3
- Python implementation: [decompiler/dimd.py](../decompiler/dimd.py)
- [Usage and limitations](../decompiler/README.md)
- Frozen branch: [release/decompiler-1.0.26](https://github.com/tomto66/DIM/tree/release/decompiler-1.0.26)

## Changes

First repository release of the standalone DIM decompiler. It discovers
control flow by abstract execution using the actual Cursor and Arrow,
tracks memory writes and constants, removes geometric routing, and lifts
computational instructions and branches into DIMpl. It supports known
self-modification, including the original compiler's simple spatial and
temporal entanglement, without using compiler-specific layout patterns.

It does not promise to recover original source names or structured
blocks, does not support arbitrary dynamic instruction decoding, and
rejects integer computations it cannot safely represent in DIMpl.
Consult the decompiler README for the numerical scope.

Interpreter 1.5.26 and compiler 1.3.26 remain unchanged, as do the
language versions.

## Validation

- All 18 published DIM programs decompiled successfully: 16 generated images across modes 1–4 and two handwritten images.
- All 66 stored input/output cases passed the DIM-to-DIMpl-to-DIM round trip, comparing numerical values exactly, including floating-zero signs.
- Full local regression suite: 49 test methods passed, no skips. See the [test log](../tests/decompiler-test-run.txt).
