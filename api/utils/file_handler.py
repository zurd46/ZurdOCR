"""File handling utilities."""
import os
import uuid
import logging
import mimetypes
from pathlib import Path
from typing import Tuple
from fastapi import UploadFile, HTTPException

from config import settings

logger = logging.getLogger(__name__)


async def validate_and_save_file(file: UploadFile) -> Tuple[str, str, str]:
    """
    Validate and save uploaded file.

    Args:
        file: Uploaded file from FastAPI

    Returns:
        Tuple of (file_path, original_filename, mime_type)

    Raises:
        HTTPException: If file validation fails
    """
    # Check if file exists
    if not file:
        raise HTTPException(status_code=400, detail="No file uploaded")

    # Get original filename
    original_filename = file.filename or "unknown"

    # Validate file extension
    file_extension = Path(original_filename).suffix.lower().lstrip(".")
    if file_extension not in settings.allowed_extensions_list:
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed types: {settings.allowed_extensions}"
        )

    # Determine MIME type
    mime_type = file.content_type or mimetypes.guess_type(original_filename)[0]
    if not mime_type:
        raise HTTPException(status_code=400, detail="Could not determine file type")

    # Generate unique filename
    unique_id = str(uuid.uuid4())
    filename = f"{unique_id}.{file_extension}"
    file_path = os.path.join(settings.upload_dir, filename)

    # Save file with size validation
    try:
        file_size = 0
        with open(file_path, "wb") as buffer:
            while chunk := await file.read(8192):  # Read in 8KB chunks
                file_size += len(chunk)

                # Check file size limit
                if file_size > settings.max_file_size_bytes:
                    # Clean up partial file
                    os.remove(file_path)
                    raise HTTPException(
                        status_code=413,
                        detail=f"File too large. Max size: {settings.max_file_size_mb}MB"
                    )

                buffer.write(chunk)

        logger.info(f"Saved file: {filename} ({file_size} bytes)")
        return file_path, original_filename, mime_type

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error saving file: {str(e)}")
        # Clean up if file was partially created
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail="Error saving file")


def cleanup_file(file_path: str):
    """
    Delete a file safely.

    Args:
        file_path: Path to file to delete
    """
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"Cleaned up file: {file_path}")
    except Exception as e:
        logger.error(f"Error cleaning up file {file_path}: {str(e)}")


def get_file_size(file_path: str) -> int:
    """Get file size in bytes."""
    return os.path.getsize(file_path)
