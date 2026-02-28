from fastapi import APIRouter

router = APIRouter()


@router.post("/invoke")
async def invoke_capability(payload: dict) -> dict:
    # placeholder: later will route to a provider using an encrypted secret
    return {"status": "not_implemented", "echo": payload}
