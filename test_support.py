# GNU GPL version 3; https://dimlanguage.wordpress.com
# Baseline tests: DIM 1.5 / DIMpl 1.3
import math
import tempfile
import unittest
from pathlib import Path
from interpreter.dim import Machine
from compiler.dimc import compile_source

ROOT = Path(__file__).resolve().parent

def execute(m, inputs=(), limit=2000000):
    values = iter(map(str, inputs))
    output = []
    for _ in range(limit):
        if not m.step(lambda: next(values), output.append):
            return output
    raise AssertionError("Instruction limit exceeded")

def source_run(source, inputs=(), mode=1):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "test.dim"
        p.write_text(compile_source(source, mode), encoding="utf-8")
        return execute(Machine.load(p), inputs)

