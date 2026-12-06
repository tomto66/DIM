# GNU GPL version 3; https://dimlanguage.wordpress.com
# DIMpl 1.3 specification-conformance regressions, all compilation modes.
import math
import sys
import unittest
from compiler.dimc import compile_source
from test_support import source_run


class DIMplConformanceTests(unittest.TestCase):
    def check_all(self, source, expected, inputs=()):
        for mode in range(1,5):
            with self.subTest(mode=mode):
                actual=source_run(source,inputs,mode)
                self.assertEqual(len(actual),len(expected))
                for a,b in zip(actual,expected):
                    self.assertIs(type(a),float)
                    self.assertEqual(a.hex(),float(b).hex())

    def test_binary64_rounding_and_underflow(self):
        self.check_all('OUTPUT 9007199254740992 + 1\nOUTPUT 5e-324 / 2\nOUTPUT 1.5e-6\nOUTPUT 7/2',
                       [float(2**53),0.,1.5e-6,3.5])
        self.check_all('INPUT X\nOUTPUT X\nOUTPUT X+1',[float(2**53),float(2**53)],[2**53+1])

    def test_signed_zero(self):
        self.check_all('OUTPUT -0\nLET Z = -0.0\nOUTPUT Z\nOUTPUT -Z\nOUTPUT Z*2\nOUTPUT Z/2\nOUTPUT 0-Z',
                       [-0.,-0.,0.,-0.,-0.,0.])
        self.check_all('INPUT X\nOUTPUT X\nLET Y=X\nOUTPUT Y\nOUTPUT -X',[-0.,-0.,0.],[-0.0])

    def test_comparison_extremes(self):
        ops={'=':lambda a,b:a==b,'<>':lambda a,b:a!=b,'<':lambda a,b:a<b,
             '>':lambda a,b:a>b,'<=':lambda a,b:a<=b,'>=':lambda a,b:a>=b}
        source='INPUT X\nINPUT Y\n'+'\n'.join(f'IF X {op} Y THEN OUTPUT 1 ELSE OUTPUT 0' for op in ops)
        mx=sys.float_info.max; small=5e-324
        for a,b in [(mx,-mx),(-mx,mx),(mx,mx),(-mx,-mx),(small,0.),(-small,small),
                    (small,2*small),(-0.,0.),(1.,math.nextafter(1.,2.))]:
            with self.subTest(a=a,b=b):
                self.check_all(source,[int(c(a,b)) for c in ops.values()],[a,b])

    def test_execution_errors(self):
        for mode in range(1,5):
            for source,inputs in [('OUTPUT 1/0',[]),('OUTPUT 1e308*2',[]),
                                  ('OUTPUT -1e308-1e308',[]),('INPUT X\nOUTPUT X',[2**2000])]:
                with self.subTest(mode=mode,source=source):
                    with self.assertRaises((ValueError,ArithmeticError)):
                        source_run(source,inputs,mode)
            with self.assertRaises(ValueError): compile_source('OUTPUT 1e999',mode)

    def test_syntax_case_precedence_and_implicit_stop(self):
        self.check_all('rem ignored @ #\nlet a_2=20; OuTpUt A_2/2/2; output 10-3-2\noutput unknown\noutput +(-2*3)\nif ((A_2+1)>20) then output 9',
                       [5,5,0,-6,9])
        self.check_all('REM comment only',[])
        self.check_all('GOTO DONE\nOUTPUT 99\nLABEL DONE',[])

    def test_nearest_else_and_global_variables(self):
        self.check_all('IF 1=1 THEN IF 0=1 THEN OUTPUT 9 ELSE OUTPUT 2 ELSE OUTPUT 3\n'
                       'IF 1=1 THEN\nBEGIN\nLET X=4\nBEGIN\nLET Y=X+1\nEND\nEND\nELSE OUTPUT 0\nOUTPUT Y',[2,5])

    def test_jump_into_conditional_and_crossing_loops(self):
        self.check_all('GOTO INNER\nIF 0=1 THEN BEGIN\nLABEL INNER\nLET X=7\nOUTPUT X\nEND ELSE OUTPUT 99\nOUTPUT X',[7,7])
        self.check_all('LET X=0\nLABEL A\nLET X=X+1\nIF X=1 THEN GOTO B\nOUTPUT X\nSTOP\nLABEL B\nLET X=X+1\nGOTO A',[3])
        self.check_all('LET N=0\nLABEL L1\nLET N=N+1\nLABEL L2\nIF N<2 THEN GOTO L1\nIF N<3 THEN BEGIN\nLET N=N+1\nGOTO L2\nEND\nOUTPUT N',[3])

    def test_eof_is_not_a_language_keyword(self):
        self.check_all('LET EOF=4\nOUTPUT EOF\nGOTO DONE\nLABEL EOF\nOUTPUT 99\nLABEL DONE',[4])
        for mode in range(1,5):
            with self.assertRaises(ValueError): compile_source('EOF\nOUTPUT 7',mode)

    def test_reject_invalid_grammar_and_labels(self):
        bad=['GOTO missing','LABEL L\nLABEL l','IF 1 THEN OUTPUT 1','BEGIN\nOUTPUT 1',
             'OUTPUT 1 AND 2','OUTPUT 1 2','LET 2A=7','OUTPUT (1+2','OUTPUT 1\nELSE OUTPUT 2']
        for mode in range(1,5):
            for source in bad:
                with self.subTest(mode=mode,source=source):
                    with self.assertRaises(ValueError): compile_source(source,mode)
