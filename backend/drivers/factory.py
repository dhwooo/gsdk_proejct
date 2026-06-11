"""env 기반 driver 싱글턴. API 핸들러와 pytest fixture가 공용으로 사용한다.

DEVICE_DRIVER=mock|gsdk, BIOSTAR_DRIVER=mock|real (기본 mock)
2단계에서 gsdk/biostar 구현체가 추가되면 여기 분기만 늘어난다.
"""
import os
from typing import Optional

from drivers.base import BioStarClient, DeviceDriver
from drivers.events import EventBus
from drivers.mock.device import MockDeviceDriver
from drivers.mock.store import MockStore

_store = MockStore()
_bus = EventBus()
_device: Optional[DeviceDriver] = None
_biostar: Optional[BioStarClient] = None


def get_event_bus() -> EventBus:
    return _bus


def get_device_driver() -> DeviceDriver:
    global _device
    if _device is None:
        kind = os.getenv("DEVICE_DRIVER", "mock")
        if kind == "mock":
            _device = MockDeviceDriver(_store, _bus)
        else:
            raise NotImplementedError(f"DEVICE_DRIVER={kind} 미구현 (2단계: gsdk)")
    return _device


def get_biostar_client() -> BioStarClient:
    global _biostar
    if _biostar is None:
        kind = os.getenv("BIOSTAR_DRIVER", "mock")
        if kind == "mock":
            from drivers.mock.biostar import MockBioStarClient  # Task 6에서 생성

            _biostar = MockBioStarClient(_store)
        else:
            raise NotImplementedError(f"BIOSTAR_DRIVER={kind} 미구현 (2단계: BioStar 2 API)")
    return _biostar
