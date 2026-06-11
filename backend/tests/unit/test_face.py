import pytest

from drivers.base import AuthEventType, NotFoundError

pytestmark = pytest.mark.face


async def test_scan_face_returns_template_id(device):
    template_id = await device.scan_face()
    assert template_id.startswith("FACE-")


async def test_enroll_face(device):
    await device.create_user("1001", "홍길동")
    user = await device.enroll_face("1001")
    assert user.has_face is True


async def test_enroll_face_unknown_user_raises(device):
    with pytest.raises(NotFoundError):
        await device.enroll_face("nope")


async def test_delete_face(device):
    await device.create_user("1001", "홍길동")
    await device.enroll_face("1001")
    user = await device.delete_face("1001")
    assert user.has_face is False


async def test_face_auth_success(device):
    await device.create_user("1001", "홍길동")
    await device.enroll_face("1001")
    event = await device.simulate_face_auth("1001")
    assert event.type == AuthEventType.AUTH_SUCCESS_FACE
    assert event.user_id == "1001"


async def test_face_auth_fail_without_enrollment(device):
    await device.create_user("1001", "홍길동")  # 얼굴 미등록
    event = await device.simulate_face_auth("1001")
    assert event.type == AuthEventType.AUTH_FAIL_FACE
    assert event.user_id is None
