import unittest

class FutureTests(unittest.TestCase):
    @unittest.skip("Compiler mode 2 not implemented")
    def test_mode2(self): pass
    @unittest.skip("Compiler mode 3 not implemented")
    def test_mode3(self): pass
    @unittest.skip("Compiler mode 4 not implemented")
    def test_mode4(self): pass
    @unittest.skip("Decompiler not implemented")
    def test_roundtrip(self): pass
