from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from cryptography.fernet import Fernet, InvalidToken

from .models import CapabilityRecord, SecretRecord


DATA_DIR = Path(os.getenv("AGENT_VAULT_DATA_DIR", ".agent_vault_data"))
SECRETS_FILE = DATA_DIR / "secrets.json"
CAPS_FILE = DATA_DIR / "capabilities.json"


def _ensure_data_dir() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def _get_fernet() -> Fernet:
    key = os.getenv("AGENT_VAULT_MASTER_KEY")
    if not key:
        raise RuntimeError("AGENT_VAULT_MASTER_KEY is not set; cannot encrypt secrets")
    return Fernet(key.encode("utf-8"))


def _load_json(path: Path) -> Dict:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _write_json(path: Path, data: Dict) -> None:
    _ensure_data_dir()
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, sort_keys=True, default=str)
    tmp.replace(path)


# --- Secret operations ---


def upsert_secret(secret: SecretRecord) -> None:
    data = _load_json(SECRETS_FILE)
    data[secret.id] = {
        "id": secret.id,
        "provider": secret.provider,
        "description": secret.description,
        "created_at": secret.created_at.isoformat(),
        "updated_at": secret.updated_at.isoformat(),
        "encrypted_value": secret.encrypted_value,
    }
    _write_json(SECRETS_FILE, data)


def list_secrets() -> List[SecretRecord]:
    data = _load_json(SECRETS_FILE)
    records: List[SecretRecord] = []
    for item in data.values():
        records.append(
            SecretRecord(
                id=item["id"],
                provider=item["provider"],
                description=item.get("description", ""),
                created_at=datetime.fromisoformat(item["created_at"]),
                updated_at=datetime.fromisoformat(item["updated_at"]),
                encrypted_value=item["encrypted_value"],
            )
        )
    return records


def get_secret(secret_id: str) -> Optional[SecretRecord]:
    data = _load_json(SECRETS_FILE)
    item = data.get(secret_id)
    if not item:
        return None
    return SecretRecord(
        id=item["id"],
        provider=item["provider"],
        description=item.get("description", ""),
        created_at=datetime.fromisoformat(item["created_at"]),
        updated_at=datetime.fromisoformat(item["updated_at"]),
        encrypted_value=item["encrypted_value"],
    )


def encrypt_secret_value(raw_value: str) -> str:
    f = _get_fernet()
    token = f.encrypt(raw_value.encode("utf-8"))
    return token.decode("utf-8")


def decrypt_secret_value(secret: SecretRecord) -> str:
    f = _get_fernet()
    try:
        value = f.decrypt(secret.encrypted_value.encode("utf-8"))
    except InvalidToken as exc:
        raise RuntimeError("Failed to decrypt secret value") from exc
    return value.decode("utf-8")


# --- Capability operations ---


def upsert_capability(cap: CapabilityRecord) -> None:
    data = _load_json(CAPS_FILE)
    data[cap.id] = {
        "id": cap.id,
        "name": cap.name,
        "secret_id": cap.secret_id,
        "allowed_models": cap.allowed_models,
        "allowed_devices": cap.allowed_devices,
        "allowed_agents": cap.allowed_agents,
        "created_at": cap.created_at.isoformat(),
        "updated_at": cap.updated_at.isoformat(),
    }
    _write_json(CAPS_FILE, data)


def list_capabilities() -> List[CapabilityRecord]:
    data = _load_json(CAPS_FILE)
    records: List[CapabilityRecord] = []
    for item in data.values():
        records.append(
            CapabilityRecord(
                id=item["id"],
                name=item["name"],
                secret_id=item["secret_id"],
                allowed_models=item.get("allowed_models"),
                allowed_devices=item.get("allowed_devices"),
                allowed_agents=item.get("allowed_agents"),
                created_at=datetime.fromisoformat(item["created_at"]),
                updated_at=datetime.fromisoformat(item["updated_at"]),
            )
        )
    return records


def get_capability(cap_id: str) -> Optional[CapabilityRecord]:
    data = _load_json(CAPS_FILE)
    item = data.get(cap_id)
    if not item:
        return None
    return CapabilityRecord(
        id=item["id"],
        name=item["name"],
        secret_id=item["secret_id"],
        allowed_models=item.get("allowed_models"),
        allowed_devices=item.get("allowed_devices"),
        allowed_agents=item.get("allowed_agents"),
        created_at=datetime.fromisoformat(item["created_at"]),
        updated_at=datetime.fromisoformat(item["updated_at"]),
    )
