from __future__ import annotations

import asyncio
import json
import os
import pty
import signal
import struct
import structlog
import subprocess
import sys
import termios
import fcntl
import shlex
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import Dict, Optional, Set

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

logger = structlog.get_logger()

# ===== Configuration =====
SHELL = os.environ.get("TERMINAL_SHELL", "/bin/bash")
TERMINAL_COLS = int(os.environ.get("TERMINAL_COLS", "120"))
TERMINAL_ROWS = int(os.environ.get("TERMINAL_ROWS", "30"))
WORKDIR = os.environ.get("TERMINAL_WORKDIR", "/app")
# Custom bashrc for better terminal experience
BASHRC = os.environ.get("TERMINAL_BASHRC", "/app/.bashrc")

# ===== Terminal Session Management =====
@dataclass
class TerminalSession:
    websocket: WebSocket
    pid: int
    fd: int
    reader_task: asyncio.Task
    cols: int
    rows: int
    buffer: bytearray

    async def write(self, data: bytes):
        try:
            os.write(self.fd, data)
        except OSError:
            pass

    async def resize(self, cols: int, rows: int):
        self.cols = cols
        self.rows = rows
        try:
            winsize = struct.pack("HHHH", rows, cols, 0, 0)
            fcntl.ioctl(self.fd, termios.TIOCSWINSZ, winsize)
            os.kill(self.pid, signal.SIGWINCH)
        except Exception:
            pass

    async def close(self):
        self.reader_task.cancel()
        try:
            os.kill(self.pid, signal.SIGTERM)
            await asyncio.sleep(0.1)
            os.kill(self.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        except Exception:
            pass
        try:
            os.close(self.fd)
        except Exception:
            pass


class TerminalManager:
    def __init__(self):
        self.sessions: Dict[str, TerminalSession] = {}
        self._lock = asyncio.Lock()

    async def create_session(self, websocket: WebSocket, session_id: str, cols: int = TERMINAL_COLS, rows: int = TERMINAL_ROWS) -> TerminalSession:
        pid, fd = pty.fork()
        if pid == 0:
            # Child process
            os.chdir(WORKDIR)
            # Set up environment
            os.environ["TERM"] = "xterm-256color"
            os.environ["COLUMNS"] = str(cols)
            os.environ["LINES"] = str(rows)
            os.environ["PS1"] = "\\[\\033[1;32m\\]\\u@\\h\\[\\033[0m\\]:\\[\\033[1;34m\\]\\w\\[\\033[0m\\]\\$ "
            os.environ["BASH_ENV"] = BASHRC
            os.environ["HISTFILE"] = "/app/.bash_history"
            os.environ["HISTSIZE"] = "10000"
            os.environ["HISTFILESIZE"] = "20000"
            os.environ["HISTCONTROL"] = "ignoredups:erasedups"
            os.environ["PROMPT_COMMAND"] = "history -a; history -c; history -r"
            try:
                os.execvpe(SHELL, [SHELL, "-l"], os.environ)
            except Exception:
                os._exit(1)

        # Parent process
        # Set non-blocking
        flags = fcntl.fcntl(fd, fcntl.F_GETFL)
        fcntl.fcntl(fd, fcntl.F_SETFL, flags | os.O_NONBLOCK)

        # Prepare environment with custom bashrc
        env = os.environ.copy()
        env["TERM"] = "xterm-256color"
        env["COLUMNS"] = str(cols)
        env["LINES"] = str(rows)
        env["PS1"] = "\\[\\033[1;32m\\]\\u@\\h\\[\\033[0m\\]:\\[\\033[1;34m\\]\\w\\[\\033[0m\\]\\$ "
        env["BASH_ENV"] = BASHRC
        env["HISTFILE"] = "/app/.bash_history"
        env["HISTSIZE"] = "10000"
        env["HISTFILESIZE"] = "20000"
        env["HISTCONTROL"] = "ignoredups:erasedups"
        env["PROMPT_COMMAND"] = "history -a; history -c; history -r"

        session = TerminalSession(
            websocket=websocket,
            pid=pid,
            fd=fd,
            reader_task=None,
            cols=cols,
            rows=rows,
            buffer=bytearray()
        )

        # Start reader task
        session.reader_task = asyncio.create_task(self._read_output(session))

        async with self._lock:
            self.sessions[session_id] = session

        logger.info("terminal_session_created", session_id=session_id, pid=pid)
        return session

    async def _read_output(self, session: TerminalSession):
        loop = asyncio.get_event_loop()
        try:
            while True:
                try:
                    data = await loop.run_in_executor(None, os.read, session.fd, 4096)
                    if not data:
                        break
                    await session.websocket.send_bytes(data)
                except BlockingIOError:
                    await asyncio.sleep(0.01)
                except OSError:
                    break
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error("terminal_read_error", error=str(e))
        finally:
            await self._cleanup_session(session)

    async def _cleanup_session(self, session: TerminalSession):
        async with self._lock:
            # Remove by session_id, not pid
            for sid, s in list(self.sessions.items()):
                if s is session:
                    del self.sessions[sid]
                    break
        logger.info("terminal_session_closed", pid=session.pid)

    async def get_session(self, session_id: str) -> Optional[TerminalSession]:
        async with self._lock:
            return self.sessions.get(session_id)

    async def close_session(self, session_id: str):
        async with self._lock:
            session = self.sessions.pop(session_id, None)
        if session:
            await session.close()

    async def close_all(self):
        async with self._lock:
            sessions = list(self.sessions.values())
            self.sessions.clear()
        for session in sessions:
            await session.close()


terminal_manager = TerminalManager()


# ===== FastAPI App =====
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("terminal_service_started")
    yield
    await terminal_manager.close_all()
    logger.info("terminal_service_stopped")


app = FastAPI(title="Sylvie Terminal Service", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ===== Models =====
class TerminalCreateRequest(BaseModel):
    cols: int = TERMINAL_COLS
    rows: int = TERMINAL_ROWS
    session_id: Optional[str] = None


class TerminalCreateResponse(BaseModel):
    session_id: str
    ws_url: str


class ResizeRequest(BaseModel):
    cols: int
    rows: int


class SignalRequest(BaseModel):
    signal: str  # "SIGINT", "SIGTERM", "SIGKILL", etc.


# ===== Routes =====
@app.get("/health")
async def health():
    return {"status": "healthy", "service": "terminal", "sessions": len(terminal_manager.sessions)}


@app.post("/api/terminal/create", response_model=TerminalCreateResponse)
async def create_terminal(request: TerminalCreateRequest):
    import uuid
    session_id = request.session_id or str(uuid.uuid4())[:8]
    ws_url = f"/ws/terminal/{session_id}"
    return TerminalCreateResponse(session_id=session_id, ws_url=ws_url)


@app.post("/api/terminal/{session_id}/signal")
async def send_signal(session_id: str, request: SignalRequest):
    session = await terminal_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    signal_map = {
        "SIGINT": signal.SIGINT,
        "SIGTERM": signal.SIGTERM,
        "SIGKILL": signal.SIGKILL,
        "SIGHUP": signal.SIGHUP,
        "SIGQUIT": signal.SIGQUIT,
    }

    sig = signal_map.get(request.signal.upper())
    if not sig:
        raise HTTPException(status_code=400, detail=f"Unknown signal: {request.signal}")

    try:
        os.kill(session.pid, sig)
    except ProcessLookupError:
        raise HTTPException(status_code=404, detail="Process not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"status": "ok"}


@app.websocket("/ws/terminal/{session_id}")
async def terminal_websocket(websocket: WebSocket, session_id: str):
    await websocket.accept()

    # Parse query params for initial size
    query_params = dict(websocket.query_params)
    cols = int(query_params.get("cols", TERMINAL_COLS))
    rows = int(query_params.get("rows", TERMINAL_ROWS))

    session = await terminal_manager.create_session(websocket, session_id, cols, rows)

    try:
        while True:
            message = await websocket.receive()
            if "bytes" in message:
                # Binary input (raw keystrokes)
                await session.write(message["bytes"])
            elif "text" in message:
                try:
                    data = json.loads(message["text"])
                    if data.get("type") == "resize":
                        await session.resize(data["cols"], data["rows"])
                    elif data.get("type") == "input":
                        await session.write(data["data"].encode())
                except json.JSONDecodeError:
                    # Plain text input
                    await session.write(message["text"].encode())
    except WebSocketDisconnect:
        logger.info("terminal_websocket_disconnected", session_id=session_id)
    except Exception as e:
        logger.error("terminal_websocket_error", session_id=session_id, error=str(e))
    finally:
        await terminal_manager.close_session(session_id)


@app.post("/api/terminal/{session_id}/resize")
async def resize_terminal(session_id: str, request: ResizeRequest):
    session = await terminal_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    await session.resize(request.cols, request.rows)
    return {"status": "ok"}


@app.delete("/api/terminal/{session_id}")
async def delete_terminal(session_id: str):
    await terminal_manager.close_session(session_id)
    return {"status": "ok"}


@app.get("/api/terminal/sessions")
async def list_sessions():
    sessions = []
    async with terminal_manager._lock:
        for sid, session in terminal_manager.sessions.items():
            sessions.append({
                "session_id": sid,
                "pid": session.pid,
                "cols": session.cols,
                "rows": session.rows
            })
    return {"sessions": sessions}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)