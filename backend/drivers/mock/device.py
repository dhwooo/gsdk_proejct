from datetime import datetime, timezone
from itertools import count
from typing import AsyncIterator

from drivers.base import (
    AlreadyExistsError,
    AuthEvent,
    AuthEventType,
    DeviceDriver,
    DeviceInfo,
    NotFoundError,
    User,
)
from drivers.events import EventBus
from drivers.mock.store import MockStore


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class MockDeviceDriver(DeviceDriver):
    """가짜 장치. in-memory 상태로 실제 장치와 같은 흐름을 재현한다."""

    mode = "mock"
    DEVICE_ID = "MOCK-001"

    def __init__(self, store: MockStore, bus: EventBus) -> None:
        self._store = store
        self._bus = bus
        self._card_seq = count(1)
        self._face_seq = count(1)

    def reset(self) -> None:
        self._store.reset()
        self._bus.reset()
        self._card_seq = count(1)
        self._face_seq = count(1)

    async def get_info(self) -> DeviceInfo:
        return DeviceInfo(
            device_id=self.DEVICE_ID,
            name="Mock Device",
            model="BioStation 3 (Mock)",
            firmware="1.0.0-mock",
            connected=True,
        )

    # ---- users
    async def list_users(self) -> list[User]:
        return list(self._store.users.values())

    async def get_user(self, user_id: str) -> User:
        user = self._store.users.get(user_id)
        if user is None:
            raise NotFoundError(f"사용자 없음: {user_id}")
        return user

    async def create_user(self, user_id: str, name: str) -> User:
        if user_id in self._store.users:
            raise AlreadyExistsError(f"이미 존재하는 사용자: {user_id}")
        user = User(user_id=user_id, name=name)
        self._store.users[user_id] = user
        return user

    async def delete_user(self, user_id: str) -> None:
        if user_id not in self._store.users:
            raise NotFoundError(f"사용자 없음: {user_id}")
        del self._store.users[user_id]

    # ---- cards (Task 4에서 테스트)
    async def scan_card(self) -> str:
        return f"CARD-{next(self._card_seq):04d}"

    async def enroll_card(self, user_id: str, card_id: str) -> User:
        user = await self.get_user(user_id)
        if card_id not in user.card_ids:
            user.card_ids.append(card_id)
        return user

    async def delete_card(self, user_id: str, card_id: str) -> User:
        user = await self.get_user(user_id)
        if card_id not in user.card_ids:
            raise NotFoundError(f"등록되지 않은 카드: {card_id}")
        user.card_ids.remove(card_id)
        return user

    # ---- faces (Task 5에서 테스트)
    async def scan_face(self) -> str:
        return f"FACE-{next(self._face_seq):04d}"

    async def enroll_face(self, user_id: str) -> User:
        user = await self.get_user(user_id)
        user.has_face = True
        return user

    async def delete_face(self, user_id: str) -> User:
        user = await self.get_user(user_id)
        user.has_face = False
        return user

    # ---- events
    def subscribe(self) -> AsyncIterator[AuthEvent]:
        return self._bus.subscribe()

    async def simulate_card_tag(self, card_id: str) -> AuthEvent:
        owner = next(
            (u for u in self._store.users.values() if card_id in u.card_ids), None
        )
        event = AuthEvent(
            seq=self._bus.next_seq(),
            type=AuthEventType.AUTH_SUCCESS_CARD if owner else AuthEventType.AUTH_FAIL_CARD,
            device_id=self.DEVICE_ID,
            user_id=owner.user_id if owner else None,
            credential=card_id,
            timestamp=_now(),
        )
        self._bus.publish(event)
        return event

    async def simulate_face_auth(self, user_id: str) -> AuthEvent:
        user = self._store.users.get(user_id)
        matched = user is not None and user.has_face
        event = AuthEvent(
            seq=self._bus.next_seq(),
            type=AuthEventType.AUTH_SUCCESS_FACE if matched else AuthEventType.AUTH_FAIL_FACE,
            device_id=self.DEVICE_ID,
            user_id=user_id if matched else None,
            credential="face",
            timestamp=_now(),
        )
        self._bus.publish(event)
        return event
