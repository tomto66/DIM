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
    return out + [None]  # Internal sentinel, never a source identifier.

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
        if t is None:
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

    def block(self, end=None):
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
        self.conditional_depth = 0
        self.instruction_depths = []
        self.source_gotos = []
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
        self.instruction_depths.append(self.conditional_depth)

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
            self.emit(5, self.constant(-1.0), x, z)  # Preserve the sign of zero.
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
            # Subtract +0.0 rather than adding it: preserve binary64 -0.0.
            self.emit(4, self.expression(a[2]), self.zero, self.var(a[1]))
        elif t == "INPUT":
            v = self.var(a[1])
            self.emit(1, v)
            # Coerce integer DIM input to binary64 without losing signed zero.
            self.emit(4, v, self.zero, v)
        elif t == "OUTPUT":
            self.emit(2, self.expression(a[1]))
        elif t == "STOP":
            self.emit(0)
        elif t == "LABEL":
            self.mark(("label", a[1]))
        elif t == "GOTO":
            target = ("label", a[1])
            self.source_gotos.append((len(self.code), target))
            self.jump(target)
        elif t == "IF":
            self.conditional_depth += 1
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
            self.conditional_depth -= 1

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

def block_axes(compiler, blocks):
    """Reuse axes according to source loop and conditional nesting.

    Backward source GOTOs define lexical loop spans. Merge backedges to
    the same header; strictly contained spans add a nesting level, while
    sequential or crossing spans can reuse axes. Compiler-generated IFs
    and jumps do not count as additional source branches.
    """
    ends = {}
    for pos, target in compiler.source_gotos:
        start = compiler.labels[target]
        if start <= pos:
            ends[start] = max(ends.get(start, start), pos + 1)
    loops = sorted(ends.items(), key=lambda span: (span[0], -span[1]))
    levels = []
    for start, end in loops:
        level = 1 + max((depth for lo, hi, depth in levels
                         if lo <= start and end <= hi and (lo, hi) != (start, end)),
                        default=0)
        levels.append((start, end, level))
    axes = []
    for start, end in blocks:
        depth = max((depth for lo, hi, depth in levels if lo <= start < hi), default=0)
        # Inside loops, branch checks reuse the loop axis. Outside loops,
        # source IF nesting determines the axis, not the number of IFs.
        axes.append(depth - 1 if depth else max(compiler.instruction_depths[start:end], default=0))
    # Dimensional modes retain a genuinely two-dimensional minimum layout.
    if not any(axes):
        axes = [1] * len(blocks)
    return max(2, 1 + max(axes)), axes


def dimensional_image(compiler, mode):
    # Basic blocks run along different coordinate axes. Entry and exit
    # stubs normalize the Arrow to e1 for transfers between blocks.
    code = compiler.code
    starts = sorted({0, *compiler.labels.values(),
                     *(i+1 for i,(op,_) in enumerate(code[:-1]) if op in (0,7))})
    blocks = list(zip(starts, starts[1:]+[len(code)]))
    d, axes = block_axes(compiler, blocks)
    origin = (0,)*d
    def axis_address(x):
        return (x,) + (0,)*(d-1)
    def move(p, axis, n=1):
        return p[:axis]+(p[axis]+n,)+p[axis+1:]
    # Each block occupies a disjoint slab in the first dimension.
    # Axis-zero blocks execute directly on the routing axis, so reserve
    # enough space for the longest such block and its terminal transfer.
    slab = max(6*d+4, max((sum(1+d*len(args) for _,args in code[i:end]) + 4*d+1
                          for (i,end),axis in zip(blocks,axes) if axis == 0), default=0))
    loc = {i:axis_address((j+1)*slab) for j,(i,_) in enumerate(blocks)}
    labels = {k:loc[i] for k,i in compiler.labels.items()}
    data = {k:axis_address(-1-i) for i,k in enumerate(compiler.data)}
    # Vectors used by ARROW are distinct from computational data.
    ndata = len(data)
    enter = {j:axis_address(-ndata-d*j) for j in range(1,d)}
    leave = {j:axis_address(-ndata-d*d-j) for j in range(1,d)}
    def build():
        cells = {}
        def put(p, n):
            if p in cells:
                raise ValueError("Overlapping block encodings")
            cells[p] = n
        def emit(p, axis, op, args):
            values = [op] + [n for a in args for n in a]
            for j,n in enumerate(values):
                put(move(p,axis,j),n)
            return move(p,axis,len(values)-1)
        def operands(args):
            return [data[k] if k in data else labels[k] for k in args]
        for axis in range(1,d):
            for j in range(d):
                put(move(enter[axis],0,j),int(j==axis))
                put(move(leave[axis],axis,j),int(j==0))
        zero = data[compiler.zero]
        # The origin is a one-time entry trampoline, never a branch target.
        emit(origin,0,7,[zero,loc[0],loc[0],loc[0]])
        for b,(i,end) in enumerate(blocks):
            axis = axes[b]
            if axis == 0:
                p = loc[i]
            else:
                q = emit(loc[i],0,8,[enter[axis]])
                p = move(q,axis)
            terminal = code[end-1][0]
            body_end = end-1 if terminal==7 else end
            for op,args in code[i:body_end]:
                q = emit(p,axis,op,operands(args))
                p = move(q,axis)
            if terminal==0:
                continue
            if axis != 0:
                q = emit(p,axis,8,[leave[axis]])
                p = move(q,0)
            if terminal==7:
                emit(p,0,7,operands(code[end-1][1]))
            else:
                emit(p,0,7,[zero,loc[end],loc[end],loc[end]])
        for k,p in data.items():
            n = compiler.data[k]
            if p in cells and cells[p] != n:
                if not (mode==4 and p==origin and k[0]=="internal"):
                    raise ValueError("Incompatible shared cell")
            elif p not in cells or k[0]=="constant":
                cells[p] = n
        return cells
    cells = build()
    spatial = temporal = 0
    if mode >= 3:
        # Share immutable constants with compatible static code cells.
        # Rebuild and validate every trial relocation before accepting it.
        for k,n in compiler.data.items():
            if k[0] != "constant":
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
                    spatial += 1
                    break
                data[k] = old
    if mode == 4:
        # Internal temporaries are written before any reachable read.
        # No generated control-flow target can return to the trampoline.
        for k in compiler.data:
            if k[0] == "internal":
                old = data[k]
                data[k] = origin
                try:
                    cells = build()
                except ValueError:
                    data[k] = old
                    continue
                temporal = 1
                break
    return d,cells,spatial,temporal

def compile_source(source, mode=1, filename="<source>"):
    if mode not in (1,2,3,4):
        raise ValueError("Invalid compilation mode")
    compiler = Compiler()
    linear = compiler.compile(source)
    if mode == 1:
        d, cells = 1, {(p,):n for p,n in linear.items()}
        spatial = temporal = 0
    else:
        d, cells, spatial, temporal = dimensional_image(compiler, mode)
    filename = filename.replace("\n", " ").replace("\r", " ")
    header = [f"DIM {d}", f"REM Compiler: dimc.py {VERSION} (development)",
              "REM DIMpl: 1.3", "REM DIM: 1.5", f"REM Mode: {mode}",
              f"REM Source: {filename}", "REM https://dimlanguage.wordpress.com",
              f"REM Spatial shared cells: {spatial}", f"REM Temporal reused cells: {temporal}"]
    return "\n".join(header + [f"{n} " + " ".join(map(str,p)) for p,n in sorted(cells.items()) if not (type(n) is int and n == 0)]) + "\n"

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
