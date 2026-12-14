from prometheus_fastapi_instrumentator import Instrumentator
from fastapi import FastAPI
from pydantic import BaseModel

from llm import chat

app = FastAPI(title="agent-code")
Instrumentator().instrument(app).expose(app, endpoint="/metrics", include_in_schema=False)


class Question(BaseModel):
    task: str


@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "agent-code"}


@app.post("/run")
async def run(q: Question):
    answer = await chat(
        "You are a senior engineer doing code review. List bugs, risks and fixes. Be concise.",
        q.task,
    )
    return {"agent": "code", "output": answer}