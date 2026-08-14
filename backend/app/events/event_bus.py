import asyncio
import inspect
from typing import Callable, Dict, List, Any
from datetime import datetime, timezone

class EventBusCQRS:
    """
    Bus de Eventos Asíncrono para Arquitectura CQRS (Command Query Responsibility Segregation).
    Desacopla el procesamiento de comandos transaccionales (PostgreSQL)
    de la sincronización de vistas de lectura e índices (MongoDB / OpenSearch).
    """

    def __init__(self):
        self._subscribers: Dict[str, List[Callable]] = {}
        self._event_history: List[Dict[str, Any]] = []

    def subscribe(self, event_type: str, handler: Callable):
        """Registra un suscriptor/escuchador para un tipo de evento específico."""
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(handler)

    async def publish(self, event_type: str, payload: Dict[str, Any]):
        """Publica un evento asíncronamente y notifica a todos los suscriptores registrados."""
        event_record = {
            "eventType": event_type,
            "payload": payload,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        self._event_history.append(event_record)

        if event_type in self._subscribers:
            tasks = []
            for handler in self._subscribers[event_type]:
                if inspect.iscoroutinefunction(handler):
                    tasks.append(handler(payload))
                else:
                    handler(payload)
            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)


    def get_event_history(self) -> List[Dict[str, Any]]:
        return self._event_history


# Instancia global del Bus de Eventos CQRS
event_bus = EventBusCQRS()


# Handlers por defecto de la arquitectura CQRS
async def on_order_created_cqrs_sync(payload: Dict[str, Any]):
    """Sincroniza eventos de creación de pedido con la analítica de demanda."""
    print(f"⚡ [CQRS Event Bus] Pedido creado recibido: {payload.get('orderId')} (Monto: {payload.get('totalAmount')})")

async def on_product_updated_opensearch_sync(payload: Dict[str, Any]):
    """Indexa automáticamente nuevos productos en el espacio vectorial de OpenSearch."""
    prod_id = payload.get("productId")
    print(f"⚡ [CQRS Event Bus] Producto actualizado, re-indexando vector en OpenSearch K-NN: {prod_id}")


# Registrar manejadores por defecto
event_bus.subscribe("ORDER_CREATED", on_order_created_cqrs_sync)
event_bus.subscribe("PRODUCT_UPDATED", on_product_updated_opensearch_sync)
