import json
import math
import unittest
from test_support import ROOT, execute, source_run
from interpreter.dim import Machine

class ExampleTests(unittest.TestCase):
    def check_cases(self, folder, extension):
        sources = sorted(folder.glob("*."+extension))
        self.assertTrue(sources)
        for source in sources:
            data = json.loads(source.with_suffix(".tests.json").read_text(encoding="utf-8"))
            for case in data["cases"]:
              for mode in (range(1,5) if extension == "dimpl" else (1,)):
                with self.subTest(source=source.name, inputs=case["inputs"], mode=mode):
                    actual = (source_run(source.read_text(encoding="utf-8"), case["inputs"], mode)
                              if extension == "dimpl" else execute(Machine.load(source), case["inputs"]))
                    expected = case["expected"]
                    self.assertEqual(len(actual), len(expected))
                    for a,b in zip(actual,expected):
                        self.assertTrue(math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-12),(a,b))
    def test_dimpl(self):
        self.check_cases(ROOT/"examples/dimpl","dimpl")
    def test_handwritten(self):
        self.check_cases(ROOT/"examples/dim/handwritten","dim")
