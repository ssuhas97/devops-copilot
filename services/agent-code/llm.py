import os

import httpx

BASE = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
MODEL = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
KEY = os.getenv("LLM_API_KEY", "")


async def chat(system: str, user: str) -> str:
    if not KEY:
        return f"[no LLM_API_KEY set] {user}"
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(
            f"{BASE}/chat/completions",
            headers={"Authorization": f"Bearer {KEY}"},
            json={
                "model": MODEL,
                "temperature": 0.2,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            },
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]