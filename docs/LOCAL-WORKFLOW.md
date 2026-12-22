# Local workflow

Use Python 3.12. Store all real records in ignored private/ or data/ directories outside version control.

1. Export authorized mailbox messages as a JSON array with id, subject, body or snippet, and timestamp. The export itself is not yet automated.
2. Run `python mail_import.py private/messages.json > private/triage.json`.
3. Review suggested classifications against full messages. Link each message to a stable application ID; do not merge separate roles merely because the employer matches.
4. Save confirmed application records using schemas/application.schema.json.
5. Run `python application_history.py private/applications.json`.
6. Run `python career_engine.py private/jobs.json private/policy.json` for eligibility screening.
7. Run `python -m unittest discover -s tests -v`.

Triage suggestions are not verified facts. Never publish mailbox exports, candidate records or personal reports. No automatic application submission is implemented.
