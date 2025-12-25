# tk-mcp
- tachikoma用のmcpサーバ
- Streamable HTTP / SSEで接続する

## 開発環境セットアップ

### devcontainerを使う

1. VS Code でプロジェクトを開く
2. devcontainer で開くように促されたら開く
3. uv syncする

## 使用方法

### 1. サーバの起動

```bash
uv run tk_mcp/server.py
```

### 2. Dockerコンテナの設定

コマンド実行用のDockerコンテナIDを設定:

```bash
./tools/set_setting.sh <container_id>
```

### 3. claude codeと接続する場合
- サーバ起動して
```console
claude mcp add -t http tk-mcp http://127.0.0.1:8000/mcp/
```

### 4-1. Streamable HTTP通信のテスト

```bash
./tools/request.sh
```

期待される出力:
```console
== ツール一覧 ==
{"jsonrpc":"2.0","id":1,"result":{"tools":[{"name":"DockerBashTool","description":"dockerコンテナ内でbashを実行するためのツール","inputSchema":{"properties":{"cmd":{"description":"実行するコマンド","title":"Cmd","type":"string"}},"required":["cmd"],"title":"DockerBashToolSchema","type":"object"}}]}}

== dockerコンテナ内でのコマンド実行 ==
{"jsonrpc":"2.0","id":2,"result":{"content":[{"type":"text","text":"/workspace\n"}],"isError":false}}
```

### 4-2. SSEのテスト

#### ターミナル1: SSEエンドポイントに接続
```bash
./tools/connect_mcp.sh
```

以下が出力される:
```
event: endpoint
data: /messages/?session_id=<session_id>
```

#### ターミナル2: session_idを使用してリクエスト送信
```bash
./tools/request_sse.sh <session_id>
```
- ターミナル1にjsonrpc形式でStreamableHTTPと同等のレスポンスが返る
