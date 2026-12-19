# Source document register

The client's documents are **not** stored in this repository (see
[decision 0006](../decisions/0006-synthetic-demo-data-only.md)). This register
identifies the exact versions the baseline was built from. Keep the files in
the project's private document store.

| Document | Kind | Received | SHA-256 | Holds personal data? |
|---|---|---|---|---|
| KRIDE_LACMS_Revised_Requirements_Solution_v1.1.docx | Requirements & solution blueprint | 2026-12-19 | `2f49397703e2e3a2b0a92d9d8574730dc0f9cee39d122b7c0a44bddfe0a47037` | No |
| KRIDE_LACMS_Graphical_Solution_Blueprint.pptx | Graphical blueprint | 2026-12-19 | `a7dce0d82fcbf492c84068ff0a005d429f5483089aba9ec93984cff637d4635d` | No |
| BSTP LAQ Workflow database v3 dt 01.12.2026.xlsx | 29-step workflow per work/package | 2026-12-19 | not recorded | Yes (stakeholder contacts) |
| C1 Valuers Data Sheet (2).xlsx | Corridor C1 property register | 2026-12-19 | not recorded | Yes (owners, phones) |
| C2 Valuers Data Sheet 2.xlsx | Corridor C2 property register | 2026-12-19 | not recorded | Yes (owners, phones) |
| C4 Valuers Data Sheet (11).xlsx | Corridor C4 property register | 2026-12-19 | not recorded | Yes (owners, phones) |

Checksums of the workbooks will be recorded by the import pipeline's
`import_batches` table (v1.1 §11) when they are loaded on approved
infrastructure.
