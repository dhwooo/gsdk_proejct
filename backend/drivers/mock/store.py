"""mock driver들이 공유하는 in-memory 저장소.

MockDeviceDriver(가짜 G-SDK)와 MockBioStarClient(가짜 BioStar)가 같은 저장소를
바라보므로 'G-SDK로 등록 → BioStar로 조회' 흐름이 mock에서도 일관되게 동작한다.
"""
from drivers.base import User


class MockStore:
    def __init__(self) -> None:
        self.users: dict[str, User] = {}

    def reset(self) -> None:
        self.users.clear()
