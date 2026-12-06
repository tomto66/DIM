# Magic square generator

[DIMpl source](magic_square.dimpl) — DIMpl 1.3

Finds all normal 3 × 3 magic squares using the integers 1 through 9 exactly once. Each row, column and both diagonals must sum to 15.

## Input and output

No input is required. Each solution is output as nine separate numbers in row-major order (A B C, D E F, G H I). There are eight solutions, so the complete output contains 72 numbers. No separators or solution counts are emitted.

## Algorithm

Nine nested loops enumerate candidate values in ascending order. Each loop rejects values already assigned to earlier positions. Whenever a row, column or diagonal becomes complete, its sum is checked immediately. A failed check skips the remainder of that candidate's search subtree. Labels and GOTO implement the loops; indentation is for readability only.

## Expected solutions

Each row below represents one complete square, in output order.

| A | B | C | D | E | F | G | H | I |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | 7 | 6 | 9 | 5 | 1 | 4 | 3 | 8 |
| 2 | 9 | 4 | 7 | 5 | 3 | 6 | 1 | 8 |
| 4 | 3 | 8 | 9 | 5 | 1 | 2 | 7 | 6 |
| 4 | 9 | 2 | 3 | 5 | 7 | 8 | 1 | 6 |
| 6 | 1 | 8 | 7 | 5 | 3 | 2 | 9 | 4 |
| 6 | 7 | 2 | 1 | 5 | 9 | 8 | 3 | 4 |
| 8 | 1 | 6 | 3 | 5 | 7 | 4 | 9 | 2 |
| 8 | 3 | 4 | 1 | 5 | 9 | 6 | 7 | 2 |

## Compiler benchmark

Exercises nine nested loops, 36 duplicate checks, eight sum checks, conditional branches and repeated output. The purpose is to explore genuinely multidimensional control-flow layouts in compiler modes 2–4. The revised Mode 2–4 outputs reuse axes according to loop nesting: nine dimensions, and nine distinct Arrows during each execution. All eight solutions (72 numbers) passed in every mode.

Expected solutions were checked with an independent enumeration of the same search algorithm and verified against the released compiler 1.3.26 and interpreter 1.5.26.

## Generated DIM programs

[Mode 1 (1D)](../dim/generated/mode-1/magic_square.dim) · [Mode 2 (9D)](../dim/generated/mode-2/magic_square.dim) · [Mode 3 (9D)](../dim/generated/mode-3/magic_square.dim) · [Mode 4 (9D)](../dim/generated/mode-4/magic_square.dim)

[Machine-readable test cases](magic_square.tests.json) · [Measured results](../../tests/results.csv)
