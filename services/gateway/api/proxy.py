"""Proxy routes for downstream services"""

import asyncio
import httpx
import os
import websockets
from fastapi import APIRouter, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse

from shared.config import settings

router = APIRouter(prefix="/v1", tags=["proxy"])

# Check if running in Docker (services use service names) or locally (use localhost:port)
IN_DOCKER = os.getenv("RUNNING_IN_DOCKER", "false").lower() == "true"

if IN_DOCKER:
    SERVICE_URLS = {
        "nlu": "http://nlu:8000",
        "orchestrator": "http://orchestrator:8000",
        "scope-guard": "http://scope-guard:8000",
        "approval": "http://approval:8000",
        "audit": "http://audit:8000",
        "cell-supervisor": "http://cell-supervisor:8000",
        "lab-orchestrator": "http://lab-orchestrator:8000",
        "report": "http://report:8000",
        "mcp": "http://sylvie-mcp:8000",
        "terminal": "http://terminal:8000",
    }
    WS_SERVICE_URLS = {
        "terminal": "ws://terminal:8000",
    }
else:
    # Local development - services run on different ports
    SERVICE_URLS = {
        "nlu": "http://localhost:8001",
        "orchestrator": "http://localhost:8002",
        "scope-guard": "http://localhost:8003",
        "approval": "http://localhost:8004",
        "audit": "http://localhost:8005",
        "cell-supervisor": "http://localhost:8007",
        "lab-orchestrator": "http://localhost:8009",
        "report": "http://localhost:8006",
        "mcp": "http://localhost:8008",
        "terminal": "http://localhost:8010",
    }
    WS_SERVICE_URLS = {
        "terminal": "ws://localhost:8010",
    }


async def proxy_request(service: str, path: str, request: Request):
    """Proxy request to downstream service"""
    base_url = SERVICE_URLS.get(service)
    if not base_url:
        raise HTTPException(status_code=404, detail=f"Service {service} not found")

    url = f"{base_url}{path}"
    
    # Get request body
    body = await request.body()
    
    # Prepare headers
    headers = dict(request.headers)
    headers.pop("host", None)
    headers.pop("content-length", None)
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            resp = await client.request(
                method=request.method,
                url=url,
                headers=headers,
                content=body,
                params=request.query_params,
            )
        except httpx.RequestError as e:
            raise HTTPException(status_code=502, detail=f"Service {service} unavailable: {e}")
    
    # Stream response back
    return StreamingResponse(
        iter([resp.content]),
        status_code=resp.status_code,
        headers=dict(resp.headers),
        media_type=resp.headers.get("content-type"),
    )


async def proxy_websocket(service: str, path: str, websocket: WebSocket):
    """Proxy WebSocket connection to downstream service"""
    ws_url = WS_SERVICE_URLS.get(service)
    if not ws_url:
        await websocket.close(code=4004, reason=f"Service {service} not found")
        return
    
    target_url = f"{ws_url}{path}"
    
    try:
        async with websockets.connect(target_url) as target_ws:
            async def forward_client_to_target():
                try:
                    while True:
                        message = await websocket.receive()
                        if "bytes" in message:
                            await target_ws.send(message["bytes"])
                        elif "text" in message:
                            await target_ws.send(message["text"])
                except WebSocketDisconnect:
                    pass
                except Exception:
                    pass
            
            async def forward_target_to_client():
                try:
                    async for message in target_ws:
                        if isinstance(message, bytes):
                            await websocket.send_bytes(message)
                        else:
                            await websocket.send_text(message)
                except Exception:
                    pass
            
            await asyncio.gather(
                forward_client_to_target(),
                forward_target_to_client(),
            )
    except Exception as e:
        await websocket.close(code=1011, reason=f"Proxy error: {e}")


@router.api_route("/nlu/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_nlu(path: str, request: Request):
    return await proxy_request("nlu", f"/{path}", request)


@router.api_route("/orchestrator/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_orchestrator(path: str, request: Request):
    return await proxy_request("orchestrator", f"/{path}", request)


@router.api_route("/scope-guard/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_scope_guard(path: str, request: Request):
    return await proxy_request("scope-guard", f"/{path}", request)


@router.api_route("/approval/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_approval(path: str, request: Request):
    return await proxy_request("approval", f"/{path}", request)


@router.api_route("/audit/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_audit(path: str, request: Request):
    return await proxy_request("audit", f"/{path}", request)


@router.api_route("/cell-supervisor/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_cell_supervisor(path: str, request: Request):
    return await proxy_request("cell-supervisor", f"/{path}", request)


@router.api_route("/lab-orchestrator/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_lab_orchestrator(path: str, request: Request):
    return await proxy_request("lab-orchestrator", f"/{path}", request)


@router.api_route("/report/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_report(path: str, request: Request):
    return await proxy_request("report", f"/{path}", request)


@router.api_route("/mcp/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_mcp(path: str, request: Request):
    return await proxy_request("mcp", f"/{path}", request)


@router.api_route("/terminal/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_terminal(path: str, request: Request):
    return await proxy_request("terminal", f"/api/terminal/{path}", request)


@router.websocket("/terminal/ws/{path:path}")
async def proxy_terminal_ws(path: str, websocket: WebSocket):
    await websocket.accept()
    await proxy_websocket("terminal", f"/ws/terminal/{path}", websocket)