
export function connectUpdates(onMessage: () => void) {
  try {
    const ws = new WebSocket(`ws://localhost:8000/ws/updates`);
    ws.onmessage = () => onMessage();
    ws.onerror = () => { /* ignore */ };
    return ws;
  } catch { return null; }
}
