# Fibonacci sequence

[DIMpl source](fibonacci.dimpl)

Outputs Fibonacci numbers up to and including the first number exceeding a supplied limit.

## Input and algorithm

Supply a numerical upper limit MAX. The program starts with A = 0 and B = 1. It outputs A, stops if A exceeds MAX, otherwise calculates C = A + B and shifts A and B forward before repeating.

## Test cases

| Input | Expected output sequence |
| --- | --- |
| -1 | 0 |
| 0 | 0, 1 |
| 1 | 0, 1, 1, 2 |
| 20 | 0, 1, 1, 2, 3, 5, 8, 13, 21 |

Each number is output separately. Very large limits may encounter floating-point rounding or overflow.

Demonstrates iterative computation, temporary variables and conditional termination.

All listed cases passed in all four modes using compiler 1.3.26 and interpreter 1.5.26 (development).

## Generated DIM programs

[Mode 1 (1D)](../dim/generated/mode-1/fibonacci.dim) · [Mode 2 (8D)](../dim/generated/mode-2/fibonacci.dim) · [Mode 3 (8D)](../dim/generated/mode-3/fibonacci.dim) · [Mode 4 (8D)](../dim/generated/mode-4/fibonacci.dim)

[Machine-readable test cases](fibonacci.tests.json) · [Measured results](../../tests/results.csv)
