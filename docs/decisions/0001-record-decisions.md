# 0001. Record every project decision as a numbered decision record

- **Status:** Accepted
- **Date:** 2026-12-19
- **Decided by:** Vasu D G

## Context

LACMS is built for a client (KRIDE) whose formal requirements are still
arriving. Specs and choices will change across the project lifecycle, and the
client, the developer and future maintainers need to see what was decided,
when, by whom and why.

## Decision

Each decision gets its own Markdown file in `docs/decisions/`, numbered in
order (`NNNN-short-title.md`), using [the template](0000-template.md).

- A decision record is never rewritten after it is accepted. A change of mind
  is a **new** record that marks the old one *Superseded*.
- Requirement changes from the client are recorded the same way and linked
  from `docs/requirements/`.
- Questions waiting on the client live in
  [`docs/requirements/open-questions.md`](../requirements/open-questions.md);
  when one is answered, its answer becomes a decision record.

## Consequences

- The repository is the single history of specs and decisions; nothing lives
  only in chat or email.
- Every pull request that changes a decision must add or supersede a record.

## Alternatives considered

- Wiki or shared drive: drifts away from the code and is not reviewed in PRs.
