"""Metro de Santiago integration."""
import asyncio
from datetime import timedelta
from inspect import signature
import logging

from aiohttp import ClientError
from homeassistant.const import Platform
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DOMAIN, URL
from .network import parse_network

PLATFORMS = [Platform.SENSOR]


async def async_setup_entry(hass, entry):
    session = async_get_clientsession(hass)

    async def fetch():
        try:
            async with asyncio.timeout(15):
                async with session.get(URL, headers={"Accept": "application/json"}) as response:
                    response.raise_for_status()
                    payload = await response.json(content_type=None)
            return parse_network(payload)
        except (ClientError, TimeoutError, ValueError) as exc:
            raise UpdateFailed(f"No se pudo leer el estado de Metro: {exc}") from exc

    # Older Core releases obtain the entry from the current setup context.
    entry_args = {"config_entry": entry} if "config_entry" in signature(DataUpdateCoordinator).parameters else {}
    coordinator = DataUpdateCoordinator(
        hass, logging.getLogger(__name__), name=DOMAIN,
        update_method=fetch, update_interval=timedelta(minutes=1), always_update=False,
        **entry_args,
    )
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
