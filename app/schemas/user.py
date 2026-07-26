from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

"""User request schemas"""


class UserBase(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    email: EmailStr = Field(max_length=120)

    @field_validator("username", "email", mode="before")
    @classmethod
    def normalize_identity(cls, value: Any) -> Any:
        if value is None or not isinstance(value, str):
            return value
        return value.strip().lower()


class UserCreate(UserBase):
    """User creation schema, password is required and must be between 8 and 16 characters"""
    password: str = Field(min_length=8, max_length=16)


class UserUpdate(UserBase):
    username: str | None = Field(default=None, min_length=1, max_length=50)
    email: EmailStr | None = Field(default=None, max_length=120)
    image_file: str | None = Field(default=None)


"""User response schemas"""


class Token(BaseModel):
    access_token: str
    token_type: str


class UserPublicResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    image_file: str | None = None
    image_path: str
    date_created: datetime
    date_updated: datetime


class UserResponse(UserPublicResponse):
    email: EmailStr
