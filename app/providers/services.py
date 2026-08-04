from typing import Annotated

from fastapi import Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from app.models import User
from app.providers.database import get_db
from app.repositories.post_repository import PostRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.services.image_service import ImageService
from app.services.post_service import PostService
from app.services.user_service import UserService
from config.auth import oauth2_scheme

DbSession = Annotated[AsyncSession, Depends(get_db)]

"""
This class is a provider of services for the application
it is used to get the repositories and services for the application.
for example, we can get the user service by calling get_user_service(db)
"""


def get_user_repository(db: DbSession) -> UserRepository:
    return UserRepository(db)


def get_post_repository(db: DbSession) -> PostRepository:
    return PostRepository(db)


def get_image_service() -> ImageService:
    return ImageService()


def get_user_service(
    repository: Annotated[UserRepository, Depends(get_user_repository)],
    image_service: Annotated[ImageService, Depends(get_image_service)],
) -> UserService:
    return UserService(repository, image_service)


def get_post_service(
    post_repository: Annotated[PostRepository, Depends(get_post_repository)],
    user_repository: Annotated[UserRepository, Depends(get_user_repository)],
) -> PostService:
    return PostService(post_repository, user_repository)


def get_auth_service(
    user_service: Annotated[UserService, Depends(get_user_service)],
) -> AuthService:
    return AuthService(user_service)


"""
This function is used to get the current user from the session
it is used to get the current user from the session.
for example, we can get the current user by calling get_current_user(request)
"""


async def require_session_user(request: Request) -> User:
    user = getattr(request.state, 'user', None)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_303_SEE_OTHER,
            headers={'Location': '/login'},
        )
    return user

SessionUser = Annotated[User, Depends(require_session_user)]

"""
This function is used to get the auth service for the application
it is used to get the auth service for the application.
for example, we can get the auth service by calling get_auth_service(user_service)
"""


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    user_service: Annotated[UserService, Depends(get_user_service)],
) -> User:
    return await user_service.get_current_user(token=token)

# Laravel: Auth::user() type-hint
CurrentUser = Annotated[User, Depends(get_current_user)]
