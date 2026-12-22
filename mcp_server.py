"""Local stdio MCP server. Requires optional mcp dependency."""
import os
from pathlib import Path
from mcp.server.fastmcp import FastMCP
from employer_memory import EmployerMemory

server = FastMCP("CareerEngine")

@server.tool()
def get_application_dossier(application_id: str) -> dict:
    """Retrieve an existing private application dossier by exact ID."""
    path = Path(os.environ["CAREERENGINE_DB"]).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError("CareerEngine database is not configured")
    memory = EmployerMemory(path)
    try:
        return memory.briefing(application_id)
    finally:
        memory.close()

@server.tool()
def get_task_status(task_id: str) -> dict:
    """Read the status of an existing task."""
    from task_queue import TaskQueue
    path = Path(os.environ["CAREERENGINE_DB"]).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError("CareerEngine database is not configured")
    queue = TaskQueue(path)
    try:
        return queue.status(task_id)
    finally:
        queue.close()

if __name__ == "__main__":
    server.run(transport="stdio")
