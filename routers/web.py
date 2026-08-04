from typing import Annotated

from fastapi import APIRouter, Depends, File, Request, UploadFile
from fastapi.responses import RedirectResponse

from app.providers.services import (
    SessionUser,
    get_auth_service,
    get_image_service,
    get_post_service,
    get_user_service,
)
from app.schemas.auth import UserLogin
from app.schemas.post import PostCreate, PostUpdate
from app.schemas.user import PasswordChange, UserUpdate
from app.services.auth_service import AuthService
from app.services.image_service import ImageService
from app.services.post_service import PostService
from app.services.user_service import UserService
from config.config import set_flash, templates

router = APIRouter(include_in_schema=False)

"""
name: home.index,
description: Get the home page,
path: /,
method: GET,
response_model: None,
status_code: 200,
"""


@router.get('/', name='home.index')
async def home(
    request: Request,
    post_service: Annotated[PostService, Depends(get_post_service)],
):
    return templates.TemplateResponse(
        request=request,
        name='home.html',
        context={'posts': await post_service.list_posts()},
    )

"""
name: posts.index,
description: Get the posts index page,
path: /posts,
method: GET,
response_model: None,
status_code: 200,
"""


@router.get('/posts', name='posts.index')
async def index(
    request: Request,
    post_service: Annotated[PostService, Depends(get_post_service)],
):
    return templates.TemplateResponse(
        request=request,
        name='posts/index.html',
        context={'posts': await post_service.list_posts()},
    )


"""
name: posts.create,
description: Create a new post from the HTML form,
path: /posts/create,
method: POST,
"""


@router.post('/posts/create', name='posts.create')
async def create(
    request: Request,
    data: Annotated[PostCreate, Depends(PostCreate.as_form)],
    post_service: Annotated[PostService, Depends(get_post_service)],
    user: SessionUser,
):
    post = await post_service.create_post(data=data, user=user)
    set_flash(request, 'Post created successfully')
    return RedirectResponse(url=f'/posts/{post.id}', status_code=303)


"""
name: posts.show,
description: Get the post show page,
path: /posts/{post_id},
method: GET,
response_model: None,
status_code: 200,
"""


@router.get('/posts/{post_id}', name='posts.show')
async def show(
    request: Request,
    post_id: int,
    post_service: Annotated[PostService, Depends(get_post_service)],
):
    post = await post_service.get_post(post_id)
    return templates.TemplateResponse(
        request=request,
        name='posts/show.html',
        context={'post': post, 'title': post.title},
    )


"""
name: posts.update,
description: Update a post from the HTML form,
path: /posts/{post_id},
method: POST,
"""


@router.post('/posts/{post_id}', name='posts.update')
async def update(
    request: Request,
    post_id: int,
    data: Annotated[PostUpdate, Depends(PostUpdate.as_form)],
    post_service: Annotated[PostService, Depends(get_post_service)],
    user: SessionUser,
):
    post = await post_service.update_post(post_id=post_id, data=data, user=user)
    set_flash(request, 'Post updated successfully')
    return RedirectResponse(url=f'/posts/{post.id}', status_code=303)


"""
name: users.posts.index,
description: Get the user posts index page,
path: /users/{user_id}/posts,
method: GET,
response_model: None,
status_code: 200,
"""


@router.get('/users/{user_id:int}/posts', name='users.posts.index')
async def user_posts(
    request: Request,
    user_id: int,
    post_service: Annotated[PostService, Depends(get_post_service)],
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    author = await user_service.get_user(user_id)
    posts = await post_service.list_posts_for_user(user_id)

    return templates.TemplateResponse(
        request=request,
        name='posts/index.html',
        context={
            'posts': posts,
            'author': author,
        },
    )

"""
name: auth.login.index,
description: Get the login page,
path: /login,
method: GET,
response_model: None,
status_code: 200,
"""


@router.get('/login', name='auth.login.index')
async def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name='auth/login.html',
        context={'title': 'Log in'},
    )


"""
name: auth.login,
description: Store the login data,
path: /login,
method: POST,
response_model: None,
status_code: 200,
"""


@router.post('/login', name='auth.login')
async def login(request: Request, data: Annotated[UserLogin, Depends(UserLogin.as_form)], auth_service: Annotated[AuthService, Depends(get_auth_service)]):
    user = await auth_service.login_user_session(credentials=data.username, password=data.password)

    request.session.clear()
    request.session['user_id'] = user.id

    set_flash(request, f'Welcome, {user.username}!')
    return RedirectResponse(url="/", status_code=303)


"""
name: auth.register.index,
description: Get the register page,
path: /register,
method: GET,
response_model: None,
status_code: 200,
"""


@router.get('/register', name='auth.register.index')
async def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name='auth/register.html',
        context={'title': 'Sign up'},
    )


"""
name: auth.register,
description: Store the register data,
path: /register,
method: POST,
response_model: None,
status_code: 200,
"""


@router.post('/register', name='auth.register')
async def store(request: Request, auth_service: Annotated[AuthService, Depends(get_auth_service)]):
    await auth_service.register_user(request.form())

"""
name: auth.logout,
description: Logout the user,
path: /logout,
method: GET,
response_model: None,
status_code: 200,
"""


@router.get('/logout', name='auth.logout')
async def logout(request: Request):
    request.session.clear()
    set_flash(request, 'You have been logged out successfully!')
    return RedirectResponse(url="/", status_code=303)

"""
name: auth.profile,
description: Get the profile page,
path: /profile,
method: GET,
response_model: None,
status_code: 200,
"""


@router.get('/profile', name='auth.profile')
async def profile(request: Request, user: SessionUser):
    return templates.TemplateResponse(
        request=request,
        name='auth/profile.html',
        context={'user': user, 'title': 'Profile'},
    )


"""
name: auth.profile.update,
description: Update the profile,
path: /profile,
method: POST,
"""


@router.post('/profile', name='auth.profile.update')
async def update_profile(
    request: Request,
    user: SessionUser,
    data: Annotated[UserUpdate, Depends(UserUpdate.as_form)],
    user_service: Annotated[UserService, Depends(get_user_service)],
    image_service: Annotated[ImageService, Depends(get_image_service)],
    image_file: UploadFile | None = File(None),
):
    filename = None
    if image_file is not None and image_file.filename:
        filename = await image_service.save_avatar(image_file, user.id)

    await user_service.update_profile(user, data, image_file=filename)
    set_flash(request, 'Profile updated successfully')
    return RedirectResponse(url='/profile', status_code=303)


"""
name: auth.profile.password,
description: Change the profile password,
path: /profile/password,
method: POST,
"""


@router.post('/profile/password', name='auth.profile.password')
async def update_password(
    request: Request,
    user: SessionUser,
    data: Annotated[PasswordChange, Depends(PasswordChange.as_form)],
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    await user_service.change_password(user, data)
    set_flash(request, 'Password updated successfully')
    return RedirectResponse(url='/profile', status_code=303)


"""
name: auth.profile.delete,
description: Delete the account and all posts,
path: /profile/delete,
method: POST,
"""


@router.post('/profile/delete', name='auth.profile.delete')
async def delete_profile(
    request: Request,
    user: SessionUser,
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    await user_service.delete_account(user)
    request.session.clear()
    set_flash(request, 'Your account has been deleted')
    return RedirectResponse(url='/', status_code=303)
