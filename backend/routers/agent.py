from typing import Any

import httpx
from fastapi import APIRouter, Depends, HTTPException, status

from ..models import AgentInvokeRequest, AgentInvokeResponse
from ..storage import decrypt_secret_value, get_capability, get_secret
from ..utils import verify_agent_api_key


router = APIRouter()


async def _invoke_openai(api_key: str, payload: dict) -> Any:
    """Very small OpenAI proxy.

    For now this assumes the `provider_payload` already matches the
    OpenAI Chat Completions API payload.
    """

    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(url, json=payload, headers=headers)
        if resp.status_code >= 400:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Provider error: {resp.status_code} {resp.text}",
            )
        return resp.json()


@router.post("/invoke", response_model=AgentInvokeResponse)
async def invoke_capability(
    payload: AgentInvokeRequest,
    api_key: str = Depends(verify_agent_api_key),
) -> AgentInvokeResponse:
    cap = get_capability(payload.capability_id)
    if not cap:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Capability not found")

    secret = get_secret(cap.secret_id)
    if not secret:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Secret missing for capability")

    api_token = decrypt_secret_value(secret)

    # For now we support only provider="openai"
    if secret.provider != "openai":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported provider")

    result = await _invoke_openai(api_token, payload.provider_payload)
    return AgentInvokeResponse(provider=secret.provider, capability_id=payload.capability_id, result=result)
