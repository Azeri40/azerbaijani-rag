import os
import shutil
from pathlib import Path
from fastapi import UploadFile
from app.core.config import settings

class FileService:
    def __init__(self, upload_dir: Path):
        self.upload_dir = upload_dir
        # Ensure upload directory exists
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    async def save_file(self, file: UploadFile, user_id: int) -> dict:
        """
        Saves an uploaded file to the disk under a user-specific directory.
        Returns metadata about the saved file.
        """
        user_dir = self.upload_dir / str(user_id)
        user_dir.mkdir(parents=True, exist_ok=True)

        file_path = user_dir / file.filename

        # Handle filename collisions (simple version)
        counter = 1
        original_filename = file.filename
        while file_path.exists():
            name, ext = os.path.splitext(original_filename)
            file.filename = f"{name}_{counter}{ext}"
            file_path = user_dir / file.filename
            counter += 1

        # Write file to disk
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Get file size
        file_size = file_path.stat().st_size

        return {
            "filename": file.filename,
            "file_type": file.content_type or "application/octet-stream",
            "file_size": file_size,
            "file_path": str(file_path)
        }

    def delete_file(self, file_path: str) -> bool:
        """
        Deletes a file from the disk if it exists.
        """
        try:
            path = Path(file_path)
            if path.exists():
                path.unlink()
                return True
            return False
        except Exception:
            return False

file_service = FileService(settings.UPLOAD_DIR)
