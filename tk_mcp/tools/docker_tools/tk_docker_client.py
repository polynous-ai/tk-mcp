import logging
from typing import Optional, Tuple

import docker
from docker.models.containers import Container

_logger = logging.getLogger(__name__)


class TKDockerClient:
    def __init__(self, timeout_s: int = 600):
        self._client = docker.from_env()
        self._timeout_s = timeout_s

    def exec(
        self, container_id: str, command: str, user: Optional[str] = None
    ) -> Optional[Tuple[int, str]]:
        container = self._get_container(container_id=container_id)
        if container is None:
            return None

        # bashrcを読み込むことで環境変数を読み込むようにする
        wrapped = f"source ~/.bashrc && {command}"

        (code, output) = container.exec_run(  # type: ignore
            cmd=["timeout", "-v", str(self._timeout_s), "bash", "-lc", wrapped],
            user="" if user is None else user,
        )

        return (code, output.decode("utf-8"))

    def _get_container(self, container_id: str) -> Optional[Container]:
        try:
            return self._client.containers.get(container_id)
        except Exception as e:
            _logger.warning(f"Failed to get container '{container_id}': {e}")
            return None


if __name__ == "__main__":
    client = TKDockerClient(timeout_s=4)
    result = client.exec("3cc2981bd860", "sleep 1 && sleep 2 && echo 'hello'")
    if result is not None:
        print(result[0])
        print(result[1])


