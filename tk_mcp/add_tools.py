from typing import Any

from mcp import Tool
from mcp.server import Server
from mcp.types import (
    TextContent,
)
from pydantic import BaseModel

from tk_mcp.tools.mcp_tool_base import McpToolBase


def add_tools(server: Server[Any, Any], mcp_tools: list[McpToolBase[BaseModel]]):

    @server.list_tools()
    async def list_tools() -> list[Tool]: # type: ignore
        return  list(map(lambda x: Tool(
            name = x.name,
            description= x.description,
            inputSchema= x.input_schema.model_json_schema()
        ), mcp_tools))

    @server.call_tool()
    async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]: # type: ignore
        use_tool = next((x for x in mcp_tools if x.name  == name), None)
        if use_tool is None:
            raise ValueError(f"Unknown tool: {name}")

        request = use_tool.input_schema.model_validate(arguments)
        return await use_tool.handler(request)