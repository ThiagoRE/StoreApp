import { ref, onUnmounted } from 'vue';

type WebSocketEventHandler = (eventData: any) => void;

const isConnected = ref<boolean>(false);
const listeners = new Set<WebSocketEventHandler>();
let socket: WebSocket | null = null;
let reconnectTimer: any = null;
let pingInterval: any = null;

export function useWebSocket() {

  function getWebSocketUrl(clientId: string): string {
    const apiBase = import.meta.env.VITE_API_BASE_URL || '/api/v1';
    let host = window.location.host;
    let protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';

    if (apiBase.startsWith('http://') || apiBase.startsWith('https://')) {
      const url = new URL(apiBase);
      host = url.host;
      protocol = url.protocol === 'https:' ? 'wss:' : 'ws:';
      return `${protocol}//${host}/api/v1/ws/${clientId}`;
    }

    return `${protocol}//${host}${apiBase}/ws/${clientId}`;
  }

  function connectWebSocket(clientId: string = `client_${Math.random().toString(36).substring(2, 9)}`) {
    if (socket && (socket.readyState === WebSocket.OPEN || socket.readyState === WebSocket.CONNECTING)) {
      return;
    }

    const wsUrl = getWebSocketUrl(clientId);
    console.log('[WebSocket] Conectando a canal de tiempo real:', wsUrl);

    try {
      socket = new WebSocket(wsUrl);

      socket.onopen = () => {
        console.log('[WebSocket] Conexión en tiempo real establecida.');
        isConnected.value = true;
        if (reconnectTimer) {
          clearTimeout(reconnectTimer);
          reconnectTimer = null;
        }
        // Iniciar Heartbeat Ping-Pong cada 25 segundos
        pingInterval = setInterval(() => {
          if (socket && socket.readyState === WebSocket.OPEN) {
            socket.send(JSON.stringify({ action: 'ping' }));
          }
        }, 25000);
      };

      socket.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);
          // Invocar escuchadores registrados
          listeners.forEach(handler => handler(message));
        } catch (err) {
          console.error('[WebSocket] Error al procesar mensaje entrante:', err);
        }
      };

      socket.onerror = (error) => {
        console.warn('[WebSocket] Error en conexión WS:', error);
      };

      socket.onclose = () => {
        console.log('[WebSocket] Conexión cerrada. Intentando reconexión en 5s...');
        isConnected.value = false;
        if (pingInterval) {
          clearInterval(pingInterval);
          pingInterval = null;
        }
        // Reconexión automática exponencial/programada
        reconnectTimer = setTimeout(() => {
          connectWebSocket(clientId);
        }, 5000);
      };
    } catch (err) {
      console.error('[WebSocket] No se pudo crear instancia de WebSocket:', err);
    }
  }

  function subscribeToRoom(room: string) {
    if (socket && socket.readyState === WebSocket.OPEN) {
      socket.send(JSON.stringify({ action: 'subscribe', room }));
    }
  }

  function onMessage(handler: WebSocketEventHandler) {
    listeners.add(handler);
    // Retornar función para desuscribirse cuando el componente Vue se desmonte
    return () => {
      listeners.delete(handler);
    };
  }

  function disconnect() {
    if (pingInterval) clearInterval(pingInterval);
    if (reconnectTimer) clearTimeout(reconnectTimer);
    if (socket) {
      socket.close();
      socket = null;
    }
    isConnected.value = false;
  }

  return {
    isConnected,
    connectWebSocket,
    subscribeToRoom,
    onMessage,
    disconnect
  };
}
