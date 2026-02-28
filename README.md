# Agent Vault

A small, opinionated "Vault for AI agents":

- Central encrypted secret store (API keys, tokens).
- Capability-based access (e.g. `openai-text-alpha`, `elevenlabs-tts-yojimbo`).
- Agents call **capabilities**, never see raw secrets.
- Cross-machine: gateway/agents on other machines use a device identity to invoke providers through the vault.

This project is designed to integrate cleanly with OpenClaw:

- A local Vault service runs on a trusted machine.
- OpenClaw gateways/agents authenticate via signed device identity.
- Agents call `vault.invoke(capability, payload)` and receive provider responses only.

## Status

Early scaffold. Goals:

1. Backend service (FastAPI) with:
   - `/admin/*` for secret + capability management.
   - `/agent/invoke` for capability-based provider calls.
2. Encrypted storage for secrets.
3. Device + agent authentication.
4. Minimal client wrappers for OpenClaw agents.
