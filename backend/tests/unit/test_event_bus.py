import asyncio

from drivers.base import AuthEvent, AuthEventType
from drivers.events import EventBus


def _event(bus: EventBus) -> AuthEvent:
    return AuthEvent(
        seq=bus.next_seq(),
        type=AuthEventType.AUTH_FAIL_CARD,
        device_id="MOCK-001",
        credential="CARD-X",
        timestamp="2026-06-11T00:00:00+00:00",
    )


async def test_publish_reaches_subscriber():
    bus = EventBus()

    async def first_event():
        async for ev in bus.subscribe():
            return ev

    task = asyncio.create_task(first_event())
    await asyncio.sleep(0)  # 구독자 등록을 이벤트 루프에 양보
    event = _event(bus)
    bus.publish(event)
    received = await asyncio.wait_for(task, timeout=1)
    assert received.seq == event.seq


async def test_history_and_reset():
    bus = EventBus()
    bus.publish(_event(bus))
    assert len(bus.history) == 1
    bus.reset()
    assert bus.history == []
    assert bus.next_seq() == 1
