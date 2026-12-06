# Local baseline tests

Run `python run_tests.py` from the repository root. Standard-library unittest only.

- [Interpreter unit tests](../interpreter/tests/test_dim.py).
- [Compiler unit tests](../compiler/tests/test_dimc.py), including actual Arrow changes, spatial sharing, entry rewriting and dimension reuse.
- [DIM conformance tests](../interpreter/tests/test_dim_conformance.py) and [DIMpl conformance tests](../compiler/tests/test_dimc_conformance.py): boundary numerics (exact binary64 checks), unusual control flow, self-modifying instructions and interpreter error recovery. See [conformance report](CONFORMANCE.md).
- [Example tests](test_examples.py): compile and execute all four modes, independently execute the published DIM images, and test the handwritten programs. Published images must also match fresh compiler output byte for byte.
- Test data: adjacent .tests.json files in [examples/dimpl](../examples/dimpl/) and [examples/dim/handwritten](../examples/dim/handwritten/).
- [Future functionality](test_future.py): the decompiler remains explicitly skipped.

Each JSON file contains cases with inputs and expected numerical outputs. Fresh compilation tests use temporary files; the regression suite does not overwrite published examples. Each independent run loads a fresh memory image. Floating-point comparisons use relative tolerance 1e-10 and absolute tolerance 1e-12. The execution limit is 2,000,000 instructions per case.

## Generate and measure

Run `python generate_examples.py` to regenerate the 16 compiler outputs and independently execute their stored DIM files. It also executes both handwritten examples and writes [results.csv](results.csv). It exits nonzero if any case fails.

The CSV records actual outputs and instruction counts (including STOP), dimensions, initial populated cells (explicit entries, including float zeros), distinct Arrows, compiler and interpreter development versions and SHA-256 file hashes. Spatial and allocated temporal cell counts are compile-time layout measurements; entry_rewritten separately reports whether execution changed the entry cell on that run.

## Recorded development baseline

- DIM 1.5, DIMpl 1.3; compiler 1.3.26 and interpreter 1.5.26 (development).
- 16 DIMpl cases per mode, 64 compiled-file executions plus two handwritten executions: **66/66 passed** in the retained generation report. These are the unchanged measured rows from the pre-release conformance run; the four compiled constant-output rows were removed with their example files.
- Full regression suite: **39 passed, one decompiler skip**, 40 test methods in total, exit code 0. The recorded pre-cleanup suite exercised 68 freshly compiled and 68 published-file cases separately, plus two handwritten cases and the unit tests. The current corpus contains 64 cases in each compiler example category; no new run is claimed for this housekeeping change. See [test-run.txt](test-run.txt).
- No GitHub Actions workflow is configured. Running tests does not release or increment versions.

Passing these cases establishes a development regression baseline, not a proof of equivalence for all possible DIMpl programs or inputs.
