from prometheus_fastapi_instrumentator import Instrumentator
from fastapi import FastAPI
from pydantic import BaseModel

from llm import chat

app = FastAPI(title="agent-ops")
Instrumentator().instrument(app).expose(app, endpoint="/metrics", include_in_schema=False)


class Question(BaseModel):
    task: str


@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "agent-ops"}


@app.post("/run")
async def run(q: Question):
    answer = await chat(
        "You are an SRE assistant. Explain likely causes and give concrete next steps. Be concise.",
        q.task,
    )
    return {"agent": "ops", "output": answer}