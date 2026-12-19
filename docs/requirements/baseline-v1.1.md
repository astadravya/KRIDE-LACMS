# Requirement baseline v1.1

Source: *KRIDE LACMS Revised Requirements & Solution Blueprint, Version 1.1*
(see [source register](source-documents.md)). Status in the source:
"Proposed solution baseline; business rules and delegations require KRIDE
validation." Adopted by [decision 0002](../decisions/0002-requirement-baseline-v1-1.md).

Cite sections as **§n.n** in code comments, tests and pull requests.

## Purpose (§ Executive recommendation)

A **property-centred** land acquisition and compensation platform for KRIDE
and KIADB. The individual property is the primary record. Ownership,
valuation components, awards, demands, fund releases, beneficiary
disbursements, court deposits, R&R entitlements, possession and handover are
**linked but separate** records. Corridor workbooks (C1, C2, C4) are migrated
through configurable mappings into one common model; no single wide table.

## Objectives (§2)

1. A verified, unique master register of every property.
2. Multiple owners, tenants and beneficiaries per property, with shares.
3. Grouping by corridor, package, section, priority, village, notification.
4. Statutory workflow tracking, including parallel and conditional steps.
5. Land, building, tree, R&R and additional-entitlement valuation kept separate.
6. Approvals, KIADB demands, KRIDE sanctions/releases, disbursements, court deposits.
7. Possession, extent handed over, C&R/R&R completion, final handover.
8. Dashboards, search, financial reconciliation and audit history.

## Functional modules (§3)

| § | Module | Planned package |
|---|---|---|
| 3.1 | Login, users and access control (maker-checker, KIADB scoped) | `lacms.accounts` |
| 3.2 | Organisation and master data | `lacms.masters` |
| 3.3 | Property master | `lacms.properties` |
| 3.4 | Owner, tenant and beneficiary register | `lacms.parties` |
| 3.5 | Property grouping and package register | `lacms.grouping` |
| 3.6 | Acquisition workflow (29 activities, A/B/C streams) | `lacms.workflow` |
| 3.7 | Survey and document management | `lacms.documents` |
| 3.8 | Valuation management | `lacms.valuation` |
| 3.9 | Compensation and award management | `lacms.awards` |
| 3.10 | Approval management | `lacms.approvals` |
| 3.11 | KIADB financial demand | `lacms.finance.demands` |
| 3.12 | KRIDE fund release | `lacms.finance.releases` |
| 3.13 | KIADB disbursement and court deposit | `lacms.finance.disbursements` |
| 3.14 | R&R / C&R and additional entitlements | `lacms.entitlements` |
| 3.15 | Possession and handover | `lacms.handover` |
| 3.16 | Search, dashboard and reports | `lacms.reports` |
| 3.17 | Audit and reconciliation | `lacms.audit` |

Data migration (§11) is a cross-cutting module: `lacms.imports`.

## Business rules to enforce in code and tests

- Internal Property ID is immutable; all source IDs and aliases are kept (§5).
- Repeated source IDs are **never** silently merged or deleted (§1.1, §11).
- Original source text is preserved alongside any mapped controlled value (§1.1).
- Each area measure is a separate typed value with unit, source and date (§5).
- Multiline owner text is not treated as a verified party list (§1.1, §5).
- Group membership changes are historised; one active assignment per purpose (§3.5).
- No release beyond the approved sanction without a revised approval (§3.12, §10).
- No disbursement beyond the approved payable amount (§10).
- Court deposits are a separate transaction type, never an owner payment (§3.13, §4.1).
- R&R/C&R payments are separate from land/building/tree compensation (§4.1).
- Financial corrections are reversals/adjustments, never deletions (§10).
- Maker-checker for valuation, demand, release, disbursement correction, group change (§10).
- Append-only audit of create/update/submit/approve/reject/return/reverse/import (§3.17, §10).
- Personal, contact and bank data encrypted and role-restricted (§3.4, §10).

## Finance chain (§7.3)

KIADB demand (header + property/component lines) → KRIDE Land verification →
KRIDE Finance verification → competent-authority approval/sanction →
KRIDE release(s) with UTR → KIADB receipt and allocation → beneficiary
disbursement **or** court deposit → reconciliation of demand, sanction,
release, receipt, payment, deposit and balance.

## Data model (§4)

Normalised relational model; the table groups listed in §4 (identity,
geography, property & parties, documents, workflow, valuation, approvals &
award, demand, fund movement, R&R, possession, control & migration) are the
starting point. Detailed fields are finalised during schema design, after the
[open questions](open-questions.md) that block schema freeze are answered.

## Out of scope for v1 (§9)

Microservices, separate workflow engine, Redis, React/SPA, GIS platform, SAP
Finance integration, e-signature, mobile field capture.

## MVP slice (§12)

v1.1 proposes a seven-day demonstrable vertical slice: foundation and login;
property and party master; grouping; workflow and approvals; valuation and
compensation; demand, release, disbursement; reports, migration pilot, demo.
It is a demo slice, not a production-ready, fully migrated system.
