import pytest

from drivers.base import AuthEventType, NotFoundError

pytestmark = pytest.mark.card


async def test_scan_card_returns_card_id(device):
    card_id = await device.scan_card()
    assert card_id.startswith("CARD-")


async def test_enroll_card(device):
    await device.create_user("1001", "홍길동")
    user = await device.enroll_card("1001", "CARD-0001")
    assert "CARD-0001" in user.card_ids


async def test_enroll_card_unknown_user_raises(device):
    with pytest.raises(NotFoundError):
        await device.enroll_card("nope", "CARD-0001")


async def test_delete_card(device):
    await device.create_user("1001", "홍길동")
    await device.enroll_card("1001", "CARD-0001")
    user = await device.delete_card("1001", "CARD-0001")
    assert user.card_ids == []


async def test_delete_unknown_card_raises(device):
    await device.create_user("1001", "홍길동")
    with pytest.raises(NotFoundError):
        await device.delete_card("1001", "CARD-9999")


async def test_card_auth_success(device):
    """등록된 카드 태깅 → AUTH_SUCCESS_CARD 이벤트."""
    await device.create_user("1001", "홍길동")
    await device.enroll_card("1001", "CARD-0001")
    event = await device.simulate_card_tag("CARD-0001")
    assert event.type == AuthEventType.AUTH_SUCCESS_CARD
    assert event.user_id == "1001"


async def test_card_auth_fail_unregistered(device):
    """미등록 카드 태깅 → AUTH_FAIL_CARD 이벤트."""
    event = await device.simulate_card_tag("CARD-9999")
    assert event.type == AuthEventType.AUTH_FAIL_CARD
    assert event.user_id is None


async def test_card_auth_event_recorded_in_history(device):
    await device.simulate_card_tag("CARD-9999")
    history = device._bus.history  # mock 내부 확인용
    assert len(history) == 1
