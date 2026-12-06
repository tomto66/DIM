# Pre-release specification-conformance pass

Date: 2026-12-06. DIM 1.5 / DIMpl 1.3; interpreter 1.5.26 and compiler 1.3.26 (development). No release, version increment or GitHub Actions.

## Basis and scope

Reviewed the language and tool documentation in the supplied WordPress export of 6 December 2026, including the [formal DIM specification](https://dimlanguage.wordpress.com/formal-specification/), [DIM Machine and file format](https://dimlanguage.wordpress.com/machine/), [interpreter documentation](https://dimlanguage.wordpress.com/interpreter/), [DIMpl specification](https://dimlanguage.wordpress.com/dimpl/) and [compiler documentation](https://dimlanguage.wordpress.com/compiler/). The starting implementation was commit abc885a8fdcd2206d1475915869e39a3c3a6299b.

Only confirmed defects were corrected. The four allocation and entanglement strategies are unchanged.

## Confirmed defects

| Defect | Correction |
|---|---|
| EOF was confused with the parser's end-of-source marker. A valid identifier was rejected; a standalone EOF could silently truncate the source. | Use an internal sentinel distinct from any source token. |
| Unary negation, assignment and input coercion lost the sign of negative binary64 zero. | Negate by multiplication with -1.0; copy and coerce by subtraction of +0.0. |
| CLI prompts contaminated program output. | Write prompts and execution diagnostics to stderr. |
| EOF during INPUT exited the interpreter without an error report. | Report an input execution error, without a destination write. EOF at the command prompt still terminates the CLI. |
| Shell-style escape handling stripped literal backslashes from filenames. | Preserve backslashes and retain quoted filename grouping. |

The focused conformance tests were run before the fixes: the EOF/signed-zero compiler tests and the interpreter CLI tests exposed these defects. All focused tests passed after correction.

## Regression coverage added

[DIM interpreter tests](../interpreter/tests/test_dim_conformance.py) — 14 test methods:

- Arbitrary-precision integer arithmetic, huge signed coordinates, 64 dimensions and sparse memory.
- Binary64 round-to-nearest ties-to-even, subnormal underflow, signed zero, division of large integers, mixed-type conversion and overflow errors.
- Non-unit, negative and diagonal Arrows; ARROW/CURSOR indirect retrieval; complete IF operand decoding before branching.
- Context-dependent instruction identity, aliased operands, rewriting an instruction or its operands, and INPUT overwriting its own opcode.
- Invalid opcode, vector component and input; zero Arrow; errors preserving the destination and current registers.
- Native file validation, duplicate cells, explicit zero, comments, numerical roundtrip, large integers and signed zero.
- CLI numerical output, error recovery, failed LOAD preserving state, STEP/CONTINUE/RUN, exhausted input and filename backslashes.

[DIMpl compiler tests](../compiler/tests/test_dimc_conformance.py) — nine test methods, exercised across all four modes:

- Binary64 rounding, signed zero, input coercion and underflow; exact comparison via float.hex rather than approximate equality.
- All six comparisons for extreme positive/negative, equal, subnormal and adjacent floating-point values; division by zero, arithmetic overflow, conversion overflow and non-finite literals.
- Case-insensitive syntax, semicolon separators, precedence, default variable values, optional STOP and parenthesized conditions.
- Nested IF/ELSE, global variables in nested blocks, GOTO into a conditional block, crossing loops and valid EOF identifiers.
- Rejection of malformed grammar, undefined labels and duplicate labels.

## Measured results

- 39 passed, one skipped (decompiler not implemented), 40 test methods total. Full suite exit code 0; elapsed 85.869 seconds. [Original pre-release test log](https://github.com/tomto66/DIM/blob/3b263e346c61cc0c9de682ec829f7ad71cde3bce/tests/test-run.txt).
- Regenerated all 20 DIMpl-derived DIM files; 68/68 generated-program cases and 2/2 handwritten cases passed. [Original measured results](https://github.com/tomto66/DIM/blob/3b263e346c61cc0c9de682ec829f7ad71cde3bce/tests/results.csv).
- The full suite independently repeats the fresh-compilation and published-image checks and confirms byte-for-byte regeneration of each published image.
- Mode 1 remains one-dimensional; Modes 2–4 share dimensions 2, 2, 2, 2 and 9 respectively for output_666, factorial, Fibonacci, quadratic and magic_square. No further optimisation was introduced.

## Subsequent corpus housekeeping

After this recorded run, the trivial DIMpl output_666 example, its documentation, JSON test cases and four generated DIM files were removed from the release corpus. The handwritten output_666 DIM program, documentation and interpreter test remain. The current corpus has four DIMpl programs, 16 generated DIM files and 66 retained independent passing cases (64 compiled and two handwritten). At the time of this housekeeping change, results.csv was filtered from the measured conformance run and the original test log was unchanged. The tools and retained example images were not changed or rerun for this cleanup. The original measurements remain available in the pre-cleanup commit 3b263e346c61cc0c9de682ec829f7ad71cde3bce.

## Final release validation — 2026-12-06

After explicit approval, the interpreter 1.5.26 and compiler 1.3.26 release candidates were prepared by removing their development qualifiers, without functional changes. All 16 retained DIMpl-derived files were regenerated. Their memory images are identical to the validated development images, with only compiler REM version metadata changed. The actual release run passed all 66 independent example executions and 39 test methods, with one decompiler skip. The [release results](results.csv) and [release test log](test-run.txt) supersede the earlier active results. See [release notes](../releases/2026-12-06.md).

## Limits of this review

These tests are finite regression checks, not a formal proof of conformance. The interpreter is tested in the local Python 3.13 environment; the filename-backslash test is portable but is not a native Windows test. The compiler's current identifier syntax uses ASCII letters and digits; broader Unicode identifier support is not established by this pass. Deliberately simple entanglement and heuristic dimension reuse remain development scope decisions. DIMpl's binary64 domain is narrower than native DIM's arbitrary-precision integer domain, which is relevant to future decompilation. These limitations carry forward to the approved release snapshot.
