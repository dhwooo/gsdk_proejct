import pytest

from drivers.base import NotFoundError


async def test_biostar_sees_gsdk_user(device, biostar):
    """G-SDK(mock)로 등록한 사용자가 BioStar(mock) 조회에도 보인다.

    2단계 gsdk ↔ biostar 연동 cross-check 테스트의 골격.
    """
    await device.create_user("1001", "홍길동")
    users = await biostar.list_users()
    assert any(u.user_id == "1001" for u in users)


async def test_biostar_get_user(device, biostar):
    await device.create_user("1001", "홍길동")
    user = await biostar.get_user("1001")
    assert user.name == "홍길동"


async def test_biostar_missing_user_raises(device, biostar):
    with pytest.raises(NotFoundError):
        await biostar.get_user("nope")
