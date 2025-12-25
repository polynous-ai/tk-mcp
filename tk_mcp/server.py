import contextlib
import logging
from collections.abc import AsyncIterator, Sequence

from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from pydantic import ValidationError
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import BaseRoute, Mount, Route
from starlette.status import HTTP_200_OK, HTTP_400_BAD_REQUEST
from starlette.types import Receive, Scope, Send

from tk_mcp.add_tools import add_tools
from tk_mcp.runtime_config import ConfigStore, RuntimeConfigInput
from tk_mcp.tk_mcp_logger import setup_logging
from tk_mcp.tools import TK_MCP_TOOLS

_logger = logging.getLogger("tk_mcp")
tk_mcp = Server("tk-mcp")
add_tools(tk_mcp, TK_MCP_TOOLS)


def run():
    session_manager = StreamableHTTPSessionManager(
        app=tk_mcp,
        event_store=None,
        json_response=True,
        stateless=True,
    )

    @contextlib.asynccontextmanager
    async def lifespan(app: Starlette) -> AsyncIterator[None]:
        """Context manager for session manager."""
        async with session_manager.run():
            _logger.info("Application started with StreamableHTTP session manager!")
            try:
                yield
            finally:
                _logger.info("Application shutting down...")

    starlette_app = Starlette(
        debug=True,
        routes=[
            _setup_setting(),
            _setup_streamable_http(session_manager),
            *_setup_sse(),
        ],
        lifespan=lifespan,
    )

    import uvicorn

    uvicorn.run(starlette_app, host="127.0.0.1", port=8000)

def _setup_setting() -> BaseRoute:
    async def handle_setting_request(
        scope: Scope, receive: Receive, send: Send
    ) -> None:
        try:
            request = Request(scope, receive)
            json_obj = await request.json()
            
            config = RuntimeConfigInput.model_validate(json_obj)
            await ConfigStore.set(config.to_runtime_config())
            response = JSONResponse(
                status_code=HTTP_200_OK,
                content={"update": (await ConfigStore.get()).model_dump()},
            )
            _logger.info(f"update: {(await ConfigStore.get()).model_dump()}")
        except ValidationError as e:
            _logger.warning("設定値のスキームが誤っています")
            response = JSONResponse(
                status_code=HTTP_400_BAD_REQUEST, content={"errors": e.errors()}
            )
        except Exception as e:
            _logger.error(f"設定処理中にエラーが発生しました: {e}")
            response = JSONResponse(
                status_code=HTTP_400_BAD_REQUEST, 
                content={"error": "Invalid request"}
            )

        await response(scope, receive, send)
    
    return Mount("/setting", app=handle_setting_request)

def _setup_streamable_http(session_manager: StreamableHTTPSessionManager) -> BaseRoute:
    async def handle_streamable_http(
        scope: Scope, receive: Receive, send: Send
    ) -> None:
        await session_manager.handle_request(scope, receive, send)
    
    return Mount("/mcp", app=handle_streamable_http)


def _setup_sse() -> Sequence[BaseRoute]:
    from mcp.server.sse import SseServerTransport

    sse = SseServerTransport("/messages/")

    async def handle_sse(request: Request) -> Response:
        async with sse.connect_sse(
            request.scope,
            request.receive,
            request._send,  # type: ignore
        ) as streams:
            await tk_mcp.run(
                streams[0], streams[1], tk_mcp.create_initialization_options()
            )
        return Response()

    return [
        Route("/sse", endpoint=handle_sse),
        Mount("/messages/", app=sse.handle_post_message),
    ]


if __name__ == "__main__":
    setup_logging(logging.DEBUG)
    run()
