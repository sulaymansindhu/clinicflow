
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from ..services.bus import manager
router = APIRouter()
@router.websocket('/ws/updates')
async def ws_updates(ws: WebSocket):
    await manager.connect(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        await manager.disconnect(ws)
