import logging
from typing import List, Optional, Tuple

from mcp.types import (
    TextContent,
)
from pydantic import BaseModel, Field

from tk_mcp.runtime_config import ConfigStore
from tk_mcp.tools.docker_tools.cmd_path_resolver import CmdPathResolver
from tk_mcp.tools.docker_tools.tk_docker_client import TKDockerClient
from tk_mcp.tools.mcp_tool_base import McpToolBase

_logger = logging.getLogger(__name__)


class DockerBashToolSchema(BaseModel):
    cmd: str = Field(description="実行するコマンド")


class DockerBashTool(McpToolBase[DockerBashToolSchema]):
    name = "DockerBashTool"
    description = "dockerコンテナ内でbashを実行するためのツール"

    def __init__(
        self,
        client: TKDockerClient,
        path_resolver: CmdPathResolver = CmdPathResolver(),
        restricted_cmd: Optional[list[str]] = None,
    ):
        self._input_schema_cls = DockerBashToolSchema
        self._client = client
        self._path_resolver = path_resolver
        self._restricted_cmd = [
            "git init",
            "git commit",
            "git add",
        ]

        if restricted_cmd is not None:
            self._restricted_cmd.extend(restricted_cmd)

    async def handler(self, schema: DockerBashToolSchema) -> List[TextContent]:
        cmd = schema.cmd
        for restricted_str in self._restricted_cmd:
            if restricted_str in cmd:
                return self._error_msg(f"このコマンドは許可されていません。 cmd: {cmd}")

        conf = await ConfigStore.get()
        (container_id, workspace_dir) = self._validate_conf(
            conf.container_id, conf.workspace_dir
        )
        replaced_cmd = self._path_resolver.to_container_relative_path(cmd, workspace_dir)
        _logger.info(f"execute cmd: {replaced_cmd}, orig: {cmd}")

        result = self._client.exec(container_id, replaced_cmd)

        if result is None:
            return [TextContent(type="text", text="コンテナに接続できません")]

        _logger.info(f"cmd result: {result}")

        return [TextContent(type="text", text=result[1])]

    def _error_msg(self, msg: str) -> List[TextContent]:
        return [TextContent(type="text", text=msg)]

    def _validate_conf(
        self, container_id: Optional[str], workspace_dir: Optional[str]
    ) -> Tuple[str, str]:
        if container_id is None:
            _logger.warning("container_idが指定されていません")
            raise ValueError("container_idが指定されていません")
        if workspace_dir is None:
            _logger.warning("workspace_dirが指定されていません")
            raise ValueError("workspace_dirが指定されていません")

        return (container_id, workspace_dir)
