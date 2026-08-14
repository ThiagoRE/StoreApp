import json
import logging
from typing import Dict, List, Set, Any
from fastapi import WebSocket

logger = logging.getLogger("websocket_manager")

class ConnectionManager:
    def __init__(self):
        # Conexiones activas: clientId -> WebSocket
        self.active_connections: Dict[str, WebSocket] = {}
        # Salas de suscripción: roomName -> Set[clientId]
        self.rooms: Dict[str, Set[str]] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info(f"Cliente WebSocket conectado: {client_id}")

    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
        # Remover de salas
        for room_name in list(self.rooms.keys()):
            if client_id in self.rooms[room_name]:
                self.rooms[room_name].remove(client_id)
                if not self.rooms[room_name]:
                    del self.rooms[room_name]
        logger.info(f"Cliente WebSocket desconectado: {client_id}")

    def subscribe_to_room(self, client_id: str, room: str):
        if room not in self.rooms:
            self.rooms[room] = set()
        self.rooms[room].add(client_id)
        logger.info(f"Cliente {client_id} suscrito a sala: {room}")

    def unsubscribe_from_room(self, client_id: str, room: str):
        if room in self.rooms and client_id in self.rooms[room]:
            self.rooms[room].remove(client_id)
            if not self.rooms[room]:
                del self.rooms[room]

    async def send_personal_message(self, message: Dict[str, Any], client_id: str):
        if client_id in self.active_connections:
            ws = self.active_connections[client_id]
            try:
                await ws.send_text(json.dumps(message))
            except Exception as e:
                logger.error(f"Error al enviar mensaje WS a {client_id}: {e}")

    async def broadcast_to_room(self, room: str, message: Dict[str, Any]):
        if room in self.rooms:
            disconnected = []
            payload = json.dumps(message)
            for client_id in list(self.rooms[room]):
                if client_id in self.active_connections:
                    ws = self.active_connections[client_id]
                    try:
                        await ws.send_text(payload)
                    except Exception as e:
                        logger.error(f"Error al transmitir a {client_id} en sala {room}: {e}")
                        disconnected.append(client_id)
                else:
                    disconnected.append(client_id)
            for cid in disconnected:
                self.disconnect(cid)

    async def broadcast_global(self, message: Dict[str, Any]):
        payload = json.dumps(message)
        disconnected = []
        for client_id, ws in list(self.active_connections.items()):
            try:
                await ws.send_text(payload)
            except Exception as e:
                logger.error(f"Error al transmitir mensaje global a {client_id}: {e}")
                disconnected.append(client_id)
        for cid in disconnected:
            self.disconnect(cid)

# Instancia singleton global para gestión de conexiones WS
ws_manager = ConnectionManager()
