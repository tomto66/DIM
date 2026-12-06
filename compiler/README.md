# DIMpl compiler — release 1.3.26

Compiler 1.3.26, DIMpl 1.3 to DIM 1.5. Released 6 December 2026. See [release notes](../releases/2026-12-06.md).

| Mode | Representation |
|---|---|
| 1 — Linear | One dimension, constant Arrow, sequential code and separate data. |
| 2 — Dimensional | Basic blocks reuse coordinate axes according to source control-flow nesting. ARROW instructions normalize direction for IF transfers. No artificial upper dimension limit. Code and computational data are separate. |
| 3 — Spatial | Mode 2 plus sharing of immutable constants with compatible static code cells. Trial relocations are rebuilt and checked for encoding compatibility. |
| 4 — Spatiotemporal | Mode 3 plus reuse of the one-time entry trampoline for an internal temporary, when one exists. |

### Dimensional allocation shared by Modes 2–4

The compiler identifies lexical loop spans from backward source GOTOs, merges backedges to the same header and allocates an axis by loop nesting depth. Branch checks inside a loop reuse that loop's axis. Outside loops, source IF nesting determines the axis; sequential IF statements and generated comparison helpers do not each create a dimension. The routing axis can also carry executable blocks, so it need not add a dimension to the loop nesting depth. A two-dimensional minimum distinguishes dimensional modes from Mode 1. This is a deterministic baseline heuristic, not a proof of minimum possible dimensionality for arbitrary control-flow graphs. The previous hardcoded maximum of 24 dimensions is removed.

Modes 3 and 4 inherit this allocation unchanged. No additional entanglement optimisation is introduced here. Future entanglement-driven dimensional allocation is deferred.

Strategies are deterministic and intentionally simple. Mode 4 may overwrite the origin, which is not a generated branch target; reload the original DIM file before independent runs. A program with no temporary (e.g. a constant OUTPUT statement) need not exhibit temporal reuse. Sharing does not guarantee a smaller sparse image: changed coordinate values can require additional populated cells.

Integer zero cells are omitted because unpopulated memory reads as zero. Float zeros are retained to preserve numerical types. REM metadata identifies the tool, languages, mode, source and allocated shared cells. It remains informational.

## Numerical conformance

DIMpl arithmetic uses binary64. Assignments and input coercion subtract positive zero to preserve the sign of a floating-point zero, and unary negation multiplies by negative one. Comparison lowering avoids overflow when finite operands have opposite signs. The end-of-source marker is internal, not a reserved DIMpl identifier. See the [pre-release conformance report](../tests/CONFORMANCE.md).

## Use

```sh
python compiler/dimc.py examples/dimpl/magic_square.dimpl magic_square.dim --mode 4
python interpreter/dim.py magic_square.dim
```

Enter RUN. See [examples](../examples/README.md) and [tests](../tests/README.md). Sophisticated optimization, randomization, aggressive entanglement and deliberate resistance to decompilation remain outside this baseline.
