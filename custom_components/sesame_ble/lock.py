"""Lock entity for Sesame BLE integration."""

from __future__ import annotations

from typing import Any

from homeassistant.components.lock import LockEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import SesameConfigEntry
from .coordinator import SesameCoordinator
from .helpers import get_device_info


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SesameConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities([SesameBleLock(coordinator, entry)])


# CoordinatorEntity.available is a property while Entity.available is a cached_property.
class SesameBleLock(CoordinatorEntity[SesameCoordinator], LockEntity):  # pyright: ignore[reportIncompatibleVariableOverride]
    _attr_has_entity_name = True

    def __init__(
        self, coordinator: SesameCoordinator, entry: SesameConfigEntry
    ) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.address}_lock"
        self._attr_device_info = get_device_info(coordinator, entry)
        self._sync_state()

    @callback
    def _handle_coordinator_update(self) -> None:
        self._sync_state()
        super()._handle_coordinator_update()

    def _sync_state(self) -> None:
        data = self.coordinator.data
        if data is None or data.mech_status is None:
            self._attr_is_locked = None
            self._attr_is_locking = False
            self._attr_is_unlocking = False
            return

        mech_status = data.mech_status
        self._attr_is_locked = mech_status.isLocked()

        if data.mech_settings is None:
            self._attr_is_locking = False
            self._attr_is_unlocking = False
            return

        target = mech_status.getTarget()
        self._attr_is_locking = (
            target == data.mech_settings.getLockPosition()
            and not mech_status.isInLockRange()
        )
        self._attr_is_unlocking = (
            target == data.mech_settings.getUnlockPosition()
            and not mech_status.isInUnlockRange()
        )

    async def async_lock(self, **kwargs: Any) -> None:
        await self.coordinator.lock()

    async def async_unlock(self, **kwargs: Any) -> None:
        await self.coordinator.unlock()
