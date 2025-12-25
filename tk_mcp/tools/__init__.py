from typing import Any, List

from tk_mcp.tools.docker_tools.docker_bash_tool import DockerBashTool
from tk_mcp.tools.docker_tools.tk_docker_client import TKDockerClient
from tk_mcp.tools.mcp_tool_base import McpToolBase

TK_MCP_TOOLS: List[McpToolBase[Any]] = [
    DockerBashTool(TKDockerClient()),
]
