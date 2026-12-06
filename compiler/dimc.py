# (C) 2010 Tom Tollenaere
# GNU GPL version 3
# https://dimlanguage.wordpress.com
# Compiler 1.3.26 (development); DIMpl 1.3 -> DIM 1.5
"""Baseline DIMpl compiler, four development modes."""
import argparse
import math
import re
from pathlib import Path

VERSION = "1.3.26"
TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9_]*|(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?|<>|<=|>=|[=<>+*/();-]|\n")
NAME = re.compile(r"[A-Z][A-Z0-9_]*\Z")
KEYWORDS = set("LET INPUT OUTPUT IF THEN ELSE BEGIN END LABEL GOTO STOP REM".split())

def tokenize(source):
    out = []
    for line in source.splitlines():
        p = 0
        while p < len(line):
            if line[p].isspace():
                p += 1
                continue
            m = TOKEN.match(line, p)
            if not m:
                raise ValueError("Invalid token near " + line[p:])
            t = m.group().upper()
            if t == "REM":
                break
            out.append(t)
            p = m.end()
        out.append(";")
    return out + ["EOF"]

class Parser:
    def __init__(self, source):
        self.tokens = tokenize(source)
        self.i = 0

    def peek(self):
        return self.tokens[self.i]

    def take(self, expected=None):
        t = self.peek()
        if expected is not None and t != expected:
            raise ValueError(f"Expected {expected}, found {t}")
        if t == "EOF":
            raise ValueError("Unexpected end of source")
        self.i += 1
        return t

    def skip(self):
        while self.peek() == ";":
            self.take()

    def name(self):
        t = self.take()
        if not NAME.fullmatch(t) or t in KEYWORDS:
            raise ValueError("Invalid identifier: " + t)
        return t

    def expr(self, precedence=0):
        t = self.take()
        if t in ("+", "-"):
            a = ("unary", t, self.expr(3))
        elif t == "(":
            a = self.expr()
            self.take(")")
        elif NAME.fullmatch(t) and t not in KEYWORDS:
            a = ("var", t)
        else:
            n = float(t)
            if not math.isfinite(n):
                raise ValueError("Non-finite literal")
            a = ("num", n)
        levels = {"+":1, "-":1, "*":2, "/":2}
        while levels.get(self.peek(), 0) > precedence:
            op = self.take()
            a = ("binary", op, a, self.expr(levels[op]))
        return a

    def condition(self):
        start = self.i
        if self.peek() == "(":
            try:
                self.take("(")
                a = self.condition()
                self.take(")")
                return a
            except ValueError:
                self.i = start
        a = self.expr()
        op = self.take()
        if op not in ("=", "<>", "<", ">", "<=", ">="):
            raise ValueError("Expected comparison")
        return (op, a, self.expr())

    def statement(self):
        t = self.take()
        if t == "LET":
            v = self.name()
            self.take("=")
            return (t, v, self.expr())
        if t in ("INPUT", "LABEL", "GOTO"):
            return (t, self.name())
        if t == "OUTPUT":
            return (t, self.expr())
        if t == "STOP":
            return (t,)
        if t == "BEGIN":
            a = self.block("END")
            self.take("END")
            return ("BLOCK", a)
        if t == "IF":
            cond = self.condition()
            self.take("THEN")
            self.skip()
            yes = self.statement()
            saved = self.i
            self.skip()
            no = None
            if self.peek() == "ELSE":
                self.take()
                self.skip()
                no = self.statement()
            else:
                self.i = saved
            return (t, cond, yes, no)
        raise ValueError("Unknown statement: " + t)

    def block(self, end="EOF"):
        a = []
        self.skip()
        while self.peek() != end:
            a.append(self.statement())
            if self.peek() not in (";", end):
                raise ValueError("Expected statement separator")
            self.skip()
        return a

class Compiler:
    def __init__(self):
        self.code = []
        self.data = {}
        self.labels = {}
        self.serial = 0
        self.zero = self.constant(0.0)

    def fresh(self):
        self.serial += 1
        return ("internal", self.serial)

    def constant(self, n):
        k = ("constant", n)
        self.data[k] = n
        return k

    def var(self, name):
        k = ("variable", name)
        self.data.setdefault(k, 0.0)
        return k

    def temp(self):
        k = self.fresh()
        self.data[k] = 0.0
        return k

    def emit(self, op, *args):
        self.code.append((op, args))

    def mark(self, k):
        if k in self.labels:
            raise ValueError("Duplicate label: " + str(k))
        self.labels[k] = len(self.code)

    def jump(self, k):
        self.emit(7, self.zero, k, k, k)

    def expression(self, a):
        kind = a[0]
        if kind == "num":
            return self.constant(a[1])
        if kind == "var":
            return self.var(a[1])
        if kind == "unary":
            x = self.expression(a[2])
            if a[1] == "+":
                return x
            z = self.temp()
            self.emit(4, self.zero, x, z)
            return z
        x, y = self.expression(a[2]), self.expression(a[3])
        z = self.temp()
        self.emit({"+":3,"-":4,"*":5,"/":6}[a[1]], x, y, z)
        return z

    def statement(self, a):
        t = a[0]
        if t == "BLOCK":
            for s in a[1]:
                self.statement(s)
        elif t == "LET":
            self.emit(3, self.expression(a[2]), self.zero, self.var(a[1]))
        elif t == "INPUT":
            v = self.var(a[1])
            self.emit(1, v)
            self.emit(3, v, self.zero, v)
        elif t == "OUTPUT":
            self.emit(2, self.expression(a[1]))
        elif t == "STOP":
            self.emit(0)
        elif t == "LABEL":
            self.mark(("label", a[1]))
        elif t == "GOTO":
            self.jump(("label", a[1]))
        elif t == "IF":
            op, left, right = a[1]
            x, y = self.expression(left), self.expression(right)
            z = self.temp()
            yes, no, done = self.fresh(), self.fresh(), self.fresh()
            signs = {"=":{0},"<>":{-1,1},"<":{-1},">":{1},"<=":{-1,0},">=":{0,1}}[op]
            # Opposite signs can be compared without overflowing subtraction.
            xn, xz, xp, diff = (self.fresh() for _ in range(4))
            dest = lambda sign: yes if sign in signs else no
            self.emit(7, x, xn, xz, xp)
            self.mark(xn)
            self.emit(7, y, diff, dest(-1), dest(-1))
            self.mark(xz)
            self.emit(7, y, dest(1), dest(0), dest(-1))
            self.mark(xp)
            self.emit(7, y, dest(1), dest(1), diff)
            self.mark(diff)
            self.emit(4, x, y, z)
            self.emit(7, z, *(dest(s) for s in (-1,0,1)))
            self.mark(yes)
            self.statement(a[2])
            self.jump(done)
            self.mark(no)
            if a[3] is not None:
                self.statement(a[3])
            self.mark(done)

    def compile(self, source):
        for a in Parser(source).block():
            self.statement(a)
        self.emit(0)
        offsets = []
        p = 0
        for op, args in self.code:
            offsets.append(p)
            p += 1 + len(args)
        addresses = {k: offsets[i] for k,i in self.labels.items()}
        for k in self.data:
            addresses[k] = p
            p += 1
        cells = {}
        for (op,args), pos in zip(self.code,offsets):
            cells[pos] = op
            for i,k in enumerate(args,1):
                if k not in addresses:
                    raise ValueError("Undefined label: " + str(k))
                cells[pos+i] = addresses[k]
        for k,n in self.data.items():
            cells[addresses[k]] = n
        return cells

def dimensional_image(compiler, mode):
    # Every instruction occupies a separate lane. IF transfers between lanes.
    # Arrow remains e1; all other axes are used by instruction locations.
    code = compiler.code
    d = min(24, max(2, 1 + sum(op == 7 for op, _ in code)))
    origin = (0,) * d
    def lane(i):
        p = [0] * d
        p[1 + i % (d-1)] = 1 + i // (d-1)
        return tuple(p)
    loc = [lane(i) for i in range(len(code))]
    labels = {k: loc[i] for k,i in compiler.labels.items()}
    data = {k: (-1-i,) + (0,)*(d-1) for i,k in enumerate(compiler.data)}
    def build():
        cells = {}
        def emit(p, op, args):
            values = [op] + [n for a in args for n in a]
            for j,n in enumerate(values):
                cells[(p[0]+j,)+p[1:]] = n
            return (p[0]+len(values),)+p[1:]
        zero = data[compiler.zero]
        emit(origin,7,[zero,loc[0],loc[0],loc[0]])
        for i,(op,args) in enumerate(code):
            operands = [data[k] if k in data else labels[k] for k in args]
            end = emit(loc[i],op,operands)
            if op not in (0,7):
                emit(end,7,[zero,loc[i+1],loc[i+1],loc[i+1]])
        for k,p in data.items():
            n = compiler.data[k]
            if p in cells and cells[p] != n:
                # A temporal reuse cell retains its initial instruction value.
                if not (mode == 4 and p == origin and k[0] == "internal"):
                    raise ValueError("Incompatible shared cell")
            elif p not in cells or k[0] == "constant":
                cells[p] = n
        return cells
    cells = build()
    if mode >= 3:
        # Share immutable constants with non-entry instruction operand cells.
        # Integer-valued floats are valid vector components.
        for k,n in compiler.data.items():
            if k[0] != "constant" or k == compiler.zero:
                continue
            old = data[k]
            for p,v in sorted(cells.items()):
                if p[0] <= 0 or p in data.values() or v != n:
                    continue
                data[k] = p
                try:
                    candidate = build()
                except ValueError:
                    data[k] = old
                    continue
                if len(candidate) < len(cells):
                    cells = candidate
                    break
                data[k] = old
    if mode == 4:
        # Entry trampoline is never revisited by generated control flow.
        # Internal temporaries are written before any reachable read.
        for k in compiler.data:
            if k[0] == "internal":
                old = data[k]
                data[k] = origin
                try:
                    cells = build()
                except ValueError:
                    data[k] = old
                    continue
                break
    return d,cells

def compile_source(source, mode=1, filename="<source>"):
    if mode not in (1,2,3,4):
        raise ValueError("Invalid compilation mode")
    compiler = Compiler()
    linear = compiler.compile(source)
    if mode == 1:
        d, cells = 1, {(p,):n for p,n in linear.items()}
    else:
        d, cells = dimensional_image(compiler, mode)
    filename = filename.replace("\n", " ").replace("\r", " ")
    header = [f"DIM {d}", f"REM Compiler: dimc.py {VERSION} (development)",
              "REM DIMpl: 1.3", "REM DIM: 1.5", f"REM Mode: {mode}",
              f"REM Source: {filename}", "REM https://dimlanguage.wordpress.com"]
    return "\n".join(header + [f"{n} " + " ".join(map(str,p)) for p,n in sorted(cells.items())]) + "\n"

def main():
    p = argparse.ArgumentParser(description="DIMpl baseline compiler")
    p.add_argument("--version", action="version", version=f"dimc.py {VERSION} (development); DIMpl 1.3 -> DIM 1.5")
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--mode", type=int, choices=range(1,5), default=1)
    a = p.parse_args()
    try:
        result = compile_source(a.source.read_text(encoding="utf-8-sig"), a.mode, a.source.name)
        a.output.write_text(result, encoding="utf-8")
    except (ValueError, OSError) as e:
        p.exit(1, f"Error: {e}\n")

if __name__ == "__main__":
    main()
