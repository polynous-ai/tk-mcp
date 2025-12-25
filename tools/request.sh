#!/bin/bash

URL="http://localhost:8000/mcp/"

echo "== ツール一覧 =="
curl -w '\n' -X POST $URL \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/list",
    "params": {}
  }'

echo "== dockerコンテナ内でのコマンド実行 =="
curl -w '\n' -X POST $URL \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/call",
    "params": {
        "name": "DockerBashTool",
        "arguments": {
            "cmd": "pwd"
        }
    }
    }'