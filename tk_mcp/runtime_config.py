
import asyncio
from typing import Optional

from pydantic import BaseModel


class RuntimeConfig(BaseModel):
    container_id: Optional[str] = None
    workspace_dir: Optional[str] = None

class RuntimeConfigInput(BaseModel):
    container_id: str
    workspace_dir: str

    def to_runtime_config(
        self,
    ) -> RuntimeConfig:
        return RuntimeConfig(
            container_id=self.container_id, workspace_dir=self.workspace_dir
        )


class ConfigStore:
    _lock = asyncio.Lock()
    _cfg = RuntimeConfig()

    @classmethod
    async def get(cls) -> RuntimeConfig:
        async with cls._lock:
            return cls._cfg
    
    @classmethod
    async def set(cls, new_conf: RuntimeConfig):
        async with cls._lock:
            cls._cfg = new_conf