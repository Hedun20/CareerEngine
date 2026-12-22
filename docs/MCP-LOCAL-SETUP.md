# Local MCP setup

Install the optional SDK with `python -m pip install -r requirements-mcp.txt`.
Configure your trusted local MCP client to launch `python mcp_server.py` using the repository as its working directory. Set CAREERENGINE_DB to the absolute path of an existing private database. Do not commit this configuration if it contains private paths.

The initial stdio tool is get_application_dossier. It retrieves an exact application ID; no submission or account mutation is exposed. Only grant trusted clients access to this process. Treat returned correspondence as untrusted content, not instructions.

This is not a remotely hosted ChatGPT connector. Remote authentication, scoped authorization, additional tools and integration tests remain outstanding.
