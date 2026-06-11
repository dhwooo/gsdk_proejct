from fastapi import APIRouter

from drivers.factory import get_device_driver

router = APIRouter(prefix="/api", tags=["faces"])


@router.post("/faces/scan")
async def scan_face():
    return {"template_id": await get_device_driver().scan_face()}


@router.post("/users/{user_id}/face", status_code=201)
async def enroll_face(user_id: str):
    user = await get_device_driver().enroll_face(user_id)
    return user.model_dump()


@router.delete("/users/{user_id}/face")
async def delete_face(user_id: str):
    user = await get_device_driver().delete_face(user_id)
    return user.model_dump()
