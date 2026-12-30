import unittest
from pathlib import Path

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    suite = unittest.TestSuite()
    for folder in ("interpreter/tests", "compiler/tests", "decompiler/tests", "tests"):
        suite.addTests(unittest.TestLoader().discover(str(root / folder)))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
