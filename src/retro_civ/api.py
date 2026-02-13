"""HTTP and WebSocket adapters for the retro-civ engine."""

from __future__ import annotations

import asyncio
from collections import defaultdict
from typing import Any

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field

from .service import SessionStore


class TurnRequest(BaseModel):
    commands: list[dict[str, Any]] = Field(default_factory=list)


class SocketHub:
    def __init__(self):
        self._connections: dict[str, set[WebSocket]] = defaultdict(set)
        self._lock = asyncio.Lock()

    async def connect(self, session_id: str, websocket: WebSocket):
        await websocket.accept()
        async with self._lock:
            self._connections[session_id].add(websocket)

    async def disconnect(self, session_id: str, websocket: WebSocket):
        async with self._lock:
            connections = self._connections.get(session_id)
            if not connections:
                return
            connections.discard(websocket)
            if not connections:
                self._connections.pop(session_id, None)

    async def broadcast(self, session_id: str, event: str, payload: dict):
        async with self._lock:
            connections = list(self._connections.get(session_id, set()))
        for websocket in connections:
            await websocket.send_json({"event": event, "payload": payload})


app = FastAPI(title="retro-civ api", version="0.1.0")
sessions = SessionStore()
hub = SocketHub()


@app.get("/api/v1/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/v1/sessions")
def create_session() -> dict:
    session = sessions.create()
    return session.snapshot()


@app.get("/api/v1/sessions/{session_id}")
def get_session(session_id: str) -> dict:
    session = sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session.snapshot()


@app.post("/api/v1/sessions/{session_id}/turn")
async def run_turn(session_id: str, request: TurnRequest) -> dict:
    session = sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    try:
        state = session.advance_turn(request.commands)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    await hub.broadcast(session_id, "state", state)
    return state


@app.websocket("/api/v1/sessions/{session_id}/ws")
async def stream_session_state(websocket: WebSocket, session_id: str):
    session = sessions.get(session_id)
    if not session:
        await websocket.close(code=1008, reason="Session not found")
        return

    await hub.connect(session_id, websocket)
    try:
        await websocket.send_json({"event": "state", "payload": session.snapshot()})
        while True:
            # Keep the socket alive. Client messages are ignored by design.
            await websocket.receive_text()
    except WebSocketDisconnect:
        await hub.disconnect(session_id, websocket)


def run():
    import uvicorn

    uvicorn.run("retro_civ.api:app", host="127.0.0.1", port=8000, reload=False)
