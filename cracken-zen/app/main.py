import os
from typing import Any

import httpx
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

APP_NAME = "CrackenZen"
PROVIDER_BASE_URL = os.getenv("PROVIDER_BASE_URL", "").rstrip("/")
PROVIDER_API_KEY = os.getenv("PROVIDER_API_KEY", "")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "")
CRACKENZEN_API_KEY = os.getenv("CRACKENZEN_API_KEY", "")

app = FastAPI(
    title="CrackenZen API",
    version="0.1.0",
    description="Central model gateway for CrackenChat and VibeCracken.",
)

# Restrict this list to deployed frontend origins before production.
allowed_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5500").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


class ChatRequest(BaseModel):
    model: str | None = None
    messages: list[dict[str, Any]] = Field(min_length=1)
    temperature: float | None = Field(default=None, ge=0, le=2)
    max_tokens: int | None = Field(default=None, ge=1)


def verify_gateway_key(authorization: str | None) -> None:
    if not CRACKENZEN_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="CrackenZen is not configured: set CRACKENZEN_API_KEY.",
        )
    expected = f"Bearer {CRACKENZEN_API_KEY}"
    if authorization != expected:
        raise HTTPException(status_code=401, detail="Invalid or missing API key.")


@app.get("/")
async def root():
    return {"name": APP_NAME, "version": "0.1.0", "docs": "/docs"}


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": APP_NAME,
        "provider_configured": bool(PROVIDER_BASE_URL and PROVIDER_API_KEY),
        "default_model_configured": bool(DEFAULT_MODEL),
    }


@app.get("/v1/models")
async def list_models(authorization: str | None = Header(default=None)):
    verify_gateway_key(authorization)
    if not (PROVIDER_BASE_URL and PROVIDER_API_KEY):
        return {"object": "list", "data": []}
    if not DEFAULT_MODEL:
        return {"object": "list", "data": []}
    return {
        "object": "list",
        "data": [{"id": DEFAULT_MODEL, "object": "model", "owned_by": "provider"}],
    }


@app.post("/v1/chat/completions")
async def chat_completions(
    body: ChatRequest,
    authorization: str | None = Header(default=None),
):
    verify_gateway_key(authorization)

    if not PROVIDER_BASE_URL or not PROVIDER_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="No model provider configured. Set PROVIDER_BASE_URL and PROVIDER_API_KEY.",
        )

    model = body.model or DEFAULT_MODEL
    if not model:
        raise HTTPException(status_code=400, detail="No model selected and DEFAULT_MODEL is empty.")

    payload = body.model_dump(exclude_none=True)
    payload["model"] = model
    headers = {"Authorization": f"Bearer {PROVIDER_API_KEY}"}

    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(120.0)) as client:
            response = await client.post(
                f"{PROVIDER_BASE_URL}/chat/completions",
                json=payload,
                headers=headers,
            )
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Model provider timed out.")
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Could not reach model provider.")

    if response.is_error:
        detail = response.text[:2000]
        raise HTTPException(status_code=response.status_code, detail=detail)

    return response.json()
