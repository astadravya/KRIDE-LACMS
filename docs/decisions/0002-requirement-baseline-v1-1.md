# 0002. Build the demo from the v1.1 requirements document

- **Status:** Accepted
- **Date:** 2026-12-19
- **Decided by:** Vasu D G

## Context

KRIDE has not yet issued formal requirements. The team has
*KRIDE LACMS Revised Requirements & Solution Blueprint v1.1* (Word) and the
*Graphical Solution Blueprint* (PowerPoint), written from KRIDE's BSTP LAQ
workflow workbook and the C1, C2 and C4 valuers' data sheets.

## Decision

Version 1.1 is the requirement baseline for the demo. Its summary, module list
and section references are kept in
[`docs/requirements/baseline-v1.1.md`](../requirements/baseline-v1.1.md).
The original documents stay outside the repository (they are client
documents); their file names and SHA-256 checksums are recorded so the exact
version can be identified.

## Consequences

- Code, tests and PRs reference v1.1 section numbers (for example "§3.12").
- When formal requirements arrive, the differences are recorded as a new
  decision record and the baseline document is versioned, not overwritten.
- Items listed in §13 of v1.1 block the final schema freeze; see the open
  questions file.

## Alternatives considered

- Wait for formal requirements: delays the demo with no benefit, since v1.1 is
  already derived from the client's own workbooks.
