from datetime import datetime
from typing import Annotated

from fastapi import Form
from pydantic import BaseModel, ConfigDict, Field

from app.schemas.user import UserPublicResponse


class PostBase(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=1, max_length=1000)


class PostCreate(PostBase):
    @classmethod
    def as_form(
        cls,
        title: Annotated[str, Form()],
        content: Annotated[str, Form()],
    ) -> PostCreate:
        return cls(title=title, content=content)


class PostUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=100)
    content: str | None = Field(default=None, min_length=1, max_length=1000)

    @classmethod
    def as_form(
        cls,
        title: Annotated[str, Form()],
        content: Annotated[str, Form()],
    ) -> PostUpdate:
        return cls(title=title, content=content)


class PostResponse(PostBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    date_created: datetime
    date_updated: datetime
    author: UserPublicResponse
