# Examples

- `dim/handwritten/`: native DIM programs authored directly, independently of the compiler.
- `dimpl/`: DIMpl source programs (planned).
- `dim/generated/mode-1/` through `dim/generated/mode-4/`: compiler-generated DIM programs (planned). Preserve compiler REM metadata and use matching source basenames across modes.

## Handwritten examples

| File | Expected output | Purpose |
| --- | --- | --- |
| `output_666.dim` | 666 | Basic two-dimensional output |
| `arrow_change.dim` | 42.5 | Change Arrow direction and stride |

Run from the repository root with `python interpreter/dim.py examples/dim/handwritten/output_666.dim`, then enter `RUN`.

These examples were recovered from documentation; automated regression validation is pending.
