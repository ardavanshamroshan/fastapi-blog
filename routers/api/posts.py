from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.providers.services import CurrentUser, get_post_service
from app.schemas.post import PostCreate, PostResponse, PostUpdate
from app.services.post_service import PostService

router = APIRouter(prefix='/api/posts', tags=['posts'])


"""
name: api.posts.index,
description: Get all posts,
path: /api/posts,
method: GET,
response_model: list[PostResponse],
status_code: 200,
"""


@router.get(path='/', response_model=list[PostResponse], name='api.posts.index')
async def index(post_service: Annotated[PostService, Depends(get_post_service)]):
    return await post_service.list_posts()


"""
name: api.posts.show,
description: Get a post by id,
path: /api/posts/{post_id},
method: GET,
response_model: PostResponse,
status_code: 200,
"""


@router.get(path='/{post_id}', response_model=PostResponse, name='api.posts.show')
async def show(post_id: int, post_service: Annotated[PostService, Depends(get_post_service)]):
    return await post_service.get_post(post_id)


"""
name: api.posts.store,
description: Create a new post,
path: /api/posts,
method: POST,
response_model: PostResponse,
status_code: 201,
"""


@router.post(path='/', response_model=PostResponse, status_code=status.HTTP_201_CREATED, name='api.posts.store')
async def store(post: PostCreate, user: CurrentUser, post_service: Annotated[PostService, Depends(get_post_service)]):
    return await post_service.create_post(post, user)


"""
name: api.posts.update,
description: Update a post,
path: /api/posts/{post_id},
method: PUT,
response_model: PostResponse,
status_code: 200,
"""


@router.put(path='/{post_id}', response_model=PostResponse, name='api.posts.update')
async def update(post_id: int, post: PostUpdate, user: CurrentUser, post_service: Annotated[PostService, Depends(get_post_service)]):
    return await post_service.update_post(post_id, post, user)


"""
name: api.posts.update.partial,
description: Update a post partially,
path: /api/posts/partial/{post_id},
method: PATCH,
response_model: PostResponse,
status_code: 200,
"""


@router.patch(path='/partial/{post_id}', response_model=PostResponse, name='api.posts.update.partial')
async def update_partial(post_id: int, post: PostUpdate, user: CurrentUser, post_service: Annotated[PostService, Depends(get_post_service)]):
    return await post_service.update_post_partial(post_id, post, user)


"""
name: api.posts.delete,
description: Delete a post,
path: /api/posts/{post_id},
method: DELETE,
status_code: 204,
"""


@router.delete(path='/{post_id}', status_code=status.HTTP_204_NO_CONTENT, name='api.posts.delete')
async def delete(post_id: int, user: CurrentUser, post_service: Annotated[PostService, Depends(get_post_service)]):
    await post_service.delete_post(post_id, user)
