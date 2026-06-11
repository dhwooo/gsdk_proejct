from fastapi import APIRouter
from pydantic import BaseModel

from drivers.factory import get_device_driver

router = APIRouter(prefix="/api", tags=["cards"])


class EnrollCardRequest(BaseModel):
    card_id: str


@router.post("/cards/scan")
async def scan_card():
    return {"card_id": await get_device_driver().scan_card()}


@router.post("/users/{user_id}/cards", status_code=201)
async def enroll_card(user_id: str, req: EnrollCardRequest):
    user = await get_device_driver().enroll_card(user_id, req.card_id)
    return user.model_dump()


@router.delete("/users/{user_id}/cards/{card_id}")
async def delete_card(user_id: str, card_id: str):
    user = await get_device_driver().delete_card(user_id, card_id)
    return user.model_dump()
