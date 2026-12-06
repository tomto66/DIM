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

