# Decompiled DIMpl examples

These are the **unedited** outputs of the released Python decompiler
1.0.26 (DIM 1.5 to DIMpl 1.3), generated from the 18 DIM images in the
[example corpus](../README.md). The reference tool snapshot is
[release/decompiler-1.0.26](https://github.com/tomto66/DIM/tree/release/decompiler-1.0.26)
(commit `59077dbf24b32413616656ff6f673b9e634c9dda`).

The original DIMpl files are available for comparison. Variable names,
labels, structure and comments in a recovered program need not match
the original: the objective is computational equivalence.

## Decompiled programs

| Original DIMpl | Mode 1 | Mode 2 | Mode 3 | Mode 4 |
|---|---|---|---|---|
| [factorial](../dimpl/factorial.dimpl) | [DIMpl](mode-1/factorial.dimpl) | [DIMpl](mode-2/factorial.dimpl) | [DIMpl](mode-3/factorial.dimpl) | [DIMpl](mode-4/factorial.dimpl) |
| [fibonacci](../dimpl/fibonacci.dimpl) | [DIMpl](mode-1/fibonacci.dimpl) | [DIMpl](mode-2/fibonacci.dimpl) | [DIMpl](mode-3/fibonacci.dimpl) | [DIMpl](mode-4/fibonacci.dimpl) |
| [quadratic](../dimpl/quadratic.dimpl) | [DIMpl](mode-1/quadratic.dimpl) | [DIMpl](mode-2/quadratic.dimpl) | [DIMpl](mode-3/quadratic.dimpl) | [DIMpl](mode-4/quadratic.dimpl) |
| [magic_square](../dimpl/magic_square.dimpl) | [DIMpl](mode-1/magic_square.dimpl) | [DIMpl](mode-2/magic_square.dimpl) | [DIMpl](mode-3/magic_square.dimpl) | [DIMpl](mode-4/magic_square.dimpl) |

## Handwritten DIM

| Original DIM | Decompiled DIMpl | Expected numerical output |
|---|---|---:|
| [arrow_change.dim](../dim/handwritten/arrow_change.dim) | [arrow_change.dimpl](handwritten/arrow_change.dimpl) | 42.5 |
| [output_666.dim](../dim/handwritten/output_666.dim) | [output_666.dimpl](handwritten/output_666.dimpl) | 666 |

Both handwritten programs decompile to two noncomment lines: OUTPUT and
STOP. The generated numerical literal for 666 is written as 666.0, since
DIMpl uses binary64 numbers.

## Benchmark results

Decompiler 1.0.26 successfully decompiled 18/18 DIM files. The release
[regression tests](../../decompiler/tests/test_dimd.py) compared execution
of the original DIM images with execution of the recompiled recovered
DIMpl, using the published test inputs and exact numerical equality
(including the sign of floating zero). All 66/66 cases passed.
See the [release test log](../../tests/decompiler-test-run.txt).

### Round-trip cases passed

| Program | Mode 1 | Mode 2 | Mode 3 | Mode 4 |
|---|---:|---:|---:|---:|
| Factorial | 4/4 | 4/4 | 4/4 | 4/4 |
| Fibonacci | 4/4 | 4/4 | 4/4 | 4/4 |
| Quadratic | 7/7 | 7/7 | 7/7 | 7/7 |
| Magic square | 1/1 | 1/1 | 1/1 | 1/1 |
| **Total** | **16/16** | **16/16** | **16/16** | **16/16** |

The two handwritten cases also passed (2/2). All 49 release regression
test methods passed, with no skips.

### Source size

Counts exclude blank and REM lines and include labels and block
delimiters. The recovered source line counts were identical in all four
modes; this does not imply byte-identical source.

| Program | Original DIMpl lines | Recovered DIMpl lines (each mode) | Expansion |
|---|---:|---:|---:|
| Factorial | 10 | 21 | 2.1x |
| Fibonacci | 10 | 34 | 3.4x |
| Quadratic | 36 | 106 | 2.9x |
| Magic square | 109 | 785 | 7.2x |
| **Total (per mode)** | **165** | **946** | **5.7x** |

### Control states discovered

The count is the number of distinct (Cursor, Arrow) pairs considered by
the abstract analysis, not the number of executed instructions or
necessarily distinct physically occupied code cells.

| Program | Mode 1 | Mode 2 | Mode 3 | Mode 4 |
|---|---:|---:|---:|---:|
| Factorial | 17 | 36 | 36 | 36 |
| Fibonacci | 17 | 34 | 34 | 34 |
| Quadratic | 94 | 157 | 157 | 157 |
| Magic square | 433 | 1100 | 1100 | 1100 |
| **Total** | **561** | **1327** | **1327** | **1327** |

The multidimensional modes require 2.37 times as many distinct control
states on this corpus, yet recover the same number of DIMpl lines.

### Entanglement

Allocated shared/reused cell counts from the original compiler metadata:

| Program | Mode 3 spatial | Mode 4 spatial | Mode 4 temporal |
|---|---:|---:|---:|
| Factorial | 2 | 2 | 1 |
| Fibonacci | 2 | 2 | 1 |
| Quadratic | 4 | 4 | 1 |
| Magic square | 1 | 1 | 1 |

All these mode 3 and mode 4 images were decompiled successfully. Mode 4
reuses a one-time entry cell for a temporary; it does not represent
arbitrary input-dependent code mutation. These results establish a
baseline for future entanglement strategies, not a proof of equivalence
on arbitrary programs or all possible inputs. See the [decompiler
limitations](../../decompiler/README.md).

## Reproducing the files

From the repository root, using decompiler 1.0.26:

```sh
python decompiler/dimd.py examples/dim/generated/mode-4/factorial.dim examples/decompiled/mode-4/factorial.dimpl
python decompiler/dimd.py examples/dim/handwritten/arrow_change.dim examples/decompiled/handwritten/arrow_change.dimpl
```

To recompile a recovered program into one-dimensional DIM:

```sh
python compiler/dimc.py examples/decompiled/mode-4/factorial.dimpl roundtrip.dim --mode 1
python interpreter/dim.py roundtrip.dim
```

A fresh memory image must be loaded for each independent run. Use the
original example test data for the input cases.

To run the decompiler regression tests:

```sh
python -m unittest discover -s decompiler/tests -v
```

The released tools, source programs and frozen release branch are unchanged.
