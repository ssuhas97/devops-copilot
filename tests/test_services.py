import importlib.util
import os
import sys
from pathlib import Path

# Make sure the agents run without a real LLM key.
os.environ["LLM_API_KEY"] = ""

from fastapi.testclient import TestClient  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def load(service: str):
    """Import services/<service>/main.py under a unique module name."""
    path = ROOT / "services" / service
    sys.path.insert(0, str(path))
    sys.modules.pop("llm", None)  # each agent has its own llm.py
    try:
        spec = importlib.util.spec_from_file_location(
            f"svc_{service.replace('-', '_')}", path / "main.py"
        )
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.remove(str(path))


gateway = load("gateway")
agent_ops = load("agent-ops")
agent_code = load("agent-code")


def test_pick_agent_routes_code_words():
    assert gateway.pick_agent("review this function for bugs") == "code"


def test_pick_agent_defaults_to_ops():
    assert gateway.pick_agent("why is my pod crashing?") == "ops"


def test_pick_agent_is_case_insensitive():
    assert gateway.pick_agent("REVIEW my COMMIT") == "code"


def test_gateway_healthz():
    r = TestClient(gateway.app).get("/healthz")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_gateway_exposes_metrics():
    c = TestClient(gateway.app)
    c.get("/healthz")
    r = c.get("/metrics")
    assert r.status_code == 200
    assert "http_requests_total" in r.text


def test_agents_healthz():
    for mod in (agent_ops, agent_code):
        r = TestClient(mod.app).get("/healthz")
        assert r.status_code == 200


def test_agent_ops_run_without_key_returns_placeholder():
    r = TestClient(agent_ops.app).post("/run", json={"task": "hello"})
    assert r.status_code == 200
    assert "no LLM_API_KEY set" in r.json()["output"]


def test_gateway_returns_502_when_agent_unreachable(monkeypatch):
    monkeypatch.setitem(gateway.AGENTS, "ops", "http://127.0.0.1:9")
    r = TestClient(gateway.app).post("/v1/tasks", json={"goal": "disk full"})
    assert r.status_code == 502