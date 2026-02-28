from fastapi import APIRouter

router = APIRouter()


@router.get("/secrets")
async def list_secrets() -> dict:
    # placeholder: will return redacted metadata only
    return {"secrets": []}
