from fastapi import APIRouter

from drivers.factory import get_device_driver

router = APIRouter(prefix="/api/device", tags=["device"])


@router.get("/info")
async def device_info():
    driver = get_device_driver()
    info = await driver.get_info()
    return {"mode": driver.mode, "info": info.model_dump()}
