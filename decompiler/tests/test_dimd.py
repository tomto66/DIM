# GNU GPL version 3; https://dimlanguage.wordpress.com
import json
import math
from pathlib import Path
import tempfile
import unittest

from decompiler.dimd import decompile_source, Unsupported
from interpreter.dim import Machine
from test_support import ROOT, execute, source_run


class DecompilerTests(unittest.TestCase):
    def assert_roundtrip(self, image, inputs=()):
        source = decompile_source(image)
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "original.dim"
            p.write_text(image, encoding="utf-8")
            expected = execute(Machine.load(p), inputs)
        actual = source_run(source, inputs)
        self.assertEqual(expected, actual)
        for a, b in zip(expected, actual):
            if a == 0:
                self.assertEqual(math.copysign(1, a), math.copysign(1, b))
        return source

    def test_published_images(self):
        # The original DIM file is the reference, not the DIMpl source.
        # This includes the spatial and temporal entanglement in modes 3/4.
        for p in sorted((ROOT / "examples/dim").rglob("*.dim")):
            tests = (p.with_suffix(".tests.json") if "handwritten" in p.parts
                     else ROOT / "examples/dimpl" / p.with_suffix(".tests.json").name)
            source = decompile_source(p.read_text(encoding="utf-8"), p.name)
            for case in json.loads(tests.read_text(encoding="utf-8"))["cases"]:
                with self.subTest(file=str(p.relative_to(ROOT)), inputs=case["inputs"]):
                    expected = execute(Machine.load(p), case["inputs"])
                    actual = source_run(source, case["inputs"])
                    self.assertEqual(expected, actual)
                    for a, b in zip(expected, actual):
                        if a == 0:
                            self.assertEqual(math.copysign(1, a), math.copysign(1, b))

    def test_known_code_write(self):
        # ADD rewrites the next opcode from implicit STOP to OUTPUT.
        image = """DIM 1
ADD 0
20 1
21 2
4 3
22 5
1 20
1 21
42 22
"""
        self.assertIn("OUTPUT 42.0", self.assert_roundtrip(image))

    def test_dynamic_opcode_is_rejected(self):
        image = """DIM 1
INPUT 0
2 1
"""
        with self.assertRaisesRegex(Unsupported, "Dynamic opcode"):
            decompile_source(image)

    def test_cursor_indirect_jump(self):
        image = """DIM 1
CURSOR 0
20 1
10 20
OUTPUT 10
30 11
-0.0 30
"""
        self.assertIn("OUTPUT -0.0", self.assert_roundtrip(image))

    def test_non_axis_arrow(self):
        image = """DIM 2
ARROW 0 0
20 1 0
20 2 0
1 20 20
-1 21 20
OUTPUT 3 -1
8 4 -2
9 5 -3
42.5 8 9
"""
        self.assertIn("OUTPUT 42.5", self.assert_roundtrip(image))

    def test_unrepresentable_integer_is_rejected(self):
        image = "DIM 1\nOUTPUT 0\n10 1\n9007199254740993 10\n"
        with self.assertRaisesRegex(Unsupported, "not exactly representable"):
            decompile_source(image)

    def test_unknown_integer_arithmetic_is_rejected(self):
        image = """DIM 1
INPUT 0
20 1
ADD 2
20 3
21 4
22 5
1 21
"""
        with self.assertRaisesRegex(Unsupported, "exact integer semantics"):
            decompile_source(image)

    def test_all_three_if_paths(self):
        image = """DIM 1
INPUT 0
100 1
IF 2
100 3
10 4
20 5
30 6
OUTPUT 10
101 11
OUTPUT 20
102 21
OUTPUT 30
103 31
-1 101
0 102
1 103
"""
        for value in (-3, 0, 3):
            with self.subTest(value=value):
                self.assert_roundtrip(image, (value,))

    def test_routing_loop_is_preserved(self):
        image = "DIM 1\nIF 0\n20 1\n"
        source = decompile_source(image)
        self.assertRegex(source, r"LABEL (L\d+)\nGOTO \1")

    def test_state_limit(self):
        image = "DIM 1\nOUTPUT 0\n10 1\n"
        with self.assertRaisesRegex(Unsupported, "limit"):
            decompile_source(image, max_states=1)


if __name__ == "__main__":
    unittest.main()
