"""Expose separate line and station readings."""
from homeassistant.components.sensor import SensorEntity
from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from homeassistant.util import slugify

from .const import DOMAIN


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    known = set()

    @callback
    def discover():
        additions = [key for key in coordinator.data if key not in known]
        if additions:
            known.update(additions)
            async_add_entities([MetroSensor(coordinator, key) for key in additions])

    discover()
    entry.async_on_unload(coordinator.async_add_listener(discover))


class MetroSensor(CoordinatorEntity, SensorEntity):
    def __init__(self, coordinator, key):
        super().__init__(coordinator)
        self.key = key
        line, code = key
        suffix = coordinator.data[key].name
        if code and not suffix.upper().endswith(f" {line}"):
            suffix = f"{suffix} {line}"
        self._attr_name = f"Metro {suffix}"
        self.entity_id = f"sensor.{slugify(self._attr_name)}"
        self._attr_unique_id = f"{line}_{code}" if code else line
        self._attr_icon = "mdi:train" if code else "mdi:transit-connection-variant"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, line)}, name=f"Metro de Santiago · Línea {line[1:]}",
        )

    @property
    def available(self):
        return super().available and self.key in self.coordinator.data

    @property
    def native_value(self) -> int | None:
        item = self.coordinator.data.get(self.key)
        return item.state if item else None

    @property
    def extra_state_attributes(self):
        item = self.coordinator.data.get(self.key)
        return item.attributes if item else {}
