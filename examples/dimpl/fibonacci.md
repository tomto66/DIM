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

The test cases are expected results; validation with the current development compiler and interpreter is pending.
