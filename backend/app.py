from fastapi import FastAPI

from .routers import admin, agent

app = FastAPI(title="Agent Vault", version="0.1.0")

app.include_router(admin.router, prefix="/admin", tags=["admin"])
app.include_router(agent.router, prefix="/agent", tags=["agent"])


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
