"""
Authentication endpoints: login, token refresh, MFA.
Delegates actual token issuance / verification to security/auth.py.
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from security.auth import authenticate_user, create_access_token, create_refresh_token

router = APIRouter()


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest):
    user = authenticate_user(payload.email, payload.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return TokenResponse(
        access_token=create_access_token(user),
        refresh_token=create_refresh_token(user),
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh(refresh_token: str):
    # TODO: validate refresh token, rotate it, and issue a new access token
    raise HTTPException(status_code=501, detail="Not implemented yet")
