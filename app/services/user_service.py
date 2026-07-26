from fastapi.exceptions import HTTPException
from starlette import status

from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import Token, UserCreate, UserUpdate
from config.auth import create_access_token, verify_access_token, verify_password
from config.config import ConflictError, NotFoundError


class UserService:
    def __init__(self, repository: UserRepository) -> None:
        self._repository = repository

    async def list_users(self) -> list[User]:
        """List all users"""
        users = await self._repository.get_all()
        return users

    async def get_user(self, user_id: int) -> User:
        user = await self._repository.get_by_id(user_id)
        if user is None:
            raise NotFoundError('User', user_id)
        return user

    async def create_user(self, data: UserCreate) -> User:
        existing_user = await self._repository.get_by_username_or_email(
            username=data.username,
            email=data.email,
        )

        if existing_user:
            raise ConflictError('Username or email already exists')

        return await self._repository.create(
            username=data.username,
            email=data.email,
            password=data.password,
        )

    async def update_user(self, user_id: int, data: UserUpdate) -> User:
        """Update a user"""

        user = await self.find_or_raise(user_id)
        if data.username is not None:
            await self.check_username_availability(data.username)
        if data.email is not None:
            await self.check_email_availability(data.email)

        return await self._repository.update(user, data)

    async def update_user_partial(self, user_id: int, data: UserUpdate) -> User:
        """Update a user partially"""

        user = await self.find_or_raise(user_id)
        if data.username is not None:
            await self.check_username_availability(data.username)
        if data.email is not None:
            await self.check_email_availability(data.email)

        return await self._repository.update_partial(user, data)

    async def find_or_raise(self, user_id: int) -> User:
        user = await self._repository.get_by_id(user_id)
        if user is None:
            raise NotFoundError('User', user_id)
        return user

    async def check_username_availability(
        self, username: str
    ) -> bool:
        """Check if the username is available"""

        existing_user = await self._repository.get_by_username_or_email(
            username=username,
            email=None,
        )

        return existing_user is None

    async def check_email_availability(
        self, email: str
    ) -> bool:
        """Check if the email is available"""

        existing_user = await self._repository.get_by_username_or_email(
            username=None,
            email=email,
        )

        return existing_user is None

    async def delete_user(self, user_id: int) -> None:
        """Delete a user"""

        user = await self.find_or_raise(user_id)
        await self._repository.delete(user)

    async def get_current_user(self, token: str) -> User:
        """Get the current user and verify the jwt token"""
        user_id = verify_access_token(token=token)

        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail='Invalid token',
                headers={'WWW-Authenticate': 'Bearer'},
            )

        # validate user_id is a valid integer (defence against malformed JWT tokens)
        if not isinstance(user_id, int):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail='Invalid user_id',
                headers={'WWW-Authenticate': 'Bearer'},
            )

        return await self.find_or_raise(user_id=user_id)
