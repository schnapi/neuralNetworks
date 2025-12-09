import { DEBUG } from "@/config/constants"

export function getWebocketUrl() {
    if (DEBUG) return `ws://${window.location.hostname}:6378/ws/chat/`
    return `ws://${window.location.hostname}/ws/chat/`
}


export function connectWebsocket(url: string) {
    let ws = new WebSocket(url);
    ws.addEventListener('open', () => {
        console.log('WebSocket Connection established');

        setInterval(() => {
            if (ws.readyState === WebSocket.OPEN) {
                console.log('Websocket ping');
                ws.send("ping");
            }
        }, 30000); // every 30 seconds
    });
    ws.onerror = (err: any) => {
        console.error('WebSocket error:', err);
    };
    ws.onclose = (event: any) => {
        console.log('Connection closed:', event.code, event.reason);
    };
    return ws
}