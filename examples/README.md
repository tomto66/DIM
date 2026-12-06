# Examples

- `dim/handwritten/`: native DIM programs authored directly, independently of the compiler.
- `dimpl/`: DIMpl source programs.
- `dim/generated/mode-1/` through `dim/generated/mode-4/`: compiler output directories (Modes 2–4 pending). Preserve compiler REM metadata and use matching source basenames across modes.

## Handwritten examples

| File | Expected output | Purpose |
| --- | --- | --- |
| `output_666.dim` | 666 | Basic two-dimensional output |
| `arrow_change.dim` | 42.5 | Change Arrow direction and stride |

Run from the repository root with `python interpreter/dim.py examples/dim/handwritten/output_666.dim`, then enter `RUN`.

These examples were recovered from documentation; automated regression validation is pending.

## DIMpl examples

| Source | Input | Expected output |
| --- | --- | --- |
| output_666.dimpl | None | 666 |
| factorial.dimpl | 0, 1, 5, 10 (separate runs) | 1, 1, 120, 3628800 |

Factorial assumes nonnegative integer input. The Mode 1 files currently contain reconstructed reference outputs, not actual Python compiler output. They were checked using an independent limited execution model; validation with the Python tools and replacement by actual compiler output remain pending.

To regenerate from the repository root:

```sh
python compiler/dimc.py examples/dimpl/factorial.dimpl examples/dim/generated/mode-1/factorial.dim --mode 1
python compiler/dimc.py examples/dimpl/output_666.dimpl examples/dim/generated/mode-1/output_666.dim --mode 1
```
