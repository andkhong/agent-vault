# Agent Vault – High-Level Design

## Goals

- Central encrypted store for secrets (API keys, tokens).
- Capability-based access for AI agents, not raw secret access.
- Cross-machine usage: agents on other hosts reach the vault over TLS/mTLS.
- Integrate naturally with OpenClaw's device identity model.

## Core Concepts

- **Secret**: Encrypted value + metadata (provider, description, created_at, last_used_at).
- **Capability**: Named handle that maps to one secret + policy (allowed models, rate limits, allowed devices/agents).
- **Device**: A machine identity (id + public key) representing a gateway/node.
- **Agent**: A logical agent run under a device; used for per-agent policy.

## API Overview

### Admin (for you only)
- `POST /admin/secrets` – create/update secrets.
- `GET /admin/secrets` – list redacted metadata.
- `POST /admin/capabilities` – define capabilities (bind secret + policy).
- `GET /admin/audit` – see usage.

### Agent
- `POST /agent/invoke` – core call:
  - Auth via device identity (later mTLS or signed nonce).
  - Body: `{ capability_id, provider_payload }`.
  - Vault resolves secret + policy and calls provider (OpenAI, etc.), returns only provider response.

Raw secrets are **never** returned on agent APIs.
