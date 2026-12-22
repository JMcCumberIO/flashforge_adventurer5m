"""Switch platform for Flashforge Adventurer 5M PRO integration."""

import logging
from typing import List

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import FlashforgeDataUpdateCoordinator
from .entity import FlashforgeEntity

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Flashforge switch entities from a config entry."""
    coordinator: FlashforgeDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]

    switches: List[SwitchEntity] = [CameraStreamSwitch(coordinator)]
    async_add_entities(switches)


class CameraStreamSwitch(FlashforgeEntity, SwitchEntity):
    """Switch to open/close the printer's onboard camera stream.

    The printer's camera service can hang independently of the rest of the
    printer (see README "Camera Feed Issues"); this lets you power-cycle it
    remotely instead of walking over to the touchscreen. There's no API field
    reporting the stream's actual on/off state, so this is optimistic
    (assumed_state) rather than polled.
    """

    _attr_icon = "mdi:webcam"

    def __init__(self, coordinator: FlashforgeDataUpdateCoordinator) -> None:
        super().__init__(
            coordinator, name_suffix="Camera Stream", unique_id_key="camera_stream"
        )
        self._attr_assumed_state = True
        self._attr_is_on = True

    async def async_turn_on(self, **kwargs) -> None:
        """Open the camera stream."""
        if not await self.coordinator.set_camera_stream(True):
            raise HomeAssistantError("Failed to open the printer's camera stream")
        self._attr_is_on = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs) -> None:
        """Close the camera stream."""
        if not await self.coordinator.set_camera_stream(False):
            raise HomeAssistantError("Failed to close the printer's camera stream")
        self._attr_is_on = False
        self.async_write_ha_state()
