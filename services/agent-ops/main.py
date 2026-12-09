from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="agent-ops")


class Question(BaseModel):
    task: str


@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "agent-ops"}


@app.post("/run")
def run(q: Question):
    # Placeholder: in a later step, this will ask an AI model.
    return {"agent": "ops", "output": f"You asked: {q.task}"}
