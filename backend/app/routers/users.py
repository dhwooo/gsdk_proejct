from fastapi import APIRouter
from pydantic import BaseModel

from drivers.factory import get_device_driver

router = APIRouter(prefix="/api/users", tags=["users"])


class CreateUserRequest(BaseModel):
    user_id: str
    name: str


@router.get("")
async def list_users():
    users = await get_device_driver().list_users()
    return {"users": [u.model_dump() for u in users]}


@router.post("", status_code=201)
async def create_user(req: CreateUserRequest):
    user = await get_device_driver().create_user(req.user_id, req.name)
    return user.model_dump()


@router.get("/{user_id}")
async def get_user(user_id: str):
    user = await get_device_driver().get_user(user_id)
    return user.model_dump()


@router.delete("/{user_id}", status_code=204)
async def delete_user(user_id: str):
    await get_device_driver().delete_user(user_id)
