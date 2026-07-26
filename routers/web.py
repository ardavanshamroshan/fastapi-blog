from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse

from app.providers.services import get_auth_service, get_post_service, get_user_service
from app.schemas.auth import UserLogin
from app.services.auth_service import AuthService
from app.services.post_service import PostService
from app.services.user_service import UserService
from config.config import templates

router = APIRouter(include_in_schema=False)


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


@router.get('/users/{user_id}/posts', name='users.posts.index')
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
    return RedirectResponse(url="/", status_code=303)