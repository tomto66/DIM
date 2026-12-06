# Local baseline tests

Run `python run_tests.py` from the repository root. Standard-library unittest only.

- Interpreter unit tests: ../interpreter/tests/test_dim.py
- Compiler unit tests: ../compiler/tests/test_dimc.py
- Example runner: test_examples.py
- Test data: adjacent .tests.json files in ../examples/dimpl/ and ../examples/dim/handwritten/
- Future functionality: test_future.py (explicit skips for modes 2–4 and decompiler)

Each JSON file contains a cases array with inputs and expected numerical outputs. Example tests compile Mode 1 into temporary files; published examples are not overwritten. Floating-point comparisons use relative tolerance 1e-10 and absolute tolerance 1e-12. No GitHub Actions workflow is configured. Running tests does not release or increment versions. Full execution remains pending.
