"""Unidirectional binary state binding."""
import asyncio
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.start import async_at_started

from .logic import desired_state

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Subscribe to the configured source and optionally the target."""
    config = {**entry.data, **entry.options}
    source, target = config["source"], config["target"]
    lock = asyncio.Lock()
    pending = False
    active = False
    task = None

    def state_of(entity_id):
        state = hass.states.get(entity_id)
        return state.state if state else None

    async def synchronize():
        nonlocal pending
        async with lock:
            while pending and active:
                pending = False
                desired = desired_state(
                    state_of(source), config.get("invert", False),
                    config.get("unavailable", "ignore")
                )
                actual = state_of(target)
                if desired is None or actual not in ("on", "off") or actual == desired:
                    continue
                try:
                    await hass.services.async_call(
                        "homeassistant", f"turn_{desired}",
                        {"entity_id": target}, blocking=True
                    )
                except HomeAssistantError:
                    _LOGGER.exception("Unable to synchronize %s to %s", source, target)

    @callback
    def request_sync():
        nonlocal pending, task
        if not active:
            return
        pending = True
        if task is None or task.done():
            task = entry.async_create_background_task(
                hass, synchronize(), "binary-state-binding-sync"
            )

    @callback
    def changed(event):
        old = event.data["old_state"]
        new = event.data["new_state"]
        old_value = old.state if old else None
        new_value = new.state if new else None
        if old_value == new_value:
            return
        if event.data["entity_id"] == source:
            request_sync()
        elif config.get("enforce", False) or (
            old_value not in ("on", "off") and new_value in ("on", "off")
        ):
            request_sync()

    @callback
    def start(_hass):
        nonlocal active
        active = True
        if config.get("initial_sync", True):
            request_sync()

    @callback
    def stop():
        nonlocal active
        active = False
        if task and not task.done():
            task.cancel()

    entry.async_on_unload(stop)
    entry.async_on_unload(async_track_state_change_event(hass, [source, target], changed))
    entry.async_on_unload(async_at_started(hass, start))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Remove subscriptions without changing the target."""
    return True
