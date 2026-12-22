# Telegram worker deployment

Requires a Linux host with Docker Compose, outbound HTTPS and persistent storage.
No inbound port is required for Telegram long polling.

Clone the repository on the deployment host. Create a private .env file (chmod 600) with CAREERENGINE_TELEGRAM_TOKEN and CAREERENGINE_TELEGRAM_OWNER. Never commit it.
Stop the local polling worker before starting the cloud worker.
Run docker compose up -d --build and docker compose logs --tail 50 telegram.
The named volume career_data persists SQLite across container restarts.
Do not run docker compose down -v unless intentionally deleting the database.
Back up SQLite using its backup API, and protect backups as private data.
The worker currently handles approval callbacks only. Gmail, MCP and application execution are not deployed by this configuration.
