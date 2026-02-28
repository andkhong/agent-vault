from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


# --- Persistence models ---


@dataclass
class SecretRecord:
    id: str
    provider: str
    description: str
    created_at: datetime
    updated_at: datetime
    encrypted_value: str  # ciphertext (base64/str)


@dataclass
class CapabilityRecord:
    id: str
    name: str
    secret_id: str
    allowed_models: Optional[List[str]]
    allowed_devices: Optional[List[str]]
    allowed_agents: Optional[List[str]]
    created_at: datetime
    updated_at: datetime


# --- API schemas ---


class SecretCreate(BaseModel):
    id: str = Field(..., description="Stable secret identifier")
    provider: str = Field(..., description="e.g. openai, elevenlabs")
    description: str = Field("", description="Human-friendly description")
    value: str = Field(..., description="Raw secret value (API key, token, etc.)")


class SecretRedacted(BaseModel):
    id: str
    provider: str
    description: str
    created_at: datetime
    updated_at: datetime


class CapabilityCreate(BaseModel):
    id: str = Field(..., description="Capability id used by agents, e.g. openai-text-alpha")
    name: str = Field(..., description="Human-friendly name")
    secret_id: str = Field(..., description="Underlying secret id")
    allowed_models: Optional[List[str]] = None
    allowed_devices: Optional[List[str]] = None
    allowed_agents: Optional[List[str]] = None


class CapabilityInfo(BaseModel):
    id: str
    name: str
    secret_id: str
    allowed_models: Optional[List[str]] = None
    allowed_devices: Optional[List[str]] = None
    allowed_agents: Optional[List[str]] = None
    created_at: datetime
    updated_at: datetime


class AgentInvokeRequest(BaseModel):
    capability_id: str
    provider_payload: Dict[str, Any]


class AgentInvokeResponse(BaseModel):
    provider: str
    capability_id: str
    result: Any


class ErrorResponse(BaseModel):
    detail: str
