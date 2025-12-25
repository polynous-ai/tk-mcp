
from abc import ABC, abstractmethod
from typing import ClassVar, Generic, List, Literal, TypeVar

from mcp.types import (
    TextContent,
)
from pydantic import BaseModel, ConfigDict

T = TypeVar("T", bound=BaseModel)
type McpToolName = Literal["DockerBashTool"]

class McpToolBase(BaseModel, Generic[T], ABC):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    name: ClassVar[McpToolName]
    description: ClassVar[str]
    _input_schema_cls: type[T]

    @property
    def input_schema(self) -> type[T]:
        return self._input_schema_cls

    @abstractmethod
    async def handler(self, schema: T) -> List[TextContent]:
        pass