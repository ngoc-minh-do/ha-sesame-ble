"""Coordinator for Sesame BLE — connection lifecycle, concurrency, availability."""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING

from homeassistant.core import callback
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CONF_REFRESH_INTERVAL, DEFAULT_REFRESH_INTERVAL, LOGIN_TIMEOUT
from .device import SesameDevice
from .helpers import CHSesame2MechSettings, CHSesame2MechStatus

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant

LOGGER = logging.getLogger(__name__)

RECONNECT_INITIAL_DELAY = 5
RECONNECT_MAX_DELAY = 300


@dataclass(slots=True)
class SesameState:
    mech_status: CHSesame2MechStatus | None
    mech_settings: CHSesame2MechSettings | None


class SesameCoordinator(DataUpdateCoordinator[SesameState]):
    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        device: SesameDevice,
    ) -> None:
        self._device = device
        self._connection_lock = asyncio.Lock()
        self._reconnect_task: asyncio.Task[None] | None = None
        self._shutdown = False

        super().__init__(
            hass,
            LOGGER,
            name=f"Sesame BLE {device.address}",
            config_entry=entry,
            update_interval=None,
        )

        self._device.add_update_callback(self._on_device_update)

    @property
    def address(self) -> str:
        return self._device.address

    @property
    def is_connected(self) -> bool:
        return self._device.is_connected and not self._device.session_stale

    @property
    def _current_state(self) -> SesameState:
        return SesameState(
            mech_status=self._device.mech_status,
            mech_settings=self._device.mech_settings,
        )

    async def _async_update_data(self) -> SesameState:
        try:
            await self._ensure_connected()
        except Exception as err:
            raise UpdateFailed(f"Unable to refresh Sesame: {err}") from err
        return self._current_state

    @callback
    def _on_device_update(self) -> None:
        if self.is_connected:
            self.async_set_updated_data(self._current_state)
            return
        self.async_set_update_error(UpdateFailed(f"Connection to {self.address} lost"))
        if not self._shutdown:
            self._schedule_reconnect()

    @callback
    def _schedule_reconnect(self) -> None:
        if self._shutdown:
            return
        if self._reconnect_task is not None and not self._reconnect_task.done():
            return
        self._reconnect_task = self.hass.async_create_background_task(
            self._reconnect(),
            name=f"Sesame BLE reconnect {self.address}",
        )

    async def _reconnect(self) -> None:
        delay: float = RECONNECT_INITIAL_DELAY
        attempt = 0
        try:
            while not self._shutdown:
                await asyncio.sleep(delay)
                attempt += 1
                try:
                    await self._ensure_connected()
                    LOGGER.debug("Reconnected to %s", self.address)
                    return
                except asyncio.CancelledError:
                    raise
                except Exception as err:  # noqa: BLE001 - retry any connect/auth failure
                    LOGGER.debug(
                        "Reconnect to %s failed (attempt %d): %s",
                        self.address,
                        attempt,
                        err,
                    )
                    delay = min(delay * 2, RECONNECT_MAX_DELAY)
        finally:
            if self._reconnect_task is asyncio.current_task():
                self._reconnect_task = None
            if not self._shutdown and not self.is_connected:
                self._schedule_reconnect()

    async def _ensure_connected(self) -> None:
        async with self._connection_lock:
            connected = self._device.is_connected
            stale = self._device.session_stale
            LOGGER.debug("ensure_connected: is_connected=%s, stale=%s", connected, stale)
            if connected and not stale:
                return
            if connected:
                LOGGER.debug("ensure_connected: disconnecting stale session")
                await self._device.disconnect()
            LOGGER.debug("ensure_connected: connecting fresh")
            await self._device.connect()
            await asyncio.wait_for(self._device.authenticate(), timeout=LOGIN_TIMEOUT)

    async def lock(self, tag: str = "HA") -> None:
        await self._ensure_connected()
        await self._device.lock(tag)

    async def unlock(self, tag: str = "HA") -> None:
        await self._ensure_connected()
        await self._device.unlock(tag)

    def start_periodic_refresh(self) -> None:
        assert self.config_entry is not None
        interval_minutes = self.config_entry.options.get(
            CONF_REFRESH_INTERVAL, DEFAULT_REFRESH_INTERVAL
        )
        if interval_minutes == 0:
            self.update_interval = None
            LOGGER.info("Periodic refresh disabled")
            return

        self.update_interval = timedelta(minutes=interval_minutes)
        LOGGER.info("Periodic refresh every %d minutes", interval_minutes)

    def restart_periodic_refresh(self) -> None:
        LOGGER.debug("Options changed, restarting periodic refresh")
        self.start_periodic_refresh()

    async def shutdown(self) -> None:
        self._shutdown = True
        if self._reconnect_task is not None:
            self._reconnect_task.cancel()
            self._reconnect_task = None
        self._device.remove_update_callback(self._on_device_update)
        await self._device.disconnect()
