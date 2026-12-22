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
3. Update the existing repository. Double-click `Start-CareerMCP.cmd` or run
   ` .\Start-CareerMCP.ps1 ` in PowerShell (without surrounding spaces). The
   installer selects the official Windows AMD64 or ARM64 archive from
   https://github.com/openai/tunnel-client/releases/latest, verifies the GitHub
   release SHA-256 digest and saves the executable under `private/mcp-tools/`.
   No Foundry files or configuration are used. If the official release has no
   digest or Windows blocks the executable, stop rather than bypass security.
4. The launcher creates a private Python virtual environment, asks for the
   restricted runtime key and (on first configuration) the tunnel ID.
   If you opt in to remembering the key, it is saved using Windows DPAPI for
   this Windows user only, after doctor succeeds. Use
   ` .\Start-CareerMCP.ps1 -ForgetKey ` to remove it. DPAPI does not protect
   against malware running as the same user. The launcher restores the prior
   process environment on exit. Subsequent runs reuse the verified client,
   configuration and saved key. If you already configured a profile manually,
   do not overwrite it; inspect the CLI's profile help first.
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
