from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.providers.services import get_post_service, get_user_service
from app.schemas.post import PostResponse
from app.schemas.user import (
    UserCreate,
    UserPublicResponse,
    UserResponse,
    UserUpdate,
)
from app.services.post_service import PostService
from app.services.user_service import UserService
from config.auth import oauth2_scheme

router = APIRouter(prefix="/api/users", tags=["users"])


"""
name: api.users.index,
description: Get all users,
path: /api/users,
method: GET,
response_model: list[UserResponse],
status_code: 200,
"""


@router.get(path="/", response_model=list[UserResponse], name="api.users.index")
async def index(user_service: Annotated[UserService, Depends(get_user_service)]):
    return await user_service.list_users()

"""
name: api.users.store,
description: Create a new user,
path: /api/users,
method: POST,
response_model: UserResponse,
status_code: 201,
"""


@router.post(path="/", response_model=UserResponse, status_code=status.HTTP_201_CREATED, name="api.users.store")
async def store(user: UserCreate, user_service: Annotated[UserService, Depends(get_user_service)]):
    return await user_service.create_user(user)


"""
name: api.users.me,
description: Get the current user,
path: /api/me,
method: GET,
response_model: UserResponse,
status_code: 200,
"""


@router.get(path="/me", response_model=UserResponse, name="api.users.me")
async def me(token: Annotated[str, Depends(oauth2_scheme)], user_service: Annotated[UserService, Depends(get_user_service)]):
    return await user_service.get_current_user(token=token)


"""
name: api.users.show,
description: Get a user by id,
path: /api/users/{user_id},
method: GET,
response_model: UserResponse,
status_code: 200,
"""


@router.get("/{user_id}", response_model=UserPublicResponse, name="api.users.show")
async def show(
    user_id: int,
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    return await user_service.get_user(user_id)


"""
name: api.users.posts,
description: Get all posts for a user,
path: /api/users/{user_id}/posts,
method: GET,
response_model: list[PostResponse],
status_code: 200,
"""


@router.get("/{user_id}/posts", response_model=list[PostResponse], name="api.users.posts")
async def posts(
    user_id: int,
    post_service: Annotated[PostService, Depends(get_post_service)],
):
    return await post_service.list_posts_for_user(user_id)


"""
name: api.users.update,
description: Update a user,
path: /api/users/{user_id},
method: PUT,
response_model: UserResponse,
status_code: 200,
"""


@router.put(path="/{user_id}", response_model=UserResponse, name="api.users.update")
async def update(user_id: int, user: UserUpdate, user_service: Annotated[UserService, Depends(get_user_service)]):
    return await user_service.update_user(user_id, user)


"""
name: api.users.update.partial,
description: Update a user partially,
path: /api/users/{user_id},
method: PATCH,
response_model: UserResponse,
status_code: 200,
"""


@router.patch(path="/{user_id}", response_model=UserResponse, name="api.users.update.partial")
async def update_partial(user_id: int, user: UserUpdate, user_service: Annotated[UserService, Depends(get_user_service)]):
    return await user_service.update_user_partial(user_id, user)


"""
name: api.users.delete,
description: Delete a user,
path: /api/users/{user_id},
method: DELETE,
status_code: 204,
"""


@router.delete(path="/{user_id}", status_code=status.HTTP_204_NO_CONTENT, name="api.users.delete")
async def delete(user_id: int, user_service: Annotated[UserService, Depends(get_user_service)]):
    await user_service.delete_user(user_id)
