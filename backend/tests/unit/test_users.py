import pytest

from drivers.base import AlreadyExistsError, NotFoundError

pytestmark = pytest.mark.user


async def test_create_and_get_user(device):
    user = await device.create_user("1001", "홍길동")
    assert user.user_id == "1001"
    fetched = await device.get_user("1001")
    assert fetched.name == "홍길동"


async def test_list_users(device):
    await device.create_user("1001", "홍길동")
    await device.create_user("1002", "김철수")
    users = await device.list_users()
    assert {u.user_id for u in users} == {"1001", "1002"}


async def test_delete_user(device):
    await device.create_user("1001", "홍길동")
    await device.delete_user("1001")
    assert await device.list_users() == []


async def test_get_missing_user_raises(device):
    with pytest.raises(NotFoundError):
        await device.get_user("nope")


async def test_duplicate_user_raises(device):
    await device.create_user("1001", "홍길동")
    with pytest.raises(AlreadyExistsError):
        await device.create_user("1001", "다른이름")
