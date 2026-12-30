# (C) 2021 Tom Tollenaere
# GNU GPL version 3
# https://dimlanguage.wordpress.com
# Decompiler 1.0.26; DIM 1.5 -> DIMpl 1.3
"""Conservative, compiler-independent DIM decompiler."""
import argparse
from collections import deque
import math
import re
import sys
from pathlib import Path

VERSION = "1.0.26"
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

NAMES = dict(zip("STOP INPUT OUTPUT ADD SUB MUL DIV IF ARROW CURSOR".split(),
                 range(10)))
COUNTS = (0, 1, 1, 3, 3, 3, 3, 4, 1, 1)
OPERATORS = {3: "+", 4: "-", 5: "*", 6: "/"}

# An abstract memory value is either a known number or one of these
# markers. NUMBER includes input, which can be an integer or a float.
FLOAT, INTEGER, NUMBER = "float", "integer", "number"


class Unsupported(ValueError):
    """The program cannot safely be represented by this decompiler."""


def parse_image(source):
    """Read the DIM memory image, without interpreting REM metadata."""
    memory = {}
    d = None
    for line_number, line in enumerate(source.splitlines(), 1):
        tokens = line.split()
        if not tokens:
            continue
        try:
            if d is None:
                if len(tokens) != 2 or tokens[0].upper() != "DIM":
                    raise ValueError("Expected DIM header")
                d = parse_integer(tokens[1])
                if d < 1:
                    raise ValueError("DIM must be positive")
            elif tokens[0].upper() != "REM":
                if len(tokens) != d + 1:
                    raise ValueError("Wrong number of coordinates")
                address = tuple(parse_integer(t) for t in tokens[1:])
                memory[address] = parse_number(tokens[0])
        except ValueError as error:
            raise ValueError(f"Line {line_number}: {error}") from error
    if d is None:
        raise ValueError("Missing DIM header")
    return d, memory


def parse_integer(token):
    if not re.fullmatch(r"[+-]?[0-9]+", token):
        raise ValueError("Expected integer: " + token)
    return int(token)


def parse_number(token):
    if token.upper() in NAMES:
        return NAMES[token.upper()]
    if re.fullmatch(r"[+-]?[0-9]+", token):
        return int(token)
    if not re.fullmatch(
            r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?",
            token):
        raise ValueError("Invalid number: " + token)
    value = float(token)
    if not math.isfinite(value):
        raise ValueError("Non-finite number")
    return value


def advance(p, a, steps=1):
    return tuple(x + steps * y for x, y in zip(p, a))


def known(value):
    return isinstance(value, (int, float))


def kind(value):
    if isinstance(value, float):
        return FLOAT
    if isinstance(value, int):
        return INTEGER
    return value


def same(x, y):
    """Do not confuse an integer with a float, or +0.0 with -0.0."""
    if type(x) is not type(y) or x != y:
        return False
    if isinstance(x, float) and x == 0:
        return math.copysign(1, x) == math.copysign(1, y)
    return True


def join(x, y):
    """Forget a constant when incoming paths disagree, but retain type."""
    if same(x, y):
        return x
    return kind(x) if kind(x) == kind(y) else NUMBER


def arithmetic(op, x, y):
    """Abstract execution of the four DIM arithmetic instructions."""
    if known(x) and known(y):
        try:
            if isinstance(x, float) or isinstance(y, float):
                x, y = float(x), float(y)
            if op == 3:
                result = x + y
            elif op == 4:
                result = x - y
            elif op == 5:
                result = x * y
            else:
                result = x / y
            if isinstance(result, float) and not math.isfinite(result):
                raise ValueError("Non-finite numerical value")
            return result
        except (ValueError, ArithmeticError):
            # The fault may be on a path that abstract analysis cannot
            # prove reachable. Leave the actual operation to runtime.
            pass
    if op == 6 or FLOAT in (kind(x), kind(y)):
        return FLOAT
    if kind(x) == kind(y) == INTEGER:
        return INTEGER
    return NUMBER


def literal(value):
    """DIMpl literals are binary64; refuse silent loss of integer bits."""
    try:
        n = float(value)
    except OverflowError as error:
        raise Unsupported("Integer outside DIMpl numerical range") from error
    if not math.isfinite(n) or n != value:
        raise Unsupported(f"Value {value} is not exactly representable in DIMpl")
    return repr(n)


