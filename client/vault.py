from __future__ import annotations

from typing import Any, Dict

import httpx


class AgentVaultClient:
    """Minimal client wrapper for agents.

    Example:

        client = AgentVaultClient(base_url="http://localhost:8000", api_key="agent-key")
        resp = client.invoke("openai-text-alpha", {"model": "gpt-4.1-mini", "messages": [...]})
    """

    def __init__(self, base_url: str, api_key: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key

    def invoke(self, capability_id: str, provider_payload: Dict[str, Any]) -> Any:
        url = f"{self.base_url}/agent/invoke"
        headers = {"X-API-Key": self.api_key}
        body = {"capability_id": capability_id, "provider_payload": provider_payload}
        resp = httpx.post(url, json=body, headers=headers, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        return data["result"]
