# Baseline tests

Run `python run_tests.py` from the repository root. Uses Python standard-library unittest only. Tests exercise DIM 1.5, DIMpl 1.3, the interpreter, Mode 1 compiler and all five DIMpl examples. Modes 2–4 and decompiler are explicitly skipped until implemented. Tests compile into temporary files and never overwrite published examples. No GitHub Actions workflow is configured. Running tests does not release or increment versions.