class Decompiler:
    def __init__(self, dimensions, image, max_states=100000):
        self.d = dimensions
        self.image = image
        self.max_states = max_states
        self.entry = ((0,) * self.d, (1,) + (0,) * (self.d - 1))
        # Each control state has a sparse map of changes to the original
        # memory image. The Cursor AND Arrow identify an instruction.
        self.states = {self.entry: {}}
        self.instructions = {}
        self.writes = set()

    def get(self, state, address):
        return state.get(address, self.image.get(address, 0))

    def put(self, state, address, value):
        if same(value, self.image.get(address, 0)):
            state.pop(address, None)
        else:
            state[address] = value

    def merge(self, old, new):
        merged = {}
        for address in old.keys() | new.keys():
            self.put(merged, address,
                     join(self.get(old, address), self.get(new, address)))
        return merged

    def exact(self, state, address):
        value = self.get(state, address)
        if not known(value):
            raise Unsupported(f"Dynamic opcode or vector component at {address}")
        if isinstance(value, float) and not value.is_integer():
            raise Unsupported(f"Non-integer opcode or vector component at {address}")
        return int(value)

    def vector(self, state, p, a):
        return tuple(self.exact(state, advance(p, a, i)) for i in range(self.d))

    def decode(self, key, state):
        """Decode using the memory at this point, not the initial image."""
        p, a = key
        op = self.exact(state, p)
        if not 0 <= op < len(COUNTS):
            raise Unsupported(f"Invalid opcode {op} at {p}")
        operands = tuple(self.vector(state, advance(p, a, 1 + j * self.d), a)
                         for j in range(COUNTS[op]))
        q = advance(p, a, COUNTS[op] * self.d)
        successor = (advance(q, a), a)
        if op == 0:
            targets = ()
        elif op == 7:
            n = self.get(state, operands[0])
            destinations = tuple((v, a) for v in operands[1:])
            if known(n):
                targets = (destinations[0 if n < 0 else 1 if n == 0 else 2],)
            else:
                targets = destinations
        elif op == 8:
            new_arrow = self.vector(state, operands[0], a)
            if not any(new_arrow):
                raise Unsupported(f"Zero Arrow at {p}")
            # The last operand coordinate is the anchor for the NEW Arrow.
            targets = ((advance(q, new_arrow), new_arrow),)
        elif op == 9:
            targets = ((self.vector(state, operands[0], a), a),)
        else:
            targets = (successor,)
        return op, operands, targets

    def analyse(self):
        """Propagate values until all reachable control states stabilize.

        At unknown IFs all three paths are explored. Joins widen changing
        numbers rather than unrolling loops. Known writes to code are
        therefore handled when the later decoding is still unambiguous.
        """
        queue = deque([self.entry])
        pending = {self.entry}
        while queue:
            key = queue.popleft()
            pending.remove(key)
            state = self.states[key]
            op, operands, targets = self.decode(key, state)
            self.instructions[key] = (op, operands, targets)
            after = dict(state)
            if op == 1:
                self.writes.add(operands[0])
                self.put(after, operands[0], NUMBER)
            elif op in OPERATORS:
                x, y, destination = operands
                self.writes.add(destination)
                value = arithmetic(op, self.get(state, x), self.get(state, y))
                self.put(after, destination, value)
            for target in dict.fromkeys(targets):
                old = self.states.get(target)
                if old is None:
                    if len(self.states) >= self.max_states:
                        raise Unsupported("Control-state limit exceeded")
                    new = dict(after)
                else:
                    new = self.merge(old, after)
                    if old.keys() == new.keys() and all(
                            same(old[k], new[k]) for k in old):
                        continue
                self.states[target] = new
                if target not in pending:
                    queue.append(target)
                    pending.add(target)

    def route(self, key):
        """Bypass purely geometric and unconditional control transfers.

        Stop at a routing cycle instead of accidentally deleting a loop.
        """
        seen = set()
        while key not in seen:
            seen.add(key)
            op, _, targets = self.instructions[key]
            if op not in (7, 8, 9) or len(set(targets)) != 1:
                break
            key = targets[0]
        return key

    def render(self):
        """Translate the reachable control-flow graph to DIMpl statements."""
        self.analyse()
        entry = self.route(self.entry)

        # Walk the normalized graph, arranging ordinary successors first
        # so that sequential instructions need no LABEL or GOTO.
        order, edges, visited = [], {}, set()
        pending = [entry]
        while pending:
            key = pending.pop()
            if key in visited:
                continue
            visited.add(key)
            order.append(key)
            op, operands, targets = self.instructions[key]
            edges[key] = tuple(self.route(t) for t in targets)
            pending.extend(reversed(edges[key]))

        variables = {address: f"V{i}" for i, address in
                     enumerate(sorted(self.writes), 1)}
        labels = {key: f"L{i}" for i, key in enumerate(order, 1)}
        used_labels = set()

        def goto(key):
            used_labels.add(key)
            return "GOTO " + labels[key]

        def read(key, address):
            value = self.get(self.states[key], address)
            if address in variables and not known(value):
                return variables[address]
            if known(value):
                return literal(value)
            raise Unsupported(f"Unrepresentable read at {address}")

        body = {}
        for i, key in enumerate(order):
            op, operands, _ = self.instructions[key]
            targets = edges[key]
            following = order[i + 1] if i + 1 < len(order) else None
            lines = []
            if op == 0:
                lines.append("STOP")
            elif op == 1:
                lines.append("INPUT " + variables[operands[0]])
            elif op == 2:
                lines.append("OUTPUT " + read(key, operands[0]))
            elif op in OPERATORS:
                x, y, destination = operands
                a, b = (self.get(self.states[key], t) for t in (x, y))
                result = arithmetic(op, a, b)
                if known(result):
                    # In particular, fold exact integer arithmetic before
                    # conversion to DIMpl's binary64 representation.
                    expr = literal(result)
                else:
                    if FLOAT not in (kind(a), kind(b)):
                        raise Unsupported(
                            f"Arithmetic at {key[0]} may require exact integer semantics")
                    expr = f"{read(key, x)} {OPERATORS[op]} {read(key, y)}"
                lines.append(f"LET {variables[destination]} = {expr}")

            if op == 7 and len(set(targets)) > 1:
                neg, zero, pos = targets
                value = read(key, operands[0])
                if neg == zero:
                    condition, yes, no = "<=", neg, pos
                elif neg == pos:
                    condition, yes, no = "<>", neg, zero
                elif zero == pos:
                    condition, yes, no = ">=", zero, neg
                else:
                    condition = None
                if condition is not None:
                    if yes == following:
                        opposites = {"<=": ">", "<>": "=", ">=": "<"}
                        condition, yes, no = opposites[condition], no, yes
                    lines.append(f"IF {value} {condition} 0 THEN {goto(yes)}")
                    if no != following:
                        lines.append(goto(no))
                else:
                    lines.append(f"IF {value} < 0 THEN {goto(neg)}")
                    lines.append(f"IF {value} = 0 THEN {goto(zero)}")
                    if pos != following:
                        lines.append(goto(pos))
            elif targets and targets[0] != following:
                lines.append(goto(targets[0]))
            body[key] = lines

        # A known read has already become a literal. At a merged read, a
        # variable may still hold its initial value on some incoming path.
        # Initialize all written cells, including reused instruction cells.
        result = []
        for address, name in variables.items():
            result.append(f"REM {name} = DIM cell {address}")
            result.append(f"LET {name} = {literal(self.image.get(address, 0))}")
        for key in order:
            if key in used_labels:
                result.append(f"LABEL {labels[key]}")
            result.extend(body[key])
        return "\n".join(result) + "\n"


def decompile_source(source, filename="<source>", max_states=100000):
    if max_states < 1:
        raise ValueError("Control-state limit must be positive")
    d, image = parse_image(source.lstrip("\ufeff"))
    body = Decompiler(d, image, max_states).render()
    filename = filename.replace("\n", " ").replace("\r", " ")
    return (f"REM Decompiler: dimd.py {VERSION}\n"
            "REM DIM: 1.5\nREM DIMpl: 1.3\n"
            f"REM Source: {filename}\n"
            "REM https://dimlanguage.wordpress.com\n" + body)


def main():
    parser = argparse.ArgumentParser(description="DIM-to-DIMpl decompiler")
    parser.add_argument("--version", action="version",
                        version=f"dimd.py {VERSION}; DIM 1.5 -> DIMpl 1.3")
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--max-states", type=int, default=100000)
    args = parser.parse_args()
    try:
        source = args.source.read_text(encoding="utf-8-sig")
        result = decompile_source(source, args.source.name, args.max_states)
        args.output.write_text(result, encoding="utf-8")
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
