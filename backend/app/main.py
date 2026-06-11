from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.routers import cards, device, events, faces, menu, tests_runner, users
from drivers.base import AlreadyExistsError, DriverError, NotFoundError

app = FastAPI(title="G-SDK / BioStar 테스트 콘솔")


@app.exception_handler(NotFoundError)
async def not_found_handler(request: Request, exc: NotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(AlreadyExistsError)
async def conflict_handler(request: Request, exc: AlreadyExistsError):
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(DriverError)
async def driver_error_handler(request: Request, exc: DriverError):
    return JSONResponse(status_code=502, content={"detail": str(exc)})


@app.get("/api/health")
def health():
    return {"status": "ok"}


app.include_router(device.router)
app.include_router(users.router)
app.include_router(cards.router)
app.include_router(faces.router)
app.include_router(events.router)
app.include_router(menu.router)
app.include_router(tests_runner.router)
