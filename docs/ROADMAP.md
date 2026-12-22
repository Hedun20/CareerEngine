# Roadmap

## P0 — Evidence
- [ ] Import application history from authorized mailbox export into local storage.
- [ ] Classify outcomes: submitted, acknowledged, rejected, interview, offer, unknown.
- [ ] Record explicit rejection reason separately from inferred hypotheses.
- [ ] Audit resume text extraction and evidence against target roles.

## P1 — Working pipeline
- [ ] Define job and application schemas.
- [ ] Implement deduplication and configurable eligibility filters.
- [ ] Generate application drafts with factual evidence.
- [ ] Record confirmed submissions and outcomes.
- [ ] Produce conversion report by role, source and resume version.

## P2 — Automation
- [ ] Add permitted job-source adapters and scheduled discovery.
- [ ] Add browser-assisted submission where permitted.
- [ ] Add cloud execution with explicit cost limits and secret management.
- [ ] Add dashboard only after the pipeline works.

Acceptance: synthetic end-to-end fixture, repeatable import without duplicates, no private data in Git, and reproducible metrics.
