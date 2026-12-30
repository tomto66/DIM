# DIM

A multidimensional esoteric programming language.

DIM is the machine language; DIMpl is a programming language compiled into DIM.

The official language specifications and documentation are available at [the DIM website](https://dimlanguage.wordpress.com).

## Versions

The machine-readable version metadata is maintained in [versions.json](versions.json).

| Component | Released version | Development / next target |
| --- | --- | --- |
| DIM language | 1.5 | — |
| DIMpl language | 1.3 | — |
| DIM interpreter (interpreter/dim.py) | 1.5.26 | 1.5.27 (next target) |
| DIMpl compiler (compiler/dimc.py) | 1.3.26 | 1.3.27 (next target) |
| DIM decompiler (decompiler/dimd.py) | 1.0.26 | 1.0.27 (next target) |

Interpreter 1.5.26 and compiler 1.3.26 were approved for release on 6 December 2026. See the [release notes](releases/2026-12-06.md), the [frozen release branch](https://github.com/tomto66/DIM/tree/release/2026-12-06) and [specification-conformance report](tests/CONFORMANCE.md). Decompiler 1.0.26 was approved for release on 30 December 2026. See its [release notes](releases/decompiler-1.0.26.md) and [frozen release branch](https://github.com/tomto66/DIM/tree/release/decompiler-1.0.26).

### Versioning rules

- DIM and DIMpl have independent language versions.
- The first two components of the interpreter version follow the DIM version it implements.
- The first two components of the compiler version follow the DIMpl version it implements.
- The decompiler's version prefix is maintained independently.
- The third component of each tool version is an independently incrementing revision number, initially 26. It has no calendar-year meaning.
- Version numbers are release numbers, not build numbers. Keep the development version unchanged across development commits and tests.
- Maintain separate last_released_version and development_version fields for each tool. A null last_released_version means no official release has been established in this repository; it does not deny historical releases. A null development_version means no new development revision is active; next_development_version records the reserved next target. Released tools keep their released version until new development begins.
- Only Tom Tollenaere's explicit approval authorizes an official release or advancement of release numbers. On approval, freeze the release snapshot, record its date and version, and establish the next development version as authorized. Do not reset revisions when language versions change.
- Maintain [CHANGELOG.md](CHANGELOG.md) with pending changes under Unreleased; move them into dated release entries only upon explicit release approval.
- Mark development tool output as unreleased, including generated file metadata and --version, so it cannot be confused with an official release.
- A tool-only change does not require a language version change.
- Record supported language versions explicitly in versions.json, including the compiler's target DIM version and the decompiler's supported DIM and DIMpl versions.
- Keep embedded tool metadata and versions.json synchronized. Tools must remain independently downloadable and executable without versions.json at runtime.

For example, an interpreter may progress from 1.5.26 to 1.5.27 and then to 1.6.28 when implementing DIM 1.6.

## Source code headers

All Python tools must identify their copyright, licence, official website, tool version and supported language versions.

The interpreter and compiler retain the copyright notice (C) 2010 Tom Tollenaere. The decompiler retains (C) 2021 Tom Tollenaere. All three are licensed under GNU GPL version 3. Obsolete AT references are omitted.

## Generated files and tool output

Compiler-generated DIM files must include REM metadata identifying the compiler and its version, DIMpl source version, DIM target version, compilation mode, source filename and official website.

Decompiler-generated files must include REM metadata identifying the decompiler and its version, DIM source version, DIMpl target version, source filename and official website.

REM metadata is informational only. Tools must ignore it when processing programs; they must not use it to enforce compatibility, reject programs or issue compatibility warnings.

The interpreter must provide its own version and supported DIM version through --version. Version diagnostics must not contaminate the numerical output of an executing DIM program. Interactive prompts, STOP reports and errors are written to standard error; numerical output is written to standard output.

## Tools and examples

- [interpreter/dim.py](interpreter/dim.py): reference DIM interpreter, released version 1.5.26.
- [compiler/dimc.py](compiler/dimc.py): DIMpl-to-DIM compiler, released version 1.3.26, with [four compilation modes](compiler/README.md).
- [decompiler/dimd.py](decompiler/dimd.py): DIM-to-DIMpl decompiler, released version 1.0.26. See [usage and limitations](decompiler/README.md).
- [examples/](examples/README.md): four DIMpl programs, 16 actual compiler-generated DIM files and two handwritten DIM programs.
- [tests/](tests/README.md): local regression tests and [measured example results](tests/results.csv).
- self-interpreter/: planned experimental DIM-in-DIM implementations.

From the repository root, run `python run_tests.py` to validate the current baseline. Run `python generate_examples.py` to regenerate the published examples and measured results. Reload a DIM file before each independent run, especially in Mode 4.

## Licence

The software is licensed under the GNU General Public License, version 3 (GPL-3.0-only). See [LICENSE](LICENSE) for the full licence text.
