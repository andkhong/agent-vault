from __future__ import annotations

import os

from fastapi import Depends, Header, HTTPException, status


def get_admin_api_key() -> str:
    key = os.getenv("AGENT_VAULT_ADMIN_API_KEY")
    if not key:
        raise RuntimeError("AGENT_VAULT_ADMIN_API_KEY is not set")
    return key


def get_agent_api_key() -> str:
    key = os.getenv("AGENT_VAULT_AGENT_API_KEY")
    if not key:
        raise RuntimeError("AGENT_VAULT_AGENT_API_KEY is not set")
    return key


async def verify_admin_api_key(x_api_key: str = Header(..., alias="X-API-Key")) -> str:
    expected = get_admin_api_key()
    if x_api_key != expected:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid admin API key")
    return x_api_key


async def verify_agent_api_key(x_api_key: str = Header(..., alias="X-API-Key")) -> str:
    expected = get_agent_api_key()
    if x_api_key != expected:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid agent API key")
    return x_api_key
