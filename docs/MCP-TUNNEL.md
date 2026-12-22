# CareerEngine private MCP connection

The server runs over stdio on your computer. It exposes nine read-only tools:
status, lists and exact lookups of tasks, job listings, application dossiers and
drafts. It never submits, approves, sends mail, reads arbitrary files or opens
a public port. Tool results may include private CVs and messages when requested;
only use the plugin in your own trusted account.

## Windows connection

1. Open https://platform.openai.com/settings/organization/tunnels and create
   a tunnel associated with your intended ChatGPT workspace. Save its ID.
   Creating a tunnel requires Tunnels Read + Manage.
2. In https://platform.openai.com/settings/organization/api-keys create a
   restricted runtime key with Tunnels Read + Use only. Do not use an admin key.
   Never post the key in chat or commit it. The launcher prompts locally.
3. Download the Windows amd64 full client from the official release page:
   https://github.com/openai/tunnel-client/releases/latest . Extract
   `tunnel-client.exe` into `private/` in this repository. Do not bypass
   Windows security controls if your system blocks the executable.
4. Update the existing repository. In PowerShell, run
   ` .\Start-CareerMCP.ps1 -Configure ` (without surrounding spaces) the first
   time. It creates a private virtual environment as needed and configures a
   dedicated tunnel profile. Later run ` .\Start-CareerMCP.ps1 ` instead.
   The runtime key is passed in the process environment and cleared upon normal
   exit; no key is intentionally written by the launcher.
5. Keep the process running after doctor succeeds. Open the reported local
   admin UI if needed to verify readiness. In https://chatgpt.com/plugins add a
   custom MCP server, choose Tunnel, select that tunnel, and create a private
   plugin. No separate app OAuth is implemented; rely on the private tunnel's
   workspace access controls, not on a public anonymous endpoint.
6. In a new conversation select the CareerEngine plugin and ask it to call
   `get_career_status`. Verify the response before relying on any other calls.

If permissions or account access prevent connecting, stop. Do not open a public
port or use paid inference as a workaround. No model API calls are made by this
launcher; verify any platform charges/requirements before enabling paid features.

Official docs: https://developers.openai.com/api/docs/guides/secure-mcp-tunnels
