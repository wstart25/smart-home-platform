"""Constants for Smart Hub."""

DOMAIN = "smart_hub"
API_VERSION = 1

# HA integration (platform) -> our brand id. Several HA/HACS integrations can serve one brand.
PLATFORM_TO_BRAND: dict[str, str] = {
    "hikvision": "hikvision",
    "hikvision_next": "hikvision",
    "ezviz": "ezviz",
    "ezviz_cloud": "ezviz",
    "tplink": "tapo",
    "tapo": "tapo",
    "tapo_control": "tapo",
    "tuya": "tuya",
    "localtuya": "tuya",
    "tuya_local": "tuya",
    "dahua": "dahua",
    "onvif": "onvif",
    "generic": "camera",
}

# Manufacturer text fallback when the platform is generic (e.g. ONVIF).
MANUFACTURER_TO_BRAND: dict[str, str] = {
    "hikvision": "hikvision",
    "ezviz": "ezviz",
    "tp-link": "tapo",
    "tapo": "tapo",
    "tuya": "tuya",
    "dahua": "dahua",
}

# HA entity domain -> capability name exposed to the app.
DOMAIN_TO_CAPABILITY: dict[str, str] = {
    "switch": "switch",
    "light": "light",
    "fan": "fan",
    "cover": "cover",
    "lock": "lock",
    "climate": "climate",
    "camera": "camera",
    "sensor": "sensor",
    "binary_sensor": "binary_sensor",
    "alarm_control_panel": "alarm",
    "siren": "siren",
    "button": "button",
    "select": "select",
    "number": "number",
}

# Our command name -> (allowed HA domains, HA service). Nothing outside this list can be called.
COMMANDS: dict[str, tuple[frozenset[str], str]] = {
    "turn_on": (frozenset({"switch", "light", "fan", "siren"}), "turn_on"),
    "turn_off": (frozenset({"switch", "light", "fan", "siren"}), "turn_off"),
    "toggle": (frozenset({"switch", "light", "fan"}), "toggle"),
    "open": (frozenset({"cover"}), "open_cover"),
    "close": (frozenset({"cover"}), "close_cover"),
    "stop": (frozenset({"cover"}), "stop_cover"),
    "lock": (frozenset({"lock"}), "lock"),
    "unlock": (frozenset({"lock"}), "unlock"),
    "press": (frozenset({"button"}), "press"),
    "select_option": (frozenset({"select"}), "select_option"),
    "set_value": (frozenset({"number"}), "set_value"),
    "set_temperature": (frozenset({"climate"}), "set_temperature"),
    "arm_away": (frozenset({"alarm_control_panel"}), "alarm_arm_away"),
    "arm_home": (frozenset({"alarm_control_panel"}), "alarm_arm_home"),
    "disarm": (frozenset({"alarm_control_panel"}), "alarm_disarm"),
}

# Extra service data each command may carry (validated, everything else dropped).
COMMAND_PARAMS: dict[str, frozenset[str]] = {
    "turn_on": frozenset({"brightness_pct", "color_temp_kelvin", "rgb_color", "percentage"}),
    "select_option": frozenset({"option"}),
    "set_value": frozenset({"value"}),
    "set_temperature": frozenset({"temperature"}),
    "arm_away": frozenset({"code"}),
    "arm_home": frozenset({"code"}),
    "disarm": frozenset({"code"}),
}
