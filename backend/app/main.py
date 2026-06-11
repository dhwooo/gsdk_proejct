from fastapi import FastAPI

app = FastAPI(title="G-SDK / BioStar 테스트 콘솔")


@app.get("/api/health")
def health():
    return {"status": "ok"}
