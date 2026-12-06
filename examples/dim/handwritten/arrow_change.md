# Arrow change

[DIM source](arrow_change.dim) — DIM 1.5.

The initial Cursor is (0,0) and Arrow is (1,0). ARROW reads its operand vector (10,10) from the next two cells. Using the old Arrow, it reads (0,2) from (10,10) and (11,10), establishing the new Arrow. The last operand cell (2,0) plus the new Arrow gives (2,2), the location of OUTPUT. Its operand vector is (7,8), read from (2,4) and (2,6). The value at (7,8) is 42.5, which is output before STOP at (2,8).

[Expected test case](arrow_change.tests.json). Interpreter 1.5.26 passed this case in the final release run.
