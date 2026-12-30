# DIM decompiler 1.0.26

Converts DIM 1.5 memory images into DIMpl 1.3 source. The tool is
standalone, uses only the Python 3 standard library, and does not
require the DIM compiler, interpreter or versions.json to run.

## Usage

From the repository root:

```sh
python decompiler/dimd.py input.dim output.dimpl
python decompiler/dimd.py --version
```

For example:

```sh
python decompiler/dimd.py examples/dim/handwritten/arrow_change.dim arrow_change.dimpl
python compiler/dimc.py arrow_change.dimpl roundtrip.dim
```

The generated program (excluding the informational REM header) is:

```text
OUTPUT 42.5
STOP
```

The input file's REM metadata is ignored. The output has its own
informational header and can be compiled with the reference DIMpl compiler.

## Principles

- Begin at the initial Cursor (the origin) and Arrow (the first unit vector).
- Read the opcode and operand vectors along the current Arrow. Instructions
  and data occupy one memory space; their roles depend on execution.
- Track known memory values and abstract unknown values. Propagate writes,
  including writes to formerly executable cells or operand vectors.
- Follow ARROW, indirect CURSOR transfers, and all feasible IF destinations.
  For an unknown IF value, consider all three sign cases. The control-flow
  identity is the pair (Cursor, Arrow), not simply a memory address.
- Merge abstract memory at joins, retaining a constant only when all
  incoming states agree, including its type and the sign of floating zero.
  This permits loops to be analysed without executing them indefinitely.
- Remove pure geometry and unconditional routing wherever possible,
  preserving routing cycles. Translate computation to INPUT, LET, OUTPUT,
  IF, GOTO, LABEL and STOP. Inline proven constants and simplify conditional
  transfers. Writable cells receive generated variable names with address
  annotations in REM lines.
- No compiler mode, layout convention, source name, or compiler metadata
  is used to infer behaviour. This also covers independently handwritten DIM.

## Scope and limitations

The objective is computational equivalence, not recovering the original
source. Original names, comments, expression structure and higher-level
control constructs may have been lost. The output may be verbose, and
uses labels and GOTOs rather than attempting to reconstruct nested blocks.

This is a conservative static decompiler, not a universal inverse of a
Turing-complete machine. It supports self-modification when later
instruction and vector decoding remain unambiguous. For example, a known
opcode rewrite can be followed and an entry cell can be reused as a
variable. It does not generally support an input-dependent opcode,
operand address, Arrow or Cursor, or differing instruction encodings at
the same control state. Unknown branches can also include paths that
are not actually reachable. Unsupported analysis exits with a diagnostic
rather than inventing DIMpl or silently omitting a path.

The target DIMpl uses binary64 numbers, whereas DIM also supports
arbitrary-precision integers. Known integer calculations may be folded
when their results are exactly representable. Arithmetic that could
require dynamic exact-integer semantics, or a required value that cannot
be represented exactly, is rejected. Equivalence is intended for
finite binary64 inputs and integers exactly representable in binary64.
Numeric output values and the sign of floating zero matter, not the
original integer/float output formatting. DIM's final memory image,
Cursor, Arrow, instruction counts and exact diagnostic wording are not
preserved. Full equivalence for every possible input is not established.

The default control-state limit is 100,000. It can be adjusted with
`--max-states N`. The bound limits the number of distinct Cursor/Arrow
pairs encountered, not the number of instructions a program may execute.
An analysis failure does not create a partial output file.

## Validation

Run `python run_tests.py` from the repository root, or
`python -m unittest discover -s decompiler/tests -v` for decompiler tests.
The round-trip regression recompiles the output and compares numerical
outputs against the original published DIM images, covering all four
compiler modes and both handwritten programs. Additional fixtures cover
non-axis-aligned Arrow, indirect Cursor, known opcode rewriting, all
three IF paths, routing loops, numeric limitations and dynamic decoding
rejection.

See the [release notes](../releases/decompiler-1.0.26.md).
