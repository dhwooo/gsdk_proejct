"""장치/BioStar 통신 추상화 계층.

mock(1단계) ↔ gsdk·biostar(2단계) 구현체가 이 인터페이스를 따른다.
API 핸들러와 pytest 스위트는 이 인터페이스에만 의존한다.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from enum import Enum
from typing import AsyncIterator, Optional

from pydantic import BaseModel


class DriverError(Exception):
    """드라이버 공통 예외 (통신 실패 등)."""


class NotFoundError(DriverError):
    """대상 없음 → API에서 404로 변환."""


class AlreadyExistsError(DriverError):
    """중복 생성 → API에서 409로 변환."""


class DeviceInfo(BaseModel):
    device_id: str
    name: str
    model: str
    firmware: str
    connected: bool


class User(BaseModel):
    user_id: str
    name: str
    card_ids: list[str] = []
    has_face: bool = False


class AuthEventType(str, Enum):
    AUTH_SUCCESS_CARD = "AUTH_SUCCESS_CARD"
    AUTH_FAIL_CARD = "AUTH_FAIL_CARD"
    AUTH_SUCCESS_FACE = "AUTH_SUCCESS_FACE"
    AUTH_FAIL_FACE = "AUTH_FAIL_FACE"


class AuthEvent(BaseModel):
    seq: int
    type: AuthEventType
    device_id: str
    user_id: Optional[str] = None
    credential: Optional[str] = None  # card_id 또는 "face"
    timestamp: str


class DeviceDriver(ABC):
    """장치(G-SDK) 추상화."""

    mode: str  # "mock" | "gsdk"

    @abstractmethod
    async def get_info(self) -> DeviceInfo: ...

    # ---- users
    @abstractmethod
    async def list_users(self) -> list[User]: ...

    @abstractmethod
    async def get_user(self, user_id: str) -> User: ...

    @abstractmethod
    async def create_user(self, user_id: str, name: str) -> User: ...

    @abstractmethod
    async def delete_user(self, user_id: str) -> None: ...

    # ---- cards
    @abstractmethod
    async def scan_card(self) -> str:
        """장치에서 카드 스캔 → card_id 반환. mock은 시퀀스 생성."""

    @abstractmethod
    async def enroll_card(self, user_id: str, card_id: str) -> User: ...

    @abstractmethod
    async def delete_card(self, user_id: str, card_id: str) -> User: ...

    # ---- faces
    @abstractmethod
    async def scan_face(self) -> str:
        """장치에서 얼굴 스캔 → 템플릿 ID 반환. mock은 시퀀스 생성."""

    @abstractmethod
    async def enroll_face(self, user_id: str) -> User: ...

    @abstractmethod
    async def delete_face(self, user_id: str) -> User: ...

    # ---- events
    @abstractmethod
    def subscribe(self) -> AsyncIterator[AuthEvent]: ...

    @abstractmethod
    async def simulate_card_tag(self, card_id: str) -> AuthEvent:
        """카드 인증 시도를 트리거. mock은 즉시 판정,
        2단계 real driver는 실제 태깅 대기(타임아웃) 방식으로 구현 예정."""

    @abstractmethod
    async def simulate_face_auth(self, user_id: str) -> AuthEvent:
        """얼굴 인증 시도를 트리거. simulate_card_tag와 동일한 원칙."""


class BioStarClient(ABC):
    """BioStar 2 API 추상화. 1단계는 조회만, 2단계에서 확장."""

    mode: str  # "mock" | "real"

    @abstractmethod
    async def list_users(self) -> list[User]: ...

    @abstractmethod
    async def get_user(self, user_id: str) -> User: ...
