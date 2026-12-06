import unittest
import tempfile
from pathlib import Path
from interpreter.dim import Machine
from compiler.dimc import compile_source
from test_support import ROOT, execute, source_run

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
            if op==6: m.memory.update({(1,):10,(2,):11,(3,):12,(10,):7,(11,):0})
            if op==8: m.memory[(1,)]=10
            with self.assertRaises(error): m.step()
            self.assertEqual(m.cursor,(0,))
    def test_file_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a.dim"
            p.write_text("DIM 2\nREM comment\nOUTPUT 0 0\n3 -1 2\n4 -1 2\n",encoding="utf-8")
            m=Machine.load(p)
            self.assertEqual(m.get((-1,2)),4)
            self.assertEqual(m.get((9,9)),0)
            p.write_text(m.listing(),encoding="utf-8")
            self.assertEqual(Machine.load(p).memory,m.memory)

