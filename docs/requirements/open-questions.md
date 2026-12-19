# Open questions for KRIDE

Answers block the final schema freeze (v1.1 §13). When a question is
answered, record the answer as a decision record in `docs/decisions/`, link
it here and set the status to **Answered**.

| # | Question | Source | Blocks | Status |
|---|---|---|---|---|
| Q1 | Are C1/C2/C4 property identifiers globally unique? What is the canonical internal Property ID, and how are the `C1` and `CI` prefixes treated? (C1 main sheet: 127 `C1…` and 47 `CI…` IDs.) | §13.1 | Property master, imports | Open |
| Q2 | Are repeated IDs duplicates, revised entries, split parcels, or multiple valuation/compensation records? (C1: 5, C2: 26, C4 main: 43 repeated IDs.) | §13.2, §1.1 | Property master, imports | Open |
| Q3 | Should owner and tenant details be separate verified party records, and how are ownership shares evidenced? | §13.3 | Party register | Open |
| Q4 | What exactly do BV, ACS, RCC, OM, C&R and R&R mean, and how is each treated? | §13.4 | Valuation, entitlements | Open |
| Q5 | Are all area fields required, and what are their units and measurement basis? | §13.5 | Property areas | Open |
| Q6 | What is the approval hierarchy and delegation of powers for technical proposal, valuation, committee, DPP, MD, financial demand and fund release? | §13.6 | Approvals, finance | Open |
| Q7 | Will KIADB users enter demand, receipt, payment and court-deposit details directly, or will KRIDE enter them from KIADB submissions? | §13.7 | Access control, finance | Open |
| Q8 | What is the accounting basis for land, building, tree, R&R, additional entitlements, court deposits and other components? | §13.8 | Awards, finance | Open |
| Q9 | Is SAP Finance integration needed later, and which system is authoritative for financial postings? | §13.9 | Finance, integrations | Open |
| Q10 | What are the document retention, personal-data access, hosting, backup and DR requirements? | §13.10 | Deployment, security | Open |
| Q11 | Can a property carry another corridor's ID prefix? The C2 master sheet has 10 `C4…` property IDs and the C4 main sheet has 1 `C2…` ID. Are these cross-corridor properties, data-entry errors, or transfers? | Workbook review, 2026-12-19 | Property master, imports | Open |
| Q12 | Confirm the initial roles (admin, management, land, finance, KIADB, auditor) and the login policy: 12-character minimum password, lock for 15 minutes after 5 wrong passwords, logout after 30 minutes idle or 8 hours. | Step 2, [decision 0011](../decisions/0011-login-sessions-and-csrf.md) | Access control | Open |
