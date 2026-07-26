from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security.oauth2 import OAuth2PasswordRequestForm

from app.providers.services import get_auth_service
from app.schemas.user import Token
from app.services.auth_service import AuthService
from config.auth import oauth2_scheme

router = APIRouter(prefix="/api/auth", tags=["authentication"])



"""
name: api.auth.login,
description: Login a user,
path: /api/auth/login,
method: POST,
response_model: Token,
status_code: 200,
"""


@router.post(path="/login", response_model=Token, name="api.auth.login")
async def login(data: Annotated[OAuth2PasswordRequestForm, Depends()], auth_service: Annotated[AuthService, Depends(get_auth_service)]):
    return await auth_service.login_user(credentials=data.username, password=data.password)

@router.post(path='/logout', name='api.auth.logout')
async def logout(token: Annotated[str, Depends(oauth2_scheme)], auth_service: Annotated[AuthService, Depends(get_auth_service)]):
    return await auth_service.logout_user(token=token)