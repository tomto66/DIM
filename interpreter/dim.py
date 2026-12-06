# (C) 2010 Tom Tollenaere
# GNU GPL version 3
# https://dimlanguage.wordpress.com
# DIM interpreter 1.5.26 (development); DIM language 1.5
"""DIM reference interpreter, development version 1.5.26."""
import math
import re
import shlex
import sys
from pathlib import Path

__version__ = '1.5.26'
if hasattr(sys, 'set_int_max_str_digits'):
    sys.set_int_max_str_digits(0)
NAMES = dict(zip('STOP INPUT OUTPUT ADD SUB MUL DIV IF ARROW CURSOR'.split(), range(10)))
COUNTS = (0, 1, 1, 3, 3, 3, 3, 4, 1, 1)


def integer(s):
    if not re.fullmatch(r'[+-]?[0-9]+', s):
        raise ValueError('Expected integer: ' + s)
    return int(s)


def finite(n):
    if isinstance(n, float) and not math.isfinite(n):
        raise ValueError('Non-finite numerical value')
    return n


def number(s, mnemonic=False):
    if mnemonic and s.upper() in NAMES:
        return NAMES[s.upper()]
    if re.fullmatch(r'[+-]?[0-9]+', s):
        return int(s)
    if not re.fullmatch(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?', s):
        raise ValueError('Invalid number: ' + s)
    return finite(float(s))


def exact(n):
    if isinstance(n, float) and not n.is_integer():
        raise ValueError('Non-integer opcode or vector component')
    return int(n)


def advance(p, a, k=1):
    return tuple(x+k*y for x,y in zip(p,a))


class Machine:
    def __init__(self, d=1):
        if d < 1:
            raise ValueError('DIM must be positive')
        self.d = d
        self.memory = {}
        self.reset()

    def reset(self):
        self.cursor = (0,)*self.d
        self.arrow = (1,)+(0,)*(self.d-1)

    def get(self, p):
        return self.memory.get(p, 0)

    def vector(self, p, a):
        # Most compiler-generated arrows are axis-aligned. Avoid D squared
        # coordinate arithmetic when decoding vectors along a single axis.
        axes = [j for j, v in enumerate(a) if v]
        if len(axes) == 1:
            j = axes[0]
            head, tail, start, stride = p[:j], p[j+1:], p[j], a[j]
            return tuple(exact(self.get(head + (start+i*stride,) + tail)) for i in range(self.d))
        return tuple(exact(self.get(advance(p,a,i))) for i in range(self.d))

    def step(self, read=input, write=print):
        p,a = self.cursor,self.arrow
        o = exact(self.get(p))
        if not 0 <= o < len(COUNTS):
            raise ValueError('Invalid opcode: '+str(o))
        if o == 0:
            return False
        k = COUNTS[o]
        if a == (1,) + (0,)*(self.d-1):
            # Decode axis-aligned operands without repeatedly advancing D-tuples.
            start, tail, d, get = p[0]+1, p[1:], self.d, self.get
            v = [tuple(exact(get((i,)+tail)) for i in range(start+j*d,start+(j+1)*d)) for j in range(k)]
        else:
            v = [self.vector(advance(p,a,1+j*self.d),a) for j in range(k)]
        q = advance(p,a,k*self.d)
        nxt = advance(q,a)
        if o == 1:
            try:
                value = number(read())
            except EOFError as e:
                raise ValueError("End of input during INPUT") from e
            self.memory[v[0]] = value
        elif o == 2:
            write(self.get(v[0]))
        elif 3 <= o <= 6:
            x,y = self.get(v[0]),self.get(v[1])
            if isinstance(x,float) or isinstance(y,float):
                x,y = float(x),float(y)
            if o == 3: n = x+y
            elif o == 4: n = x-y
            elif o == 5: n = x*y
            else: n = x/y
            self.memory[v[2]] = finite(n)
        elif o == 7:
            n = self.get(v[0])
            nxt = v[1 if n<0 else 2 if n==0 else 3]
        elif o == 8:
            b = self.vector(v[0],a)
            if not any(b): raise ValueError('Zero Arrow')
            nxt = advance(q,b)
            self.arrow = b
        elif o == 9:
            nxt = self.vector(v[0],a)
        self.cursor = nxt
        return True

    def run(self):
        while self.step(): pass

    def coords(self, tokens):
        if len(tokens) != self.d: raise ValueError('Wrong number of coordinates')
        return tuple(map(integer,tokens))

    def listing(self):
        return '\n'.join([f'DIM {self.d}']+[f'{v} '+ ' '.join(map(str,p)) for p,v in sorted(self.memory.items())])+'\n'

    @classmethod
    def load(cls, filename):
        m = None
        for i,line in enumerate(Path(filename).read_text(encoding='utf-8-sig').splitlines(),1):
            t = line.split()
            if not t: continue
            try:
                if m is None:
                    if len(t)!=2 or t[0].upper()!='DIM': raise ValueError('Expected DIM header')
                    m = cls(integer(t[1]))
                elif t[0].upper()!='REM':
                    m.memory[m.coords(t[1:])] = number(t[0],True)
            except ValueError as e:
                raise ValueError(f'Line {i}: {e}') from e
        if m is None: raise ValueError('Missing DIM header')
        return m


def main():
    m = Machine()
    if sys.argv[1:] == ['--version']:
        print(f'DIM interpreter {__version__} (development); DIM language 1.5')
        return 0
    if len(sys.argv)>2:
        print('Usage: python dim.py [filename]',file=sys.stderr); return 2
    if len(sys.argv)==2:
        try: m = Machine.load(sys.argv[1])
        except (ValueError,OSError) as e: print(f'Error: {e}',file=sys.stderr); return 1
    print(f'DIM interpreter {__version__} (development); DIM language 1.5',file=sys.stderr)
    while True:
        try:
            print('DIM> ', end='', file=sys.stderr, flush=True)
            # Quoting groups filenames; backslashes remain path characters.
            lexer = shlex.shlex(input(), posix=True)
            lexer.whitespace_split = True
            lexer.commenters = ''
            lexer.escape = ''
            t = list(lexer)
            if not t: continue
            c,args = t[0].upper(),t[1:]
            counts = {'DIM':1,'LOAD':1,'SAVE':1,'LIST':0,'SET':m.d+1,'GET':m.d,'ARROW':m.d,'CURSOR':m.d,'REGISTERS':0,'RUN':0,'STEP':0,'CONTINUE':0,'EXIT':0}
            if c not in counts: raise ValueError('Unknown command: '+c)
            if len(args)!=counts[c]: raise ValueError('Wrong number of arguments')
            if c=='EXIT': return 0
            if c=='DIM': m=Machine(integer(args[0]))
            elif c=='LOAD': m=Machine.load(args[0])
            elif c=='SAVE': Path(args[0]).write_text(m.listing(),encoding='utf-8')
            elif c=='LIST': print(m.listing(),end='')
            elif c=='SET': m.memory[m.coords(args[1:])]=number(args[0],True)
            elif c=='GET': print(m.get(m.coords(args)))
            elif c=='ARROW':
                a=m.coords(args)
                if not any(a): raise ValueError('Zero Arrow')
                m.arrow=a
            elif c=='CURSOR': m.cursor=m.coords(args)
            elif c=='REGISTERS':
                print('Cursor:',*m.cursor); print('Arrow:',*m.arrow)
            elif c=='STEP':
                if not m.step(): print('STOP', file=sys.stderr)
            elif c in ('RUN','CONTINUE'):
                if c=='RUN': m.reset()
                m.run()
        except KeyboardInterrupt: print('\nInterrupted', file=sys.stderr)
        except EOFError: return 0
        except (ValueError,ArithmeticError,OSError) as e: print(f'Error: {e}',file=sys.stderr)

if __name__=='__main__':
    sys.exit(main())
