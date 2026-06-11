from drivers.base import BioStarClient, NotFoundError, User
from drivers.mock.store import MockStore


class MockBioStarClient(BioStarClient):
    """가짜 BioStar. MockDeviceDriver와 store를 공유한다."""

    mode = "mock"

    def __init__(self, store: MockStore) -> None:
        self._store = store

    async def list_users(self) -> list[User]:
        return list(self._store.users.values())

    async def get_user(self, user_id: str) -> User:
        user = self._store.users.get(user_id)
        if user is None:
            raise NotFoundError(f"BioStar 사용자 없음: {user_id}")
        return user
