from prometheus_fastapi_instrumentator import Instrumentator
import os

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

AGENTS = {
    "ops": os.getenv("AGENT_OPS_URL", "http://agent-ops:8000"),
    "code": os.getenv("AGENT_CODE_URL", "http://agent-code:8000"),
}

app = FastAPI(title="gateway")
Instrumentator().instrument(app).expose(app, endpoint="/metrics", include_in_schema=False)


class Goal(BaseModel):
    goal: str


def pick_agent(goal: str) -> str:
    """Very simple routing by keywords. Later, an AI model will decide."""
    g = goal.lower()
    if any(k in g for k in ("code", "bug", "review", "function", "commit")):
        return "code"
    return "ops"


@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "gateway"}


@app.post("/v1/tasks")
async def create_task(g: Goal):
    agent = pick_agent(g.goal)
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(f"{AGENTS[agent]}/run", json={"task": g.goal})
            r.raise_for_status()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=502, detail=f"agent '{agent}' failed: {e}")
    return {"routed_to": agent, "result": r.json()}