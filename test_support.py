# GNU GPL version 3; https://dimlanguage.wordpress.com
# Baseline tests: DIM 1.5 / DIMpl 1.3
import math
import tempfile
import unittest
from pathlib import Path
from interpreter.dim import Machine
from compiler.dimc import compile_source

ROOT = Path(__file__).resolve().parent

def execute_counted(m, inputs=(), limit=2000000):
    values = iter(map(str, inputs))
    output = []
    arrows = {m.arrow}
    for steps in range(1, limit+1):
        if not m.step(lambda: next(values), output.append):
            if next(values, None) is not None:
                raise AssertionError("Program did not consume all inputs")
            return output, steps, len(arrows)
        arrows.add(m.arrow)
    raise AssertionError("Instruction limit exceeded")

def execute(m, inputs=(), limit=2000000):
    return execute_counted(m, inputs, limit)[0]

def source_run(source, inputs=(), mode=1):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "test.dim"
        p.write_text(compile_source(source, mode), encoding="utf-8")
        return execute(Machine.load(p), inputs)

