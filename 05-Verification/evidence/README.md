# Verification Evidence

Evidence files for the test matrix live in this directory. The test matrix
records the test ID, the campus, the expected result, the actual result, the
status, and the evidence file name.

## Naming

`EV-<test>-<nn>.<ext>`

- `<test>` is a canonical test ID, for example `L2-001`, `XC-001`, or `FLT-01`.
- `<nn>` is a two-digit sequence that starts at `01`.
- `<ext>` is a lowercase file extension: `png`, `txt`, `pdf`, or `log`.

The first evidence file for `XC-001` is `EV-XC-001-01.png`. A second file for
the same test is `EV-XC-001-02.png`.

## Status rule

A test is `Verified` only when its evidence file exists and the actual result
matches the expected result recorded in the matrix. `Not Run` means no evidence
exists yet. `Limitation` requires a recorded reason and is not a substitute for
a failed test.

Evidence is append-only after review. Do not rename or overwrite a reviewed
file; add the next sequence number instead.
