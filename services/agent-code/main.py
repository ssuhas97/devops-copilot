from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="agent-code")


class Question(BaseModel):
    task: str


@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "agent-code"}


@app.post("/run")
def run(q: Question):
    # Placeholder: later this will review code using an AI model.
    return {"agent": "code", "output": f"Code review requested: {q.task}"}
