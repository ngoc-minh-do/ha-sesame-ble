"""Tests for Sesame BLE coordinator reconnect and resync behavior."""

from __future__ import annotations

import asyncio
from typing import Any, Callable, Coroutine, TypeVar, cast
from unittest import IsolatedAsyncioTestCase
from unittest.mock import patch

from custom_components.sesame_ble.coordinator import SesameCoordinator
from custom_components.sesame_ble.helpers import (
    CHSesame2MechSettings,
    CHSesame2MechStatus,
)

_T = TypeVar("_T")


def _status(*, locked: bool) -> CHSesame2MechStatus:
    raw = bytearray(8)
    raw[7] = 2 if locked else 4
    return CHSesame2MechStatus(bytes(raw))


class FakeHass:
    def __init__(self) -> None:
        self.loop = asyncio.get_running_loop()
        self.background_tasks: list[asyncio.Task[Any]] = []

    def async_create_background_task(
        self,
        target: Coroutine[Any, Any, _T],
        name: str | None = None,
        eager_start: bool = True,
    ) -> asyncio.Task[_T]:
        task = self.loop.create_task(target, name=name)
        self.background_tasks.append(task)
        return task


class FakeConfigEntry:
    options: dict[str, Any] = {}
    pref_disable_polling = False

    def async_on_unload(self, func: Callable[[], Any]) -> None:
        pass


class FakeSesameDevice:
    def __init__(self, status: CHSesame2MechStatus) -> None:
        self._address = "AA:BB:CC:DD:EE:FF"
        self.connected = True
        self.session_stale = False
        self.mech_status: CHSesame2MechStatus | None = status
        self.mech_settings: CHSesame2MechSettings | None = CHSesame2MechSettings(
            bytes(4)
        )
        self.status_after_reconnect = status
        self.fail_connect_attempts = 0
        self.connect_calls = 0
        self.disconnect_calls = 0
        self._callbacks: list[Callable[[], None]] = []

    @property
    def address(self) -> str:
        return self._address

    @property
    def is_connected(self) -> bool:
        return self.connected

    def add_update_callback(self, callback: Callable[[], None]) -> None:
        self._callbacks.append(callback)

    def remove_update_callback(self, callback: Callable[[], None]) -> None:
        if callback in self._callbacks:
            self._callbacks.remove(callback)

    def notify(self) -> None:
        for callback in list(self._callbacks):
            callback()

    def drop_connection(self) -> None:
        self.connected = False
        self.notify()

    async def connect(self) -> None:
        self.connect_calls += 1
        if self.fail_connect_attempts > 0:
            self.fail_connect_attempts -= 1
            self.connected = False
            raise RuntimeError("connect failed")
        self.connected = True

    async def authenticate(self) -> None:
        if not self.connected:
            raise RuntimeError("not connected")
        self.session_stale = False
        self.mech_status = self.status_after_reconnect
        self.notify()

    async def disconnect(self) -> None:
        self.disconnect_calls += 1
        self.connected = False
        self.session_stale = False
        self.notify()


class SesameCoordinatorReconnectTests(IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.hass = FakeHass()
        self.device = FakeSesameDevice(_status(locked=False))
        self.coordinator = SesameCoordinator(
            cast(Any, self.hass),
            cast(Any, FakeConfigEntry()),
            cast(Any, self.device),
        )
        self.listener_calls = 0
        self.coordinator.async_add_listener(self._on_update)
        self.coordinator.async_set_updated_data(self.coordinator._current_state)

    def _on_update(self) -> None:
        self.listener_calls += 1

    async def _wait_for_reconnect(self) -> None:
        task = self.coordinator._reconnect_task
        self.assertIsNotNone(task)
        assert task is not None
        await asyncio.wait_for(task, timeout=1)

    async def test_disconnect_marks_unavailable_and_reconnects_with_fresh_state(
        self,
    ) -> None:
        self.device.status_after_reconnect = _status(locked=True)
        initial_calls = self.listener_calls

        with patch(
            "custom_components.sesame_ble.coordinator.RECONNECT_INITIAL_DELAY", 0
        ):
            self.device.drop_connection()
            self.assertFalse(self.coordinator.last_update_success)
            await self._wait_for_reconnect()

        self.assertTrue(self.coordinator.last_update_success)
        self.assertGreater(self.listener_calls, initial_calls)
        self.assertEqual(self.device.connect_calls, 1)
        data = self.coordinator.data
        assert data is not None and data.mech_status is not None
        self.assertTrue(data.mech_status.isLocked())

    async def test_stale_session_disconnects_then_reconnects(self) -> None:
        self.device.status_after_reconnect = _status(locked=True)

        with patch(
            "custom_components.sesame_ble.coordinator.RECONNECT_INITIAL_DELAY", 0
        ):
            self.device.session_stale = True
            self.device.notify()
            self.assertFalse(self.coordinator.last_update_success)
            await self._wait_for_reconnect()

        self.assertEqual(self.device.disconnect_calls, 1)
        self.assertEqual(self.device.connect_calls, 1)
        self.assertTrue(self.coordinator.is_connected)
        data = self.coordinator.data
        assert data is not None and data.mech_status is not None
        self.assertTrue(data.mech_status.isLocked())

    async def test_reconnect_retries_until_success(self) -> None:
        self.device.status_after_reconnect = _status(locked=True)
        self.device.fail_connect_attempts = 2

        with patch(
            "custom_components.sesame_ble.coordinator.RECONNECT_INITIAL_DELAY", 0
        ):
            self.device.drop_connection()
            await self._wait_for_reconnect()

        self.assertEqual(self.device.connect_calls, 3)
        self.assertTrue(self.coordinator.last_update_success)
        data = self.coordinator.data
        assert data is not None and data.mech_status is not None
        self.assertTrue(data.mech_status.isLocked())

    async def test_shutdown_cancels_pending_reconnect(self) -> None:
        with patch(
            "custom_components.sesame_ble.coordinator.RECONNECT_INITIAL_DELAY", 60
        ):
            self.device.drop_connection()
            task = self.coordinator._reconnect_task
            self.assertIsNotNone(task)
            assert task is not None
            await asyncio.sleep(0)
            await self.coordinator.shutdown()

            with self.assertRaises(asyncio.CancelledError):
                await task

            self.assertIsNone(self.coordinator._reconnect_task)
