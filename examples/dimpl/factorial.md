# Factorial

[DIMpl source](factorial.dimpl)

Calculates N factorial, the product of the integers from 1 to N.

## Input and algorithm

Supply one nonnegative integer N. The program initializes F to 1, multiplies F by N and decrements N repeatedly until N is at most 1. It then outputs F and stops.

## Test cases

| Input | Expected output |
| --- | --- |
| 0 | 1 |
| 1 | 1 |
| 5 | 120 |
| 10 | 3628800 |

Demonstrates INPUT, LET, arithmetic, LABEL, IF, GOTO, OUTPUT and STOP. Negative and fractional inputs are outside the intended domain. Large results are subject to floating-point rounding or overflow.

All listed cases passed in all four modes using compiler 1.3.26 and interpreter 1.5.26 (development).

## Generated DIM programs

[Mode 1 (1D)](../dim/generated/mode-1/factorial.dim) · [Mode 2 (9D)](../dim/generated/mode-2/factorial.dim) · [Mode 3 (9D)](../dim/generated/mode-3/factorial.dim) · [Mode 4 (9D)](../dim/generated/mode-4/factorial.dim)

[Machine-readable test cases](factorial.tests.json) · [Measured results](../../tests/results.csv)
