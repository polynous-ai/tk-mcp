# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

```bash
# Start the MCP server
uv run tk_mcp/server.py

# Run tests
uv run pytest

# Test Streamable HTTP functionality
./tools/request.sh

# Configure Docker container settings
./tools/set_setting.sh <container_id>

# Test SSE functionality
./tools/connect_mcp.sh
./tools/request_sse.sh <session_id>
```

## Architecture Overview

**tk-mcp** is an MCP (Model Context Protocol) server designed for the "tachikoma" system that provides tools for Docker container operations through multiple transport protocols.

### Core Components

- **Server (`tk_mcp/server.py`)**: Starlette-based HTTP server with MCP protocol support
  - `/mcp/` endpoint: Main MCP communication via StreamableHTTPSessionManager
  - `/setting/` endpoint: Runtime configuration updates for container/workspace settings
  - `/sse/` endpoint: Server-Sent Events connection for real-time communication
  - `/messages/` endpoint: SSE message posting
  - Modular routing setup with `_setup_streamable_http()`, `_setup_setting()`, and `_setup_sse()` functions

- **Tool System (`tk_mcp/tools/`)**: Plugin architecture using `McpToolBase` abstract class
  - `DockerBashTool`: Execute bash commands inside Docker containers with path resolution
  - Tools are registered via `add_tools()` function and exposed through MCP protocol

- **Runtime Configuration (`runtime_config.py`)**: Thread-safe configuration store
  - Manages `container_id` and `workspace_dir` for Docker operations
  - Updated via `/setting/` endpoint during runtime
  - Uses async locks for thread safety

### Transport Protocols

- **Streamable HTTP**: Traditional JSON-RPC communication over HTTP
- **Server-Sent Events (SSE)**: Real-time bidirectional communication with session management

### Development Environment

- Uses devcontainer setup with Python 3.12, uv package manager, and Docker
- PYTHONPATH automatically configured to include `/workspace`
- Comprehensive testing tools for both HTTP and SSE protocols