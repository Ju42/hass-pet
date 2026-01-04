import logging
from homeassistant.components.number import NumberEntity, NumberDeviceClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.device_registry import DeviceInfo

from .const import DOMAIN, DATA_ENTITIES

_LOGGER = logging.getLogger(__name__)

class PetNumberEntity(NumberEntity, RestoreEntity):
    """Base class for a pet numeric metric."""

    def __init__(self, entry, metric_name, initial_value=0):
        self.entry = entry
        self.metric_name = metric_name

        self._attr_name = f"{entry.data['name']} {metric_name}"
        self._attr_native_value = initial_value
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.data["pet_id"])},
            name=entry.data["name"],
            manufacturer="Manual Tracker",
            model="Pet"
        )
        self._attr_unique_id = f"{entry.data["name"]}_{metric_name}"

    async def async_added_to_hass(self):
        """Restore state if available."""
        last_state = await self.async_get_last_state()
        if last_state and last_state.state not in (None, "unknown", "unavailable"):
            try:
                self._attr_native_value = float(last_state.state)
            except ValueError:
                pass

    async def async_set_native_value(self, value: float) -> None:
        """Update the value from UI or service."""
        self._attr_native_value = value
        self.async_write_ha_state()

class PetWeight(PetNumberEntity):
    """Weight of the pet metric"""
    def __init__(self, entry):
        super().__init__(entry, "Pet Weight")
        self._attr_device_class = NumberDeviceClass.WEIGHT
        self._attr_native_unit_of_measurement = "kg"
        self._attr_native_step = 0.001 


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities):
    """Create weiht metric for the pet."""
    entities = [
        PetWeight(entry),
    ]

    async_add_entities(entities)

    # Store references if needed
    hass.data[DOMAIN][DATA_ENTITIES].setdefault(entry.entry_id, {})
    for entity in entities:
        hass.data[DOMAIN][DATA_ENTITIES][entry.entry_id][entity.entity_id] = entity

