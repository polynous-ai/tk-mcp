
import shlex
from pathlib import Path


class CmdPathResolver():
    ignore_tokens = {"|", ">", ">>", "<", ";", "&&", "||"}

    def to_container_relative_path(self, cmd: str, workspace_dir:str) -> str:
        """
        workspace_dirをコンテナ内のパスのルートとし、cmdのパスをコンテナ内のルートから見た相対パスへ書き換える
        Args:
            cmd: コンテナで実行したいコマンド
            workspace_dir: コンテナでルートとしたいパスの名前。絶対パスで指定する
        Returns:
            str: パスを変換してコマンド
        """
        ws = Path(workspace_dir).resolve()
        parts = shlex.split(cmd)
        new_parts: list[str] = []

        for token in parts:
            if token.startswith("-") or token in CmdPathResolver.ignore_tokens:
                new_parts.append(token)
                continue

            try:
                p = Path(token).expanduser().resolve(strict=False)
                rel = p.relative_to(ws)
            except (ValueError, RuntimeError):
                new_parts.append(token)
            else:
                new_parts.append(str(rel))

        return " ".join(new_parts)

    
