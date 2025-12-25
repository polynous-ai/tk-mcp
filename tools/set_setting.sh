#!/bin/bash

if [ -z "$1" ]; then
    echo "使用方法: $0 <container_id>"
    exit 1
fi

CONTAINER_ID=$1

curl -X POST http://127.0.0.1:8000/setting/ \
    -H "Content-Type: application/json" \
    -d "{
        \"container_id\": \"$CONTAINER_ID\",
        \"workspace_dir\": \"/workspace\"
    }"