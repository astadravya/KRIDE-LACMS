# 0006. Use only synthetic data in the repository and the cloud demo

- **Status:** Accepted
- **Date:** 2026-12-19
- **Decided by:** Vasu D G

## Context

The client workbooks (C1, C2, C4 valuers' data sheets and the BSTP LAQ
workflow workbook) contain landowner and tenant names, phone numbers,
compensation amounts and stakeholder contacts. This is personal data that must
not be exposed in a code repository or an internet-facing demo.

## Decision

- No real client workbook, document or extract is ever committed.
  `.gitignore` excludes spreadsheet, office, PDF, CSV and dump files, and the
  `scripts/check_no_client_data.py` guard fails CI and the pre-commit hook if
  one is added anyway (for example with `git add -f`).
- Demo and test data are **synthetic**: generated names, numbers and amounts
  that copy the *shape* of the real sheets (column layouts, ID prefixes,
  duplicates, formula errors, mixed terminology) but none of the content.
- Synthetic fixture files may live only under `tests/fixtures/synthetic/`.
- Real data is loaded only on KRIDE-approved infrastructure, through the
  audited import pipeline (v1.1 §11).

## Consequences

- Import code is developed against synthetic look-alike workbooks; mapping
  must be re-validated against the exact client file version before any real
  load (v1.1 §6).
- If real data is ever committed by mistake, removing it from history requires
  a history rewrite and credential review; treat it as an incident.

## Alternatives considered

- Masked copies of real data: masking spreadsheets with free-text owner and
  remarks cells is error-prone.
