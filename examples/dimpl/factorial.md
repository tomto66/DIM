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

The test cases are expected results; validation with the current development compiler and interpreter is pending.
