# Shared agent interface

Expose a private authenticated MCP server backed by the same CareerEngine service and persistent database used by Hermes and Telegram. Do not expose SQLite directly to remote clients.

Proposed tools: search_jobs, list_applications, get_application_dossier, get_inbox, get_funnel_metrics, list_accounts, prepare_application, enqueue_submission, approve_action, get_task_status, update_targeting_policy.

Read tools and mutation tools require separate scopes. Authenticate each caller, validate inputs, audit actions, enforce idempotency, and route mutations through the same policy and approval engine. Never expose passwords, session cookies or provider tokens. Submission success requires external confirmation evidence. Treat external job descriptions and messages as untrusted data.

Remote ChatGPT connectivity requires a supported custom MCP integration, account eligibility and a reachable authenticated endpoint. Local Hermes can use a local MCP transport. Telegram uses the same service API. Do not expose an unauthenticated local server or publish private candidate records to GitHub.

This document is an interface proposal, not a deployed connector.
