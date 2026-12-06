import unittest
import tempfile
from pathlib import Path
from interpreter.dim import Machine
from compiler.dimc import compile_source
from test_support import ROOT, execute, source_run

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

    def test_all_modes(self):
        source = "LET X = 2+3\nIF X > 0 THEN OUTPUT X ELSE OUTPUT 0\nSTOP"
        for mode in range(1,5):
            with self.subTest(mode=mode):
                self.assertEqual(source_run(source, mode=mode),[5])
                with tempfile.TemporaryDirectory() as d:
                    p=Path(d)/"test.dim"
                    image=compile_source(source,mode)
                    p.write_text(image,encoding="utf-8")
                    m=Machine.load(p)
                    arrows={m.arrow}; out=[]
                    initial=dict(m.memory)
                    for _ in range(1000):
                        if not m.step(write=out.append): break
                        arrows.add(m.arrow)
                    else: self.fail("Instruction limit exceeded")
                    self.assertEqual(out,[5])
                    if mode==1: self.assertEqual(len(arrows),1)
                    else: self.assertGreater(len(arrows),1)
                    if mode==3:
                        self.assertNotIn("REM Spatial shared cells: 0",image.splitlines())
                        self.assertEqual(m.memory[(0,)*m.d],initial[(0,)*m.d])
                    if mode==4:
                        self.assertIn("REM Temporal reused cells: 1",image.splitlines())
                        self.assertNotEqual(m.memory[(0,)*m.d],initial[(0,)*m.d])

    def test_dimension_reuse(self):
        # Sequential branches reuse the same axis; low-level comparison
        # helpers must not inflate dimensionality.
        sequential = "\n".join("IF 1 = 1 THEN OUTPUT 1" for _ in range(30))
        for mode in (2,3,4):
            with self.subTest(mode=mode):
                self.assertEqual(compile_source(sequential,mode).splitlines()[0],"DIM 2")
                self.assertEqual(source_run(sequential,mode=mode),[1]*30)
                for name, dimensions in [("quadratic",2),("magic_square",9)]:
                    src=ROOT/"examples/dimpl"/f"{name}.dimpl"
                    self.assertEqual(compile_source(src.read_text(encoding="utf-8"),mode).splitlines()[0],f"DIM {dimensions}")
