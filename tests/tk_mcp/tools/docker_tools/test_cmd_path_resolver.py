

import pytest

from tk_mcp.tools.docker_tools.cmd_path_resolver import CmdPathResolver


class TestCmdPathResolver:
    @pytest.fixture(autouse = True)
    def set_up(self, ) -> None:
        self._subject = CmdPathResolver()
    
    def test_workspaceで指定したパスを相対化する(self, ):
        # setup
        cmd = "ls -l /workspace/sample/test.txt"
        workspace = "/workspace/sample"

        # exec
        actual = self._subject.to_container_relative_path(cmd, workspace)

        # verify
        assert actual == "ls -l test.txt"

    def test_workspace外のパスは変更しない(self, ):
        # setup
        cmd = "ls -l /tmp/sample/test.txt"
        workspace = "/workspace/sample"

        # exec
        actual = self._subject.to_container_relative_path(cmd, workspace)

        # verify
        assert actual == "ls -l /tmp/sample/test.txt"
    
    def test_オプションやパイプはそのまま保持する(self, ):
        # setup
        cmd = "cat -n /workspace/sample/test.txt | grep foo > sample.txt"
        workspace = "/workspace/sample"

        # exec
        actual = self._subject.to_container_relative_path(cmd, workspace)

        # verify
        assert actual == "cat -n test.txt | grep foo > sample.txt"
    
    def test_空白を含むパスも解決できる(self, ):
        # setup
        cmd = "ls -l /workspace/test test/test.txt"
        workspace = "/workspace/"

        # exec
        actual = self._subject.to_container_relative_path(cmd, workspace)

        # verify
        assert actual == "ls -l test test/test.txt"

    def test_チルダを含むパスも解決できる(self, monkeypatch: pytest.MonkeyPatch):
        # setup
        monkeypatch.setenv("HOME", "/home")
        cmd = "ls -l ~/workspace/sample/test.txt"
        workspace = "/home/workspace/sample"

        # exec
        actual = self._subject.to_container_relative_path(cmd, workspace)

        # verify
        assert actual == "ls -l test.txt"
