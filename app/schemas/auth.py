# schema — own validation + normalize
from typing import Annotated, Any

from fastapi import Form
from pydantic import BaseModel, Field, field_validator


class UserLogin(BaseModel):
    username: str = Field(min_length=1, max_length=120)
    password: str = Field(min_length=8, max_length=16)

    @field_validator("username", mode="before")
    @classmethod
    def normalize_identity(cls, value: Any) -> Any:
        if isinstance(value, str):
            return value.strip().lower()
        return value

    @classmethod
    def as_form(
        cls,
        username: Annotated[str, Form()],
        password: Annotated[str, Form()],
    ) -> UserLogin:
        return cls(username=username, password=password)