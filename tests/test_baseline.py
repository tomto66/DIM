# GNU GPL version 3; https://dimlanguage.wordpress.com
# Baseline tests: DIM 1.5 / DIMpl 1.3
import math
import tempfile
import unittest
from pathlib import Path
from interpreter.dim import Machine
from compiler.dimc import compile_source

ROOT = Path(__file__).resolve().parents[1]

def execute(m, inputs=(), limit=2000000):
    values = iter(map(str, inputs))
    output = []
    for _ in range(limit):
        if not m.step(lambda: next(values), output.append):
            return output
    raise AssertionError("Instruction limit exceeded")

def source_run(source, inputs=()):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "test.dim"
        p.write_text(compile_source(source), encoding="utf-8")
        return execute(Machine.load(p), inputs)

class InterpreterTests(unittest.TestCase):
    def test_arithmetic(self):
        for op, expected in [(3, 10), (4, 4), (5, 21), (6, 7/3)]:
            with self.subTest(op=op):
                m = Machine()
                m.memory = {(0,):op,(1,):10,(2,):11,(3,):12,(10,):7,(11,):3}
                self.assertTrue(m.step())
                self.assertEqual(m.get((12,)), expected)
                self.assertEqual(m.cursor, (4,))
    def test_if(self):
        for n, dest in [(-1,20),(0,21),(1,22)]:
            m = Machine()
            m.memory = {(0,):7,(1,):10,(2,):20,(3,):21,(4,):22,(10,):n}
            m.step()
            self.assertEqual(m.cursor,(dest,))
    def test_cursor(self):
        m = Machine()
        m.memory = {(0,):9,(1,):10,(10,):-5}
        m.step()
        self.assertEqual(m.cursor,(-5,))
        self.assertFalse(m.step())
    def test_io(self):
        m = Machine()
        m.memory = {(0,):1,(1,):10,(2,):2,(3,):10}
        self.assertEqual(execute(m,[42]),[42])
    def test_errors(self):
        for op, error in [(99,ValueError),(6,ZeroDivisionError),(8,ValueError)]:
            m = Machine()
            m.memory[(0,)]=op
            if op==8: m.memory[(1,)]=10
            with self.assertRaises(error): m.step()
            self.assertEqual(m.cursor,(0,))
    def test_handwritten(self):
        for name, expected in [("output_666",666),("arrow_change",42.5)]:
            with self.subTest(name=name):
                self.assertEqual(execute(Machine.load(ROOT/"examples/dim/handwritten"/(name+".dim"))),[expected])
    def test_file_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a.dim"
            p.write_text("DIM 2\nREM comment\nOUTPUT 0 0\n3 -1 2\n4 -1 2\n",encoding="utf-8")
            m=Machine.load(p)
            self.assertEqual(m.get((-1,2)),4)
            self.assertEqual(m.get((9,9)),0)
            p.write_text(m.listing(),encoding="utf-8")
            self.assertEqual(Machine.load(p).memory,m.memory)

class CompilerTests(unittest.TestCase):
    def test_expressions(self):
        self.assertEqual(source_run("OUTPUT 2+3*4\nOUTPUT (2+3)*4\nOUTPUT -2\n"),[14,20,-2])
    def test_comparisons(self):
        for op, truth in [("=",False),("<>",True),("<",True),(">",False),("<=",True),(">=",False)]:
            self.assertEqual(source_run(f"IF -1 {op} 2 THEN OUTPUT 1 ELSE OUTPUT 0"),[int(truth)])
    def test_nested(self):
        self.assertEqual(source_run("IF 1 = 1 THEN BEGIN\nIF 2 > 1 THEN OUTPUT 7\nEND"),[7])
    def test_invalid(self):
        for source in ["GOTO MISSING","LABEL X\nLABEL X","LET = 1","OUTPUT @"]:
            with self.assertRaises(ValueError): compile_source(source)
    def test_metadata(self):
        result=compile_source("STOP",filename="sample.dimpl")
        for line in ["DIM 1","REM DIMpl: 1.3","REM DIM: 1.5","REM Mode: 1","REM Source: sample.dimpl"]:
            self.assertIn(line,result.splitlines())

class ExampleTests(unittest.TestCase):
    def check(self,name,inputs,expected):
        actual=source_run((ROOT/"examples/dimpl"/(name+".dimpl")).read_text(encoding="utf-8"),inputs)
        self.assertEqual(len(actual),len(expected))
        for a,b in zip(actual,expected):
            self.assertTrue(math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-12),(a,b))
    def test_constant(self):
        self.check("output_666",[],[666])
    def test_factorial(self):
        for n in [0,1,5,10]:
            with self.subTest(n=n): self.check("factorial",[n],[math.factorial(n)])
    def test_fibonacci(self):
        for n,expected in [(-1,[0]),(0,[0,1]),(1,[0,1,1,2]),(20,[0,1,1,2,3,5,8,13,21])]:
            with self.subTest(n=n): self.check("fibonacci",[n],expected)
    def test_quadratic(self):
        for abc,expected in [((1,-5,6),[2,3,2]),((1,-4,4),[1,2]),((1,0,1),[0]),((0,2,-8),[1,4]),((0,0,5),[0]),((0,0,0),[-1]),((1,0,-2),[2,math.sqrt(2),-math.sqrt(2)])]:
            with self.subTest(abc=abc): self.check("quadratic",abc,expected)
    def test_magic_square(self):
        squares=[[2,7,6,9,5,1,4,3,8],[2,9,4,7,5,3,6,1,8],[4,3,8,9,5,1,2,7,6],[4,9,2,3,5,7,8,1,6],[6,1,8,7,5,3,2,9,4],[6,7,2,1,5,9,8,3,4],[8,1,6,3,5,7,4,9,2],[8,3,4,1,5,9,6,7,2]]
        self.check("magic_square",[],[n for s in squares for n in s])
    @unittest.skip("Compiler mode 2 not implemented")
    def test_mode2(self): pass
    @unittest.skip("Compiler mode 3 not implemented")
    def test_mode3(self): pass
    @unittest.skip("Compiler mode 4 not implemented")
    def test_mode4(self): pass
    @unittest.skip("Decompiler not implemented")
    def test_roundtrip(self): pass
