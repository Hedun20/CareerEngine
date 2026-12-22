# Local desktop mode (Windows)

## Start

In the existing repository, update with `git pull --ff-only`, then double click
`Start-CareerEngine.cmd`. Standard Python for Windows with Tkinter is required;
no Docker, local language model, API subscription, or exposed server port is needed.

Stop any old `run_telegram.py` process first. Enter the existing bot token and
owner chat ID once in the masked local form. If both Telegram environment
variables are already set in the launching shell, the app uses those instead.
With "remember" enabled, the token is encrypted using Windows current-user DPAPI
and saved to `private/telegram.credentials.json` (ignored by Git). The owner ID
is stored locally in the same file. The file is not portable to another Windows
account. DPAPI does not protect against malware running as the same Windows user.
Unchecking remember and starting the worker removes the saved file. To reset
credentials also delete that file while the app is closed; never post the token
in chat or commit it.

The window starts the bot automatically when credentials are available, reports
when the first successful Telegram poll finishes, and stops its child process
when closed. Allow up to 40 seconds for the initial network poll. A per-database
OS lock prevents two updated local workers using the same database. Do not run
a cloud polling worker for the same bot at the same time. Telegram confirmations
are saved to the existing `private/career.db`; they do not themselves submit
anything to employers.

## Discovery

"Найти вакансии" fetches configured public boards and saves
`private/public-jobs.json`. "Подготовить черновики" also uses these files:
- `private/career_profile.json`
- `private/career_policy.json`
- `private/application_history.json`

Use the current private profile and policy, and a real normalized application
history (an empty JSON array is appropriate only if no history has been imported).
Results go to `private/application-drafts.json`. Missing inputs prevent draft
creation. Review statuses still require human review. No application is sent.
Keep this private directory out of version control and back it up securely.

All desktop work uses normal CPU and network requests; running a heavy model or
browser is not required for these functions. Actual memory use depends on the
size of job descriptions; use Windows Task Manager to measure it.

## Zero-cost hybrid plan

Public job discovery already has a scheduled GitHub Actions workflow using the
standard Linux runner. It generates short-lived public-only artifacts, not a
continuous bot or a private database. The schedule can be delayed; check Actions
for source errors. Private data must not be uploaded to the public repository,
logs or artifacts. Local discovery is currently a separate run, not an automatic
import of the cloud artifact.

An optional next stage is a private Gmail notification script or an authorized
scheduled mail checker with deduplication. No paid cloud instance is necessary
for the current desktop + public discovery setup. When Windows is off, the local
Telegram polling, private draft generation and browser actions stop. Do not keep
a GitHub Actions runner alive as a permanent server.
