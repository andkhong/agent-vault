from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status

from ..models import CapabilityCreate, CapabilityInfo, SecretCreate, SecretRedacted
from ..storage import (
    CapabilityRecord,
    SecretRecord,
    encrypt_secret_value,
    list_capabilities,
    list_secrets as storage_list_secrets,
    upsert_capability,
    upsert_secret,
)
from ..utils import get_admin_api_key, verify_admin_api_key


router = APIRouter()


@router.get("/secrets", response_model=List[SecretRedacted])
async def list_secrets(api_key: str = Depends(verify_admin_api_key)) -> List[SecretRedacted]:
    records = storage_list_secrets()
    return [
        SecretRedacted(
            id=s.id,
            provider=s.provider,
            description=s.description,
            created_at=s.created_at,
            updated_at=s.updated_at,
        )
        for s in records
    ]


@router.post("/secrets", response_model=SecretRedacted, status_code=status.HTTP_201_CREATED)
async def create_secret(payload: SecretCreate, api_key: str = Depends(verify_admin_api_key)) -> SecretRedacted:
    now = datetime.utcnow()
    encrypted_value = encrypt_secret_value(payload.value)
    record = SecretRecord(
        id=payload.id,
        provider=payload.provider,
        description=payload.description,
        created_at=now,
        updated_at=now,
        encrypted_value=encrypted_value,
    )
    upsert_secret(record)
    return SecretRedacted(
        id=record.id,
        provider=record.provider,
        description=record.description,
        created_at=record.created_at,
        updated_at=record.updated_at,
    )


@router.get("/capabilities", response_model=List[CapabilityInfo])
async def list_caps(api_key: str = Depends(verify_admin_api_key)) -> List[CapabilityInfo]:
    caps = list_capabilities()
    return [
        CapabilityInfo(
            id=c.id,
            name=c.name,
            secret_id=c.secret_id,
            allowed_models=c.allowed_models,
            allowed_devices=c.allowed_devices,
            allowed_agents=c.allowed_agents,
            created_at=c.created_at,
            updated_at=c.updated_at,
        )
        for c in caps
    ]


@router.post("/capabilities", response_model=CapabilityInfo, status_code=status.HTTP_201_CREATED)
async def create_capability(payload: CapabilityCreate, api_key: str = Depends(verify_admin_api_key)) -> CapabilityInfo:
    now = datetime.utcnow()
    record = CapabilityRecord(
        id=payload.id,
        name=payload.name,
        secret_id=payload.secret_id,
        allowed_models=payload.allowed_models,
        allowed_devices=payload.allowed_devices,
        allowed_agents=payload.allowed_agents,
        created_at=now,
        updated_at=now,
    )
    upsert_capability(record)
    return CapabilityInfo(
        id=record.id,
        name=record.name,
        secret_id=record.secret_id,
        allowed_models=record.allowed_models,
        allowed_devices=record.allowed_devices,
        allowed_agents=record.allowed_agents,
        created_at=record.created_at,
        updated_at=record.updated_at,
    )
