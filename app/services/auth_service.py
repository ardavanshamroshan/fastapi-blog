from fastapi.exceptions import HTTPException
from starlette import status

from app.models import User
from app.schemas.user import Token
from app.services.user_service import UserService
from config.auth import (
    create_access_token,
    verify_access_token,
    verify_password,
)


class AuthService:
    def __init__(self, user_service: UserService) -> None:
        self._user_service = user_service

    async def login_user(self, credentials: str, password: str) -> Token:
        """Login by username or email and return a token"""
        user = await self._user_service.get_by_credentials(credentials)

        if user is None or not verify_password(password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,  # prefer 401 over 422
                detail="Invalid credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return Token(
            access_token=create_access_token(data={"sub": str(user.id)}),
            token_type="Bearer"
        )

    async def logout_user(self, token: str) -> None:
        """
        Logout a user by invalidating the token.
        Note: With stateless JWT, logout is client-side; tokens are not stored server-side.
        To "logout", clients should simply discard the token. Consider implementing token
        blacklisting or storing invalidated tokens if you require true server-side logout.
        """
        user_id = verify_access_token(token=token)
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        # No token invalidation in stateless JWT. Consider notifying client to discard token.

    async def login_user_session(self, credentials: str, password: str) -> User:
        """Login a user by username or email and return a session"""
        user = await self._user_service.get_by_credentials(credentials)

        if user is None or not verify_password(password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return user

    async def get_current_user_from_session(self, user_id: int | None) -> User:
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated",
            )

        return await self._user_service.get_user(user_id=user_id)
