# Quadratic equation solver

[DIMpl source](quadratic.dimpl)

Solves A*x*x + B*x + C = 0 for real roots.

## Input and output

Supply A, B and C in that order. The first output is the number of distinct real solutions, followed by the roots. A first output of -1 indicates infinitely many solutions.

## Algorithm

If A is zero, solve the linear or constant equation instead. Otherwise compute the discriminant D = B*B - 4*A*C. A negative discriminant has no real roots; a zero discriminant has one. For a positive discriminant, approximate its square root using Newton iteration with absolute convergence tolerance 1e-12, then output the two roots using the quadratic formula.

## Test cases

| A | B | C | Expected output sequence |
| --- | --- | --- | --- |
| 1 | -5 | 6 | 2, 3, 2 |
| 1 | -4 | 4 | 1, 2 |
| 1 | 0 | 1 | 0 |
| 0 | 2 | -8 | 1, 4 |
| 0 | 0 | 5 | 0 |
| 0 | 0 | 0 | -1 |
| 1 | 0 | -2 | 2, approximately 1.41421356, -1.41421356 |

Demonstrates nested arithmetic expressions, branching, iterative numerical approximation and multiple outputs. This is a compiler benchmark, not a numerically robust solver for extreme coefficients. Rounding, cancellation, overflow and the absolute tolerance can affect accuracy.

All listed cases passed in all four modes using compiler 1.3.26 and interpreter 1.5.26 (development).

## Generated DIM programs

[Mode 1 (1D)](../dim/generated/mode-1/quadratic.dim) · [Mode 2 (24D)](../dim/generated/mode-2/quadratic.dim) · [Mode 3 (24D)](../dim/generated/mode-3/quadratic.dim) · [Mode 4 (24D)](../dim/generated/mode-4/quadratic.dim)

[Machine-readable test cases](quadratic.tests.json) · [Measured results](../../tests/results.csv)
