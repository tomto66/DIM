# Changelog

Only explicitly approved releases receive dated release entries. Development commits do not increment release numbers.

## Unreleased

- Next decompiler development target: 1.0.27 (not active).
- Next interpreter and compiler development targets: 1.5.27 and 1.3.27. Neither is active or released yet.

## 2026-12-30 — Decompiler 1.0.26

- Released the standalone DIM 1.5 to DIMpl 1.3 decompiler in `decompiler/dimd.py`.
- Discover reachable instructions using Cursor, Arrow and abstract memory, independently of compiler layout or REM metadata.
- Recover computation and control flow, including statically resolvable self-modification and spatial/temporal cell reuse.
- Emit DIMpl with metadata, address annotations and generated labels/variables. Reject unresolved dynamic decoding and incompatible numerical semantics.
- Add decompiler regression tests covering the published corpus and handwritten fixtures. See [release notes](releases/decompiler-1.0.26.md).
- Interpreter and compiler versions and language specifications are unchanged.

## 2026-12-06 — Interpreter 1.5.26 and compiler 1.3.26

### Compiler 1.3.26
- Established and validated the initial Mode 1 implementation and simple Modes 2–4.
- Mode 2 initially used a block-count-based allocation capped at 24 dimensions. Replaced that approach with dimension reuse based on source loop spans and conditional nesting; removed the artificial ceiling. Modes 3–4 inherit the same improved layout, with their existing sharing strategies unchanged.
- Mode 3 shares compatible immutable constants with static instruction cells; each relocation is checked for encoding compatibility.
- Mode 4 additionally reuses the one-time entry trampoline for a compiler temporary when one exists. Fresh loading is required for independent runs.
- Omit integer zero cells from sparse compiler output; retain floating-point zeros needed for numerical semantics. Generated REM metadata records allocated spatial and temporal sharing.

- Fixed the internal end-of-source sentinel: EOF is a valid DIMpl identifier, and an invalid EOF statement can no longer silently truncate a program.
- Preserve binary64 signed zero in LET, INPUT coercion and unary negation. Copy/coercion uses SUB with positive zero; negation uses MUL with negative one. No dimensional allocation or entanglement strategy changes.

### Interpreter 1.5.26
- Accelerated axis-aligned vector and operand decoding while retaining general Arrow semantics.
- Corrected the division-by-zero regression fixture: the previous fixture read the nonzero opcode as its divisor.

- Send interactive prompts, STOP and interruption diagnostics to standard error, leaving numerical output on standard output.
- Report exhausted input during INPUT as an execution error; preserve literal backslashes in filenames.

### Compiler 1.3.26 — release scope

The baseline compiler deliberately excludes:

- Sophisticated memory layout optimisation.
- Randomised code generation.
- Aggressive entanglement strategies.
- Artificial obfuscation.
- Optimisation specifically targeting resistance to decompilation.

Modes 3 and 4 use simple entanglement strategies. Correctness, deterministic output and computational equivalence across all four modes take precedence. These exclusions remain deliberate scope decisions.

### Examples and validation
- Replaced provisional reconstructed output with actual compiler output for all five DIMpl examples in all four modes (20 files).
- Added local generation and measurement script, separate fresh-compilation and published-image tests, and mode-specific regression tests.
- 70/70 independent example executions passed. After revising dimensional allocation, regenerated all 20 files and reran all 70 independent example cases successfully. Full local regression suite: 16 test methods passed; one decompiler test skipped. Added a dimension-reuse regression covering sequential IFs and the quadratic and magic-square benchmarks. Mode 1 images are byte-identical to the previous development snapshot. Measured results and test log are retained under tests/.
- Final pre-release conformance pass: added 23 test methods covering numerical limits, signed zero, arbitrary-precision integers and addresses, unusual control flow, decoding and self-modification, input and file errors, and CLI behaviour. All 20 DIM outputs regenerated; 70/70 independent example executions passed. Full suite: 39 passed, one decompiler skip. The dimensional allocation remains unchanged. See [conformance report](tests/CONFORMANCE.md).
- Removed the trivial DIMpl output_666 benchmark, its explanation, JSON test cases and all four generated images. Retained the independently handwritten DIM output_666 example and test. The active corpus now contains four DIMpl examples, 16 generated files and 66 retained passing measured cases (64 compiled, two handwritten). The previous conformance log remains historical; no new execution is claimed for this corpus-only cleanup.
- Updated example catalog and test instructions.

### Repository
- Moved the development interpreter to `interpreter/dim.py`; established dedicated tool directory paths.
- Established version metadata, GPLv3 licensing documentation and source/output header conventions.
- Separated official release versions from development targets.

### Final release validation
- Removed development qualifiers from the released tool headers, version diagnostics and generated DIM metadata. No functional changes to either tool.
- Regenerated the 16 remaining DIMpl-derived DIM files with compiler 1.3.26. All memory entries are unchanged from the conformance-tested development images.
- Verified all 66 independent example executions (64 compiled and two handwritten). Full release regression: 39 test methods passed, one decompiler test skipped, exit code 0. See [release test log](tests/test-run.txt) and [measured results](tests/results.csv).
- Interpreter 1.5.26 (DIM 1.5) and compiler 1.3.26 (DIMpl 1.3, targeting DIM 1.5) are the approved release snapshot. Decompiler 1.0.26 is not released.
- See [release notes](releases/2026-12-06.md). Historical changes and releases will be recorded when verified; no historical release dates are inferred.
