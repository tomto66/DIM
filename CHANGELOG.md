# Changelog

Only explicitly approved releases receive dated release entries. Development commits do not increment release numbers.

## Unreleased

- Added initial implementations of compiler modes 2–4 and extended example tests to all four modes. Python execution and generated example publication remain pending.

- Added initial compiler Mode 1 implementation; Modes 2–4 and regression validation remain pending.

### Compiler 1.3.26 — development scope

The baseline compiler deliberately excludes:

- Sophisticated memory layout optimisation.
- Randomised code generation.
- Aggressive entanglement strategies.
- Artificial obfuscation.
- Optimisation specifically targeting resistance to decompilation.

Modes 3 and 4 will use simple entanglement strategies. Correctness, deterministic output and computational equivalence across all four modes take precedence. These are deliberate scope decisions, not implemented features.

- Moved the development interpreter to `interpreter/dim.py`; established dedicated tool directory paths.

### Repository
- Established version metadata, GPLv3 licensing documentation and source/output header conventions.
- Separated official release versions from development targets.

### Planned tool baselines
- Interpreter 1.5.26 (DIM 1.5).
- Compiler 1.3.26 (DIMpl 1.3, targeting DIM 1.5).
- Decompiler 1.0.26 (DIM 1.5 and DIMpl 1.3).

Implementation and regression testing remain pending. No official tool release has been established in this repository. Historical changes and releases will be recorded when verified; no historical release dates are inferred.
