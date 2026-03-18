"""Backend entry point (minimal)."""
from fastapi import FastAPI

app = FastAPI(title="myrealestateagent-backend")


@app.get("/healthz")
def healthz():
    return {"status": "ok"}
