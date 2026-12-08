"""WebSocket commands: the hub's public API for our app and cloud agent."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.const import EVENT_STATE_CHANGED, __version__ as HA_VERSION
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError

from .const import API_VERSION, COMMAND_PARAMS, COMMANDS, DOMAIN
from .model import allowed_entity_ids, list_devices, list_rooms


@callback
def async_register(hass: HomeAssistant) -> None:
    """Register all smart_hub/* commands."""
    websocket_api.async_register_command(hass, ws_info)
    websocket_api.async_register_command(hass, ws_devices)
    websocket_api.async_register_command(hass, ws_rooms)
    websocket_api.async_register_command(hass, ws_command)
    websocket_api.async_register_command(hass, ws_subscribe)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/info"})
@callback
def ws_info(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Hub identity and API version."""
    connection.send_result(
        msg["id"],
        {
            "api_version": API_VERSION,
            "engine": "home_assistant",
            "engine_version": HA_VERSION,
            "hub_name": hass.config.location_name,
            "time_zone": hass.config.time_zone,
        },
    )


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/devices"})
@callback
def ws_devices(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """All devices in the unified model."""
    connection.send_result(msg["id"], {"devices": list_devices(hass)})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/rooms"})
@callback
def ws_rooms(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """All rooms."""
    connection.send_result(msg["id"], {"rooms": list_rooms(hass)})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/command",
        vol.Required("entity_id"): str,
        vol.Required("command"): vol.In(list(COMMANDS)),
        vol.Optional("params", default={}): dict,
    }
)
@websocket_api.async_response
async def ws_command(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Run one whitelisted command on one entity."""
    entity_id: str = msg["entity_id"]
    command: str = msg["command"]
    domains, service = COMMANDS[command]
    domain = entity_id.split(".", 1)[0]

    if domain not in domains:
        connection.send_error(msg["id"], "not_supported", f"{command} is not valid for {domain}")
        return
    if entity_id not in allowed_entity_ids(hass):
        connection.send_error(msg["id"], "not_found", f"Unknown entity {entity_id}")
        return

    allowed = COMMAND_PARAMS.get(command, frozenset())
    data = {k: v for k, v in msg["params"].items() if k in allowed}
    data["entity_id"] = entity_id
    try:
        await hass.services.async_call(
            domain, service, data, blocking=True, context=connection.context(msg)
        )
    except (HomeAssistantError, vol.Invalid) as err:
        connection.send_error(msg["id"], "command_failed", str(err))
        return
    state = hass.states.get(entity_id)
    connection.send_result(msg["id"], {"entity_id": entity_id, "state": state.state if state else None})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/subscribe"})
@callback
def ws_subscribe(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Stream state changes of app-visible entities."""
    allowed = allowed_entity_ids(hass)

    @callback
    def _forward(event: Event) -> None:
        entity_id = event.data["entity_id"]
        if entity_id not in allowed:
            return
        new = event.data.get("new_state")
        connection.send_message(
            websocket_api.event_message(
                msg["id"],
                {"entity_id": entity_id, "state": new.state if new else None},
            )
        )

    connection.subscriptions[msg["id"]] = hass.bus.async_listen(EVENT_STATE_CHANGED, _forward)
    connection.send_result(msg["id"])
