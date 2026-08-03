from pathlib import Path

from fastapi import Request
from fastapi.templating import Jinja2Templates
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class NotFoundError(Exception):
    def __init__(self, resource: str, identifier: int | str) -> None:
        self.resource = resource
        self.identifier = identifier
        super().__init__(f'{resource} {identifier} not found')


class ConflictError(Exception):
    def __init__(self, detail: str) -> None:
        self.detail = detail
        super().__init__(detail)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        extra='ignore',
    )

    app_name: str = Field(validation_alias='APP_NAME')
    secret_key: SecretStr = Field(validation_alias='SECRET_KEY')
    algorithm: str = Field(validation_alias='ALGORITHM', default='HS256')
    access_token_expire_minutes: int = Field(
        validation_alias='ACCESS_TOKEN_EXPIRE_MINUTES', default=30)
    database_url: str = Field(
        validation_alias='DATABASE_URL', default='sqlite:///./blog.db')
    static_url_prefix: str = Field(
        validation_alias='STATIC_URL_PREFIX', default='/static')
    storage_url_prefix: str = Field(
        validation_alias='STORAGE_URL_PREFIX', default='/media')
    templates_dir: Path = Field(
        validation_alias='TEMPLATES_DIR', default='templates')
    static_dir: Path = Field(validation_alias='STATIC_DIR', default='static')
    storage_dir: Path = Field(
        validation_alias='STORAGE_DIR', default='storage')


settings = Settings()
settings.templates_dir = BASE_DIR / settings.templates_dir
settings.static_dir = BASE_DIR / settings.static_dir
settings.storage_dir = BASE_DIR / settings.storage_dir


def set_flash(request: Request, message: str, type_: str = 'success') -> None:
    request.session['flash'] = {'message': message, 'type': type_}


def auth_context(request: Request) -> dict:
    flash = request.session.pop('flash', None)
    return {
        'user': getattr(request.state, 'user', None),
        'flash': flash,
    }


templates = Jinja2Templates(
    directory=str(settings.templates_dir),
    context_processors=[auth_context],
)
