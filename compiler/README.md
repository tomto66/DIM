# DIMpl compiler — development baseline

Compiler 1.3.26 (development), DIMpl 1.3 to DIM 1.5. Not officially released.

| Mode | Representation |
|---|---|
| 1 — Linear | One dimension, constant Arrow, sequential code and separate data. |
| 2 — Dimensional | Basic blocks lie along different axes. ARROW instructions normalize direction for IF transfers. Dimension count depends on control flow, with a current ceiling of 24. Code and computational data are separate. |
| 3 — Spatial | Mode 2 plus sharing of immutable constants with compatible static code cells. Trial relocations are rebuilt and checked for encoding compatibility. |
| 4 — Spatiotemporal | Mode 3 plus reuse of the one-time entry trampoline for an internal temporary, when one exists. |

Strategies are deterministic and intentionally simple. Mode 4 may overwrite the origin, which is not a generated branch target; reload the original DIM file before independent runs. A program with no temporary (e.g. output_666) need not exhibit temporal reuse. Sharing does not guarantee a smaller sparse image: changed coordinate values can require additional populated cells.

Integer zero cells are omitted because unpopulated memory reads as zero. Float zeros are retained to preserve numerical types. REM metadata identifies the tool, languages, mode, source and allocated shared cells. It remains informational.

## Use

```sh
python compiler/dimc.py examples/dimpl/magic_square.dimpl magic_square.dim --mode 4
python interpreter/dim.py magic_square.dim
```

Enter RUN. See [examples](../examples/README.md) and [tests](../tests/README.md). Sophisticated optimization, randomization, aggressive entanglement and deliberate resistance to decompilation remain outside this baseline.
