/**
 * WebSocket client for real-time multiplayer presence.
 */

const WS_URL = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000";

export type WSMessage =
  | { type: "player_join"; player_id: string }
  | { type: "player_leave"; player_id: string }
  | {
      type: "player_update";
      player_id: string;
      position: [number, number, number];
      rotation: [number, number, number, number];
      action: string;
    };

export class WorldSocket {
  private ws: WebSocket | null = null;
  private worldId: string;
  private onMessage: (msg: WSMessage) => void;
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null;

  constructor(worldId: string, onMessage: (msg: WSMessage) => void) {
    this.worldId = worldId;
    this.onMessage = onMessage;
  }

  connect() {
    const url = `${WS_URL}/ws/worlds/${this.worldId}/join`;
    this.ws = new WebSocket(url);

    this.ws.onopen = () => {
      console.log(`[WS] Connected to world ${this.worldId}`);
    };

    this.ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data) as WSMessage;
        this.onMessage(msg);
      } catch (e) {
        console.warn("[WS] Bad message:", event.data);
      }
    };

    this.ws.onclose = () => {
      console.log("[WS] Disconnected, reconnecting in 3s...");
      this.reconnectTimer = setTimeout(() => this.connect(), 3000);
    };

    this.ws.onerror = (err) => {
      console.error("[WS] Error:", err);
    };
  }

  send(data: {
    position: [number, number, number];
    rotation: [number, number, number, number];
    action: string;
  }) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data));
    }
  }

  disconnect() {
    if (this.reconnectTimer) clearTimeout(this.reconnectTimer);
    this.ws?.close();
    this.ws = null;
  }
}
