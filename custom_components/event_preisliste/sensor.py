from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN

SENSORS = {
    "events": "mdi:calendar-multiple",
    "published": "mdi:calendar-check",
    "items": "mdi:currency-eur",
    "stands": "mdi:storefront",
    "markers": "mdi:map-marker-multiple",
    "sold_out": "mdi:cart-off",
    "version": "mdi:information-outline",
}


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        EventStat(coordinator, entry, key, icon) for key, icon in SENSORS.items()
    )


class EventStat(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, entry, key, icon):
        super().__init__(coordinator)
        self.key = key
        self._attr_translation_key = key
        self._attr_icon = icon
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "Event-Preisliste",
            "manufacturer": "ThomS263",
            "configuration_url": entry.data["url"],
        }

    @property
    def native_value(self):
        return self.coordinator.data.get(self.key)
