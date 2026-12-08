"""Tests for the smart_hub WebSocket API."""

from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.smart_hub.const import DOMAIN
from custom_components.smart_hub.model import detect_brand


async def _setup(hass: HomeAssistant) -> None:
    assert await async_setup_component(hass, "websocket_api", {})
    entry = MockConfigEntry(domain=DOMAIN)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


def _add_plug(hass: HomeAssistant) -> str:
    source = MockConfigEntry(domain="tuya")
    source.add_to_hass(hass)
    area = ar.async_get(hass).async_create("Living room")
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=source.entry_id,
        identifiers={("tuya", "plug1")},
        manufacturer="Tuya",
        model="Smart Plug",
        name="Plug",
    )
    dr.async_get(hass).async_update_device(device.id, area_id=area.id)
    entity_id = er.async_get(hass).async_get_or_create(
        "switch", "tuya", "plug1", device_id=device.id, original_name="Plug"
    ).entity_id
    hass.states.async_set(entity_id, "off", {"access_token": "secret"})
    return entity_id


def test_detect_brand() -> None:
    assert detect_brand({"tuya"}, None) == "tuya"
    assert detect_brand({"onvif"}, "HIKVISION") == "hikvision"
    assert detect_brand({"onvif"}, "Unknown") == "onvif"
    assert detect_brand({"tplink"}, "TP-Link") == "tapo"
    assert detect_brand({"zha"}, None) == "other"


async def test_info_and_devices(hass: HomeAssistant, hass_ws_client) -> None:
    entity_id = _add_plug(hass)
    await _setup(hass)
    client = await hass_ws_client(hass)

    await client.send_json({"id": 1, "type": "smart_hub/info"})
    msg = await client.receive_json()
    assert msg["success"] and msg["result"]["api_version"] == 1

    await client.send_json({"id": 2, "type": "smart_hub/devices"})
    msg = await client.receive_json()
    assert msg["success"]
    [device] = msg["result"]["devices"]
    assert device["brand"] == "tuya"
    assert device["room"]["name"] == "Living room"
    assert device["capabilities"] == ["switch"]
    [entity] = device["entities"]
    assert entity["entity_id"] == entity_id
    assert entity["state"] == "off"
    assert "access_token" not in entity["attributes"]


async def test_command(hass: HomeAssistant, hass_ws_client) -> None:
    entity_id = _add_plug(hass)
    await _setup(hass)
    calls: list[ServiceCall] = async_mock_service(hass, "switch", "turn_on")
    client = await hass_ws_client(hass)

    await client.send_json(
        {"id": 1, "type": "smart_hub/command", "entity_id": entity_id, "command": "turn_on",
         "params": {"evil": 1}}
    )
    msg = await client.receive_json()
    assert msg["success"]
    assert len(calls) == 1
    assert calls[0].data["entity_id"] in (entity_id, [entity_id])
    assert "evil" not in calls[0].data

    await client.send_json(
        {"id": 2, "type": "smart_hub/command", "entity_id": entity_id, "command": "unlock"}
    )
    msg = await client.receive_json()
    assert not msg["success"] and msg["error"]["code"] == "not_supported"

    await client.send_json(
        {"id": 3, "type": "smart_hub/command", "entity_id": "switch.other", "command": "turn_on"}
    )
    msg = await client.receive_json()
    assert not msg["success"] and msg["error"]["code"] == "not_found"


async def test_subscribe(hass: HomeAssistant, hass_ws_client) -> None:
    entity_id = _add_plug(hass)
    await _setup(hass)
    client = await hass_ws_client(hass)

    await client.send_json({"id": 1, "type": "smart_hub/subscribe"})
    assert (await client.receive_json())["success"]

    hass.states.async_set("sensor.not_ours", "5")
    hass.states.async_set(entity_id, "on")
    await hass.async_block_till_done()
    msg = await client.receive_json()
    assert msg["type"] == "event"
    assert msg["event"] == {"entity_id": entity_id, "state": "on"}
