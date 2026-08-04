from io import BytesIO
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile
from PIL import Image, ImageOps, UnidentifiedImageError
from starlette import status
from starlette.concurrency import run_in_threadpool

from config.config import settings

ALLOWED_CONTENT_TYPES = {
    'image/jpeg',
    'image/png',
    'image/webp',
}


class ImageService:
    def __init__(self) -> None:
        # Serve via STORAGE_URL_PREFIX (/media) → storage/profile_pics
        self.profile_pics_dir = settings.storage_dir / 'profile_pics'

    def process_profile_image(self, content: bytes, *, user_id: int) -> str:
        """Resize/crop to 300x300 JPEG and save under profile_pics/."""
        with Image.open(BytesIO(content)) as original:
            image = ImageOps.exif_transpose(original)
            image = ImageOps.fit(
                image,
                (300, 300),
                method=Image.Resampling.LANCZOS,
            )
            if image.mode != 'RGB':
                image = image.convert('RGB')

            filename = f'{user_id}_{uuid4().hex}.jpg'
            self.profile_pics_dir.mkdir(parents=True, exist_ok=True)
            filepath = self.profile_pics_dir / filename
            image.save(filepath, 'JPEG', quality=85, optimize=True)

        return filename

    def delete_profile_image(self, filename: str | None) -> bool:
        if not filename:
            return False

        filepath = self.profile_pics_dir / Path(filename).name
        if not filepath.is_file():
            return False

        filepath.unlink()
        return True

    async def save_avatar(self, file: UploadFile, user_id: int) -> str:
        """Validate upload, process with Pillow off the event loop, return filename."""
        if not file.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='No image selected',
            )

        if file.content_type and file.content_type not in ALLOWED_CONTENT_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Image must be JPG, PNG, or WebP',
            )

        content = await file.read()
        if not content:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Empty image file',
            )
        if len(content) > settings.max_upload_size_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail='File too large, maximum size is 5MB',
            )

        try:
            return await run_in_threadpool(
                lambda: self.process_profile_image(content, user_id=user_id)
            )
        except UnidentifiedImageError as err:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Invalid image file',
            ) from err
