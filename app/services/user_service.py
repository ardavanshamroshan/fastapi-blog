from fastapi.exceptions import HTTPException
from starlette import status

from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import PasswordChange, UserCreate, UserUpdate
from app.services.image_service import ImageService
from config.auth import hash_password, verify_access_token, verify_password
from config.config import ConflictError, NotFoundError


class UserService:
    def __init__(
        self,
        repository: UserRepository,
        image_service: ImageService | None = None,
    ) -> None:
        self._repository = repository
        self._image_service = image_service or ImageService()

    async def list_users(self) -> list[User]:
        """List all users"""
        users = await self._repository.get_all()
        return users

    async def get_user(self, user_id: int) -> User:
        user = await self._repository.get_by_id(user_id)
        if user is None:
            raise NotFoundError('User', user_id)
        return user

    async def get_by_credentials(self, credentials: str) -> User | None:
        identity = credentials.strip().lower()
        return await self._repository.get_by_username_or_email(
            username=identity,
            email=identity,
        )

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
        await self._ensure_identity_available(user, data)
        return await self._repository.update(user, data)

    async def update_user_partial(self, user_id: int, data: UserUpdate) -> User:
        """Update a user partially"""

        user = await self.find_or_raise(user_id)
        await self._ensure_identity_available(user, data)
        return await self._repository.update_partial(user, data)

    async def update_profile(
        self,
        user: User,
        data: UserUpdate,
        *,
        image_file: str | None = None,
    ) -> User:
        """Update the authenticated user's profile (username, email, optional image)."""
        user = await self.find_or_raise(user.id)
        await self._ensure_identity_available(user, data)

        if image_file is not None:
            old_image = user.image_file
            data = data.model_copy(update={'image_file': image_file})
            updated = await self._repository.update(user, data)
            self._image_service.delete_profile_image(old_image)
            return updated

        return await self._repository.update(user, data)

    async def update_avatar(self, user: User, filename: str) -> User:
        """Replace profile picture; delete previous file after DB update."""
        return await self.update_profile(
            user,
            UserUpdate(),
            image_file=filename,
        )

    async def change_password(self, user: User, data: PasswordChange) -> None:
        user = await self.find_or_raise(user.id)
        if not verify_password(data.current_password, user.password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Current password is incorrect',
            )

        await self._repository.set_password(
            user,
            hash_password(data.new_password),
        )

    async def find_or_raise(self, user_id: int) -> User:
        user = await self._repository.get_by_id(user_id)
        if user is None:
            raise NotFoundError('User', user_id)
        return user

    async def check_username_availability(
        self,
        username: str,
        *,
        exclude_user_id: int | None = None,
    ) -> bool:
        """Check if the username is available"""

        existing_user = await self._repository.get_by_username_or_email(
            username=username,
            email=None,
        )

        if existing_user is None:
            return True
        return exclude_user_id is not None and existing_user.id == exclude_user_id

    async def check_email_availability(
        self,
        email: str,
        *,
        exclude_user_id: int | None = None,
    ) -> bool:
        """Check if the email is available"""

        existing_user = await self._repository.get_by_username_or_email(
            username=None,
            email=email,
        )

        if existing_user is None:
            return True
        return exclude_user_id is not None and existing_user.id == exclude_user_id

    async def _ensure_identity_available(self, user: User, data: UserUpdate) -> None:
        if data.username is not None:
            available = await self.check_username_availability(
                data.username,
                exclude_user_id=user.id,
            )
            if not available:
                raise ConflictError('Username already exists')

        if data.email is not None:
            available = await self.check_email_availability(
                data.email,
                exclude_user_id=user.id,
            )
            if not available:
                raise ConflictError('Email already exists')

    async def delete_user(self, user_id: int) -> None:
        """Delete a user"""

        user = await self.find_or_raise(user_id)
        await self.delete_account(user)

    async def delete_account(self, user: User) -> None:
        """Delete account and cascade posts; remove profile image from disk."""
        user = await self.find_or_raise(user.id)
        image_file = user.image_file
        await self._repository.delete(user)
        self._image_service.delete_profile_image(image_file)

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
