
from typing import Set
from fastapi import WebSocket
import asyncio, json

class WSManager:
    def __init__(self):
        self.active: Set[WebSocket] = set()
        self.lock = asyncio.Lock()
    async def connect(self, ws: WebSocket):
        await ws.accept()
        async with self.lock:
            self.active.add(ws)
    async def disconnect(self, ws: WebSocket):
        async with self.lock:
            self.active.discard(ws)
    async def broadcast(self, message: dict):
        dead = []
        for ws in list(self.active):
            try:
                await ws.send_text(json.dumps(message))
            except Exception:
                dead.append(ws)
        for ws in dead:
            await self.disconnect(ws)
manager = WSManager()
