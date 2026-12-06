# GNU GPL version 3; https://dimlanguage.wordpress.com
# DIM 1.5 specification-conformance regressions.
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from interpreter.dim import Machine
from test_support import ROOT, execute


def arithmetic(op, x, y):
    m = Machine()
    m.memory = {(0,): op, (1,): 10, (2,): 11, (3,): 12,
                (10,): x, (11,): y, (12,): 99}
    return m


def instruction(m, p, a, op, *vectors):
    """Independent instruction encoder for the formal P + i*a rule."""
    for i, n in enumerate([op] + [n for v in vectors for n in v]):
        m.memory[tuple(x + i*y for x, y in zip(p, a))] = n


class DIMConformanceTests(unittest.TestCase):
    def test_exact_unbounded_integers_and_addresses(self):
        big = 2**5000 + 1
        for op, expected in ((3,big+big),(4,0),(5,big*big)):
            with self.subTest(op=op):
                m = arithmetic(op, big, big)
                self.assertTrue(m.step())
                self.assertIs(type(m.get((12,))), int)
                self.assertEqual(m.get((12,)), expected)
        m = Machine(64)
        addr = (-(10**100),) + (0,)*62 + (10**100,)
        self.assertEqual(m.get(addr), 0)
        self.assertNotIn(addr, m.memory)
        instruction(m,m.cursor,m.arrow,2,addr)
        m.memory[addr] = big
        self.assertEqual(execute(m),[big])

    def test_binary64_rounding_and_division(self):
        cases = [(3,2**53,1.0,float(2**53)),(3,2**53+1,1.0,float(2**53)),
                 (4,1.0,2,-1.0),(5,-0.0,1,-0.0),(6,3,2,1.5),
                 (6,2**2000,2**2000,1.0),(6,5e-324,2.0,0.0)]
        for op,x,y,expected in cases:
            with self.subTest(op=op,x=x,y=y):
                m=arithmetic(op,x,y); m.step()
                actual=m.get((12,))
                self.assertIs(type(actual),float)
                self.assertEqual(actual.hex(),expected.hex())

    def test_arithmetic_errors_do_not_write_destination(self):
        maxf=sys.float_info.max
        for op,x,y in [(3,maxf,maxf),(4,maxf,-maxf),(5,maxf,2),
                       (3,2**2000,0.0),(6,2**2000,1),(6,1,0),(6,1,-0.0)]:
            with self.subTest(op=op,x=x,y=y):
                m=arithmetic(op,x,y); before=dict(m.memory)
                with self.assertRaises((ValueError,ArithmeticError)): m.step()
                self.assertEqual(m.memory,before)
                self.assertEqual(m.cursor,(0,)); self.assertEqual(m.arrow,(1,))

    def test_diagonal_and_negative_stride(self):
        for a in ((-2,3),(0,-2),(3,0),(1,0)):
            with self.subTest(arrow=a):
                m=Machine(2); p=(100,100); v=(200,-300)
                m.cursor=p; m.arrow=a
                instruction(m,p,a,2,v); m.memory[v]=42.5
                out=[]; self.assertTrue(m.step(write=out.append))
                self.assertEqual(out,[42.5]); self.assertEqual(m.arrow,a)
                self.assertEqual(m.cursor,tuple(x+3*y for x,y in zip(p,a)))
                self.assertFalse(m.step())

    def test_arrow_and_cursor_indirect_retrieval(self):
        m=Machine(2); p=(5,-5); a=(-2,3); b=(4,-1); src=(100,100)
        m.cursor=p; m.arrow=a
        instruction(m,p,a,8,src)
        m.memory[src]=4.0; m.memory[(98,103)]=-1
        m.step(); self.assertEqual(m.arrow,b); self.assertEqual(m.cursor,(5,0))
        # CURSOR retrieves along the current non-unit diagonal Arrow.
        instruction(m,m.cursor,b,9,(200,200))
        m.memory[(200,200)]=-300; m.memory[(204,199)]=77.0
        m.step(); self.assertEqual(m.cursor,(-300,77)); self.assertEqual(m.arrow,b)

    def test_if_decodes_even_untaken_operands(self):
        m=Machine(2); a=(1,0); p=(0,0)
        instruction(m,p,a,7,(20,20),(21,21),(22,22),(23,23))
        m.memory[(20,20)]=-1; m.memory[(8,0)]=0.5
        before=dict(m.memory)
        with self.assertRaises(ValueError): m.step()
        self.assertEqual(m.memory,before); self.assertEqual(m.cursor,p)
        m.memory[(8,0)]=23.0; m.step(); self.assertEqual(m.cursor,(21,21))

    def test_context_dependent_instruction_identity(self):
        m=Machine(2); p=(2,2)
        instruction(m,p,(1,0),2,(10,10)); instruction(m,p,(0,1),2,(20,20))
        m.memory[(10,10)]=11; m.memory[(20,20)]=22
        for a,expected in [((1,0),11),((0,1),22)]:
            m.cursor=p; m.arrow=a; out=[]; m.step(write=out.append)
            self.assertEqual(out,[expected])

    def test_aliasing_and_self_modifying_instructions(self):
        m=arithmetic(3,7,3); m.memory[(3,)]=10
        m.step(); self.assertEqual(m.get((10,)),10)
        # Overwrite the operand of the currently executing instruction.
        m=arithmetic(3,7,3); m.memory[(3,)]=1
        m.step(); self.assertEqual(m.get((1,)),10); self.assertEqual(m.cursor,(4,))
        # Build the next OUTPUT opcode and its operand dynamically.
        m=Machine(); m.memory={(0,):3,(1,):20,(2,):21,(3,):4,(5,):30,
                              (20,):1,(21,):1,(30,):42}
        self.assertEqual(execute(m),[42]); self.assertEqual(m.get((4,)),2)
        # Input may overwrite its own opcode; decoding already finished.
        m=Machine(); m.memory={(0,):1,(1,):0,(2,):2,(3,):0}
        self.assertEqual(execute(m,[17]),[17]); self.assertEqual(m.get((0,)),17)

    def test_bad_opcodes_vectors_and_input(self):
        for op in (-1,10,2.5):
            m=Machine(); m.memory[(0,)]=op
            with self.assertRaises(ValueError): m.step()
        m=Machine(); m.memory={(0,):2.0,(1,):10.0,(10,):123}
        self.assertEqual(execute(m),[123])
        for text in ('nan','inf','1e999','hello','OUTPUT'):
            m=Machine(); m.memory={(0,):1,(1,):10,(10,):99}
            before=dict(m.memory)
            with self.assertRaises(ValueError): m.step(read=lambda:text)
            self.assertEqual(m.memory,before); self.assertEqual(m.cursor,(0,))
        m=Machine(); m.memory={(0,):8,(1,):10,(10,):0}
        with self.assertRaises(ValueError): m.step()
        self.assertEqual(m.arrow,(1,))

    def test_file_validation_and_roundtrip(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'image.dim'
            p.write_text('DIM 2\nrem ignored metadata\noutput 0 0\n'+str(2**5000)+' -1 2\n-0.0 0 -2\n0 4 4\n7 9 9\n8 9 9\n',encoding='utf-8')
            m=Machine.load(p)
            self.assertEqual(m.get((9,9)),8); self.assertIn((4,4),m.memory)
            self.assertEqual(m.get((-1,2)),2**5000)
            self.assertEqual(m.get((0,-2)).hex(),'-0x0.0p+0')
            p.write_text(m.listing(),encoding='utf-8'); n=Machine.load(p)
            self.assertEqual(m.memory,n.memory); self.assertEqual(n.get((0,-2)).hex(),'-0x0.0p+0')
            self.assertNotIn('REM',m.listing()); self.assertNotIn('OUTPUT',m.listing())
            for bad in ('','DIM 0','DIM -1','DIM 2.0','REM before header\nDIM 1',
                        'DIM 2\n3 0','DIM 1\n3 1.0','DIM 1\n3 0 REM inline',
                        'DIM 1\n1e999 0','DIM 1\nNaN 0'):
                with self.subTest(image=bad):
                    p.write_text(bad,encoding='utf-8')
                    with self.assertRaises(ValueError): Machine.load(p)

    def cli(self, commands, cwd=None):
        return subprocess.run([sys.executable,str(ROOT/'interpreter/dim.py')],
                              input=commands,text=True,capture_output=True,cwd=cwd,timeout=10)

    def test_cli_program_output_and_error_recovery(self):
        # A completed write must survive an execution error, and commands
        # must remain usable; prompts/diagnostics must not mix with numbers.
        r=self.cli('SET INPUT 0\nSET 10 1\nSET 99 2\nRUN\n37\nGET 10\nREGISTERS\nEXIT\n')
        self.assertEqual(r.returncode,0)
        self.assertEqual(r.stdout.splitlines(),['37','Cursor: 2','Arrow: 1'])
        self.assertIn('Invalid opcode',r.stderr)
        r=self.cli('SET INPUT 0\nSET 10 1\nRUN\nnot-a-number\nGET 10\nEXIT\n')
        self.assertEqual(r.stdout.splitlines(),['0']); self.assertIn('Invalid number',r.stderr)

    def test_cli_step_continue_and_load_failure(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'with spaces.dim'; p.write_text('DIM 1\n2 0\n10 1\n42 10\n')
            bad=Path(td)/'invalid.dim'; bad.write_text('DIM 2\n1 0\n')
            r=self.cli(f'LOAD "{p}"\nSTEP\nLOAD "{bad}"\nREGISTERS\nCONTINUE\nRUN\nEXIT\n')
            self.assertEqual(r.stdout.splitlines(),['42','Cursor: 2','Arrow: 1','42'])
            self.assertIn('Wrong number of coordinates',r.stderr)

    def test_cli_input_eof_is_reported(self):
        r=self.cli('SET INPUT 0\nSET 10 1\nRUN\n')
        self.assertEqual(r.returncode,0)
        self.assertIn('input',r.stderr.lower()); self.assertIn('Error:',r.stderr)

    def test_cli_preserves_literal_backslashes_in_paths(self):
        # Backslashes are path characters on Windows, and valid in a
        # filename on Unix. Test the latter without needing Windows.
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'dir\\image.dim'
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text('DIM 1\n2 0\n10 1\n42 10\n')
            r=self.cli('LOAD dir\\image.dim\nRUN\nEXIT\n',cwd=td)
            self.assertEqual(r.stdout.splitlines(),['42']); self.assertNotIn('Error:',r.stderr)
