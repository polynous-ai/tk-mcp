#!/bin/bash

if [ -z "$1" ]; then
    echo "使用方法: $0 <session_id>"
    exit 1
fi

SESSION_ID=$1
MESSAGES_URL="http://localhost:8000/messages/"

echo "== 初期化 =="
curl -w '\n' -X POST $MESSAGES_URL?session_id=$SESSION_ID \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
      "protocolVersion": "2025-03-26",
      "capabilities": {
        "roots": {
          "listChanged": true
        },
        "sampling": {}
      },
      "clientInfo": {
        "name": "ExampleClient",
        "version": "1.0.0"
      }
    }
  }'
sleep 1

curl -w '\n' -X POST $MESSAGES_URL?session_id=$SESSION_ID \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "notifications/initialized"
  }'

sleep 1

echo "== ツール一覧をSSE経由で送信 =="

curl -w '\n' -X POST $MESSAGES_URL?session_id=$SESSION_ID \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/list",
    "params": {}
  }'

sleep 1

echo "== dockerコンテナ内でのコマンド実行 =="

curl -w '\n' -X POST $MESSAGES_URL?session_id=$SESSION_ID \
  -H "Content-Type: application/json" \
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

sleep 1

echo "== テスト完了 =="