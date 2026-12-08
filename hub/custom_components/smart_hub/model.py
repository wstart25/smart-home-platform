"""Turn Home Assistant registries/states into the platform's unified device model."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN, DOMAIN_TO_CAPABILITY, MANUFACTURER_TO_BRAND, PLATFORM_TO_BRAND


def detect_brand(platforms: set[str], manufacturer: str | None) -> str:
    """Pick our brand id from the HA integrations that own a device's entities."""
    for platform in sorted(platforms):
        if (brand := PLATFORM_TO_BRAND.get(platform)) and brand not in ("onvif", "camera"):
            return brand
    if manufacturer:
        low = manufacturer.lower()
        for key, brand in MANUFACTURER_TO_BRAND.items():
            if key in low:
                return brand
    for platform in sorted(platforms):
        if brand := PLATFORM_TO_BRAND.get(platform):
            return brand
    return "other"


def entity_view(hass: HomeAssistant, entry: er.RegistryEntry) -> dict[str, Any]:
    """One entity as the app sees it."""
    state = hass.states.get(entry.entity_id)
    domain = entry.entity_id.split(".", 1)[0]
    return {
        "entity_id": entry.entity_id,
        "capability": DOMAIN_TO_CAPABILITY.get(domain, domain),
        "name": entry.name or entry.original_name or (state.name if state else entry.entity_id),
        "device_class": entry.device_class or entry.original_device_class,
        "state": state.state if state else "unavailable",
        "unit": state.attributes.get("unit_of_measurement") if state else None,
        "attributes": _safe_attributes(state.attributes) if state else {},
    }


_ALLOWED_ATTRS = {
    "brightness",
    "color_temp_kelvin",
    "rgb_color",
    "percentage",
    "current_position",
    "temperature",
    "current_temperature",
    "hvac_mode",
    "options",
    "min",
    "max",
    "step",
    "battery_level",
    "supported_features",
}


def _safe_attributes(attrs: Any) -> dict[str, Any]:
    """Expose only a small known set of attributes (never tokens, URLs with credentials, etc.)."""
    return {k: v for k, v in attrs.items() if k in _ALLOWED_ATTRS}


def list_devices(hass: HomeAssistant) -> list[dict[str, Any]]:
    """All real devices with at least one visible entity, in the unified model."""
    dev_reg = dr.async_get(hass)
    ent_reg = er.async_get(hass)
    area_reg = ar.async_get(hass)

    devices: list[dict[str, Any]] = []
    for device in dev_reg.devices.values():
        if device.disabled_by or device.entry_type == dr.DeviceEntryType.SERVICE:
            continue
        entries = [
            e
            for e in er.async_entries_for_device(ent_reg, device.id)
            if not e.disabled_by and not e.hidden_by and e.platform != DOMAIN
        ]
        if not entries:
            continue
        area = area_reg.async_get_area(device.area_id) if device.area_id else None
        entities = [entity_view(hass, e) for e in entries]
        devices.append(
            {
                "id": device.id,
                "name": device.name_by_user or device.name or "",
                "brand": detect_brand({e.platform for e in entries}, device.manufacturer),
                "manufacturer": device.manufacturer,
                "model": device.model,
                "sw_version": device.sw_version,
                "room": {"id": area.id, "name": area.name} if area else None,
                "online": any(x["state"] != "unavailable" for x in entities),
                "capabilities": sorted({x["capability"] for x in entities}),
                "entities": entities,
            }
        )
    devices.sort(key=lambda d: ((d["room"] or {}).get("name") or "~", d["name"]))
    return devices


def list_rooms(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Rooms (HA areas)."""
    return [{"id": a.id, "name": a.name} for a in ar.async_get(hass).async_list_areas()]


def allowed_entity_ids(hass: HomeAssistant) -> set[str]:
    """Entities the app is allowed to control: those that belong to a listed device."""
    return {e["entity_id"] for d in list_devices(hass) for e in d["entities"]}
