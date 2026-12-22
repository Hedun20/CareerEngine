# Agent control plane

Telegram is the candidate-facing control interface. Notify on substantive replies, interviews, offers, assignments and decisions requiring candidate input. Include original message, application dossier, exact submitted materials, recommended next action and deadline if known.

Use official APIs where authorized; otherwise use browser automation (e.g. Playwright) only where permitted. Browser sessions remain private. Google sign-in and password manager are user-controlled; never extract passwords. Escalate MFA, CAPTCHA, consent and unsupported operations. Do not bypass restrictions.

Approval requests must carry a unique action ID, exact proposed action, destination and expiration. Verify Telegram sender against configured candidate identity. Reject replayed or expired approvals. Record execution separately from approval; only report submission after confirmation evidence. No automatic acceptance of employment offers or completion of candidate assessments.

Cloud public discovery runs independently of the laptop. Local browser execution pauses while laptop is offline; a future dedicated host may run permitted tasks continuously. Telegram integration, browser adapters and persistent task execution require implementation and verification.
