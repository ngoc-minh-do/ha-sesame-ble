"""Tests for Sesame BLE device session handling."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any, cast
from unittest import IsolatedAsyncioTestCase, TestCase

from cryptography.exceptions import InvalidTag

from custom_components.sesame_ble.const import BleCommunicationType
from custom_components.sesame_ble.device import SesameDevice


def _device() -> SesameDevice:
    return SesameDevice(
        "AA:BB:CC:DD:EE:FF",
        "00" * 16,
        "00" * 64,
        "00",
        cast(Any, None),
    )


class SesameDeviceDisconnectTests(TestCase):
    def test_ignores_disconnect_from_superseded_client(self) -> None:
        device = _device()
        notifications = 0

        def on_update() -> None:
            nonlocal notifications
            notifications += 1

        device.add_update_callback(on_update)
        old_client = SimpleNamespace(is_connected=True)
        current_client = SimpleNamespace(is_connected=True)
        device._client = cast(Any, current_client)

        device._on_disconnect(cast(Any, old_client))
        self.assertEqual(notifications, 0)
        self.assertTrue(device.is_connected)

        device._on_disconnect(cast(Any, current_client))
        self.assertEqual(notifications, 1)


class SesameDeviceStaleNotifyTests(IsolatedAsyncioTestCase):
    async def test_invalid_tag_marks_session_stale_and_notifies_once(self) -> None:
        device = _device()
        notifications = 0

        def on_update() -> None:
            nonlocal notifications
            notifications += 1

        class FakeReceiver:
            def feed(self, data: bytes) -> tuple[BleCommunicationType, bytes]:
                return (BleCommunicationType.ciphertext, b"raw")

        class FakeCipher:
            def decrypt(self, data: bytes) -> bytes:
                raise InvalidTag

        device.add_update_callback(on_update)
        device._rx_buffer = cast(Any, FakeReceiver())
        device._cipher = cast(Any, FakeCipher())

        await device._on_notify(cast(Any, None), bytearray(b"x"))
        self.assertTrue(device.session_stale)
        self.assertEqual(notifications, 1)

        await device._on_notify(cast(Any, None), bytearray(b"x"))
        self.assertEqual(notifications, 1)
