# Agent Vault

A small, opinionated "Vault for AI agents":

- Central encrypted secret store (API keys, tokens).
- Capability-based access (e.g. `openai-text-alpha`, `elevenlabs-tts-yojimbo`).
- Agents call **capabilities**, never see raw secrets.
- Cross-machine: gateway/agents on other machines use a device identity to invoke providers through the vault.

This project is designed to integrate cleanly with OpenClaw:

- A local Vault service runs on a trusted machine.
- OpenClaw gateways/agents authenticate via signed device identity (future work).
- Agents call `vault.invoke(capability, payload)` and receive provider responses only.

## Status

**MVP implemented**:

- FastAPI backend with:
  - `/health` – health probe.
  - `/admin/secrets` – list + create secrets (redacted responses, values never returned).
  - `/admin/capabilities` – list + create capabilities.
  - `/agent/invoke` – capability-based call to OpenAI's Chat Completions API.
- Encrypted storage using `cryptography.Fernet` and JSON files on disk.
- Basic auth:
  - `X-API-Key` header for admin endpoints (`AGENT_VAULT_ADMIN_API_KEY`).
  - `X-API-Key` header for agent endpoints (`AGENT_VAULT_AGENT_API_KEY`).
- Minimal Python client in `client/vault.py`.

This is still early and not production-hardened (no rate limiting, no mTLS, basic error handling only).

---

## Running Locally

### 1. Install dependencies

```bash
pip install fastapi uvicorn[standard] httpx cryptography
```

### 2. Set environment variables

```bash
# master key for encrypting secrets (keep this safe!)
export AGENT_VAULT_MASTER_KEY="$(python -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())')"

# simple API keys for local dev
export AGENT_VAULT_ADMIN_API_KEY="admin-dev-key"
export AGENT_VAULT_AGENT_API_KEY="agent-dev-key"

# optional: change data directory
# export AGENT_VAULT_DATA_DIR="/path/to/vault-data"
```

### 3. Run the server

```bash
uvicorn backend.app:app --reload --port 8000
```

Health check:

```bash
curl http://localhost:8000/health
```

---

## Using the Admin API

### Create a secret

```bash
curl -X POST "http://localhost:8000/admin/secrets" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $AGENT_VAULT_ADMIN_API_KEY" \
  -d '{
    "id": "openai-main",
    "provider": "openai",
    "description": "Primary OpenAI API key",
    "value": "sk-..."
  }'
```

The response is redacted and will **not** include the secret value.

### Create a capability

```bash
curl -X POST "http://localhost:8000/admin/capabilities" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $AGENT_VAULT_ADMIN_API_KEY" \
  -d '{
    "id": "openai-text-alpha",
    "name": "OpenAI text (alpha)",
    "secret_id": "openai-main",
    "allowed_models": ["gpt-4.1-mini"]
  }'
```

List secrets/capabilities:

```bash
curl -H "X-API-Key: $AGENT_VAULT_ADMIN_API_KEY" http://localhost:8000/admin/secrets
curl -H "X-API-Key: $AGENT_VAULT_ADMIN_API_KEY" http://localhost:8000/admin/capabilities
```

---

## Using the Agent API

Once you have a capability (e.g. `openai-text-alpha`), an agent can call:

```bash
curl -X POST "http://localhost:8000/agent/invoke" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $AGENT_VAULT_AGENT_API_KEY" \
  -d '{
    "capability_id": "openai-text-alpha",
    "provider_payload": {
      "model": "gpt-4.1-mini",
      "messages": [
        {"role": "user", "content": "Hello from Agent Vault"}
      ]
    }
  }'
```

Response shape:

```json
{
  "provider": "openai",
  "capability_id": "openai-text-alpha",
  "result": { "id": "...", "choices": [...] }
}
```

Note: the raw API key is never exposed on this endpoint.

---

## Python Client

```python
from client.vault import AgentVaultClient

client = AgentVaultClient(base_url="http://localhost:8000", api_key="agent-dev-key")

result = client.invoke(
    "openai-text-alpha",
    {
        "model": "gpt-4.1-mini",
        "messages": [
            {"role": "user", "content": "Hello from Agent Vault"},
        ],
    },
)

print(result)
```

---

## Next Steps

- Device + agent identity (OpenClaw gateway integration, mTLS or signed nonces).
- Per-capability rate limits and usage audit log.
- Additional providers (e.g. ElevenLabs, Anthropic, others).
- More robust persistence (SQLite/Postgres) and migrations.
