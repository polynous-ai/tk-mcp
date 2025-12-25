#!/bin/bash

SSE_URL="http://localhost:8000/sse"
curl -N -H "Accept: text/event-stream" $SSE_URL