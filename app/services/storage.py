from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile
from starlette import status

from config.config import settings

ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}
ALLOWED_CONTENT_TYPES = {
    'image/jpeg',
    'image/png',
    'image/webp',
}
MAX_BYTES = 2 * 1024 * 1024


def profile_pics_dir() -> Path:
    path = settings.storage_dir / 'profile_pics'
    path.mkdir(parents=True, exist_ok=True)
    return path


async def save_profile_image(file: UploadFile, user_id: int) -> str:
    """Save upload under storage/profile_pics and return stored filename."""
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='No image selected',
        )

    suffix = Path(file.filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Image must be JPG, PNG, or WebP',
        )

    if file.content_type and file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Invalid image content type',
        )

    data = await file.read()
    if not data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Empty image file',
        )
    if len(data) > MAX_BYTES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Image must be 2MB or smaller',
        )

    filename = f'{user_id}_{uuid4().hex}{suffix}'
    dest = profile_pics_dir() / filename
    dest.write_bytes(data)
    return filename


def delete_profile_image(filename: str | None) -> None:
    if not filename:
        return
    path = profile_pics_dir() / Path(filename).name
    if path.is_file():
        path.unlink()
