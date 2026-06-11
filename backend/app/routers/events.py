import asyncio

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from drivers.factory import get_device_driver, get_event_bus

router = APIRouter(prefix="/api/events", tags=["events"])


@router.get("/stream")
async def stream():
    """SSE로 인증 이벤트를 실시간 전달. 프론트는 EventSource로 구독."""
    bus = get_event_bus()

    async def generate():
        queue = bus.attach()
        try:
            while True:
                try:
                    event = await asyncio.wait_for(queue.get(), timeout=15)
                    yield f"data: {event.model_dump_json()}\n\n"
                except asyncio.TimeoutError:
                    # keepalive — 끊긴 연결이면 여기서 예외로 정리됨
                    yield ": keepalive\n\n"
        finally:
            bus.detach(queue)

    return StreamingResponse(generate(), media_type="text/event-stream")


@router.get("/history")
def history():
    return {"events": [e.model_dump() for e in get_event_bus().history]}


class SimulateCardRequest(BaseModel):
    card_id: str


class SimulateFaceRequest(BaseModel):
    user_id: str


def _mock_only():
    driver = get_device_driver()
    if driver.mode != "mock":
        raise HTTPException(status_code=400, detail="simulate는 mock 모드에서만 사용 가능")
    return driver


@router.post("/simulate/card")
async def simulate_card(req: SimulateCardRequest):
    event = await _mock_only().simulate_card_tag(req.card_id)
    return event.model_dump()


@router.post("/simulate/face")
async def simulate_face(req: SimulateFaceRequest):
    event = await _mock_only().simulate_face_auth(req.user_id)
    return event.model_dump()
