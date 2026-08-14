import pytest
from app.events.event_bus import EventBusCQRS, event_bus

@pytest.mark.asyncio
async def test_cqrs_event_bus_publish_and_subscribe():
    local_bus = EventBusCQRS()
    received_events = []

    async def custom_handler(payload):
        received_events.append(payload)

    local_bus.subscribe("TEST_EVENT", custom_handler)

    payload_data = {"testId": "123", "value": 99.9}
    await local_bus.publish("TEST_EVENT", payload_data)

    assert len(received_events) == 1
    assert received_events[0]["testId"] == "123"
    assert len(local_bus.get_event_history()) == 1
    assert local_bus.get_event_history()[0]["eventType"] == "TEST_EVENT"

@pytest.mark.asyncio
async def test_cqrs_global_event_bus():
    await event_bus.publish("PRODUCT_UPDATED", {"productId": "PROD-999"})
    history = event_bus.get_event_history()
    assert any(h["payload"].get("productId") == "PROD-999" for h in history)
