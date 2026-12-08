"""Smart Hub: unified device API on top of Home Assistant."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN
from . import websocket_api as hub_ws


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Smart Hub from a config entry."""
    if not hass.data.get(DOMAIN):
        hub_ws.async_register(hass)
        hass.data[DOMAIN] = True
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload. WebSocket commands stay registered until restart (HA has no unregister)."""
    return True
