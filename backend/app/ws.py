from typing import List
from fastapi import WebSocket

connections: List[WebSocket] = []

async def register(ws: WebSocket):
    await ws.accept()
    connections.append(ws)

async def unregister(ws: WebSocket):
    if ws in connections:
        connections.remove(ws)

async def broadcast(event: dict):
    for ws in list(connections):
        try:
            await ws.send_json(event)
        except Exception:
            try:
                await unregister(ws)
            except Exception:
                pass