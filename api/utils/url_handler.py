"""URL file downloading utilities."""
import os
import uuid
import logging
import mimetypes
from pathlib import Path
from typing import Tuple
import httpx
from fastapi import HTTPException

from config import settings

logger = logging.getLogger(__name__)


async def download_file_from_url(url: str) -> Tuple[str, str, str, int]:
    """
    Download a file from URL and save it temporarily.

    Args:
        url: URL to download file from

    Returns:
        Tuple of (file_path, original_filename, mime_type, file_size)

    Raises:
        HTTPException: If download fails or file is invalid
    """
    try:
        # Validate URL
        if not url or not url.startswith(('http://', 'https://')):
            raise HTTPException(status_code=400, detail="Invalid URL")

        # Download file
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, follow_redirects=True)
            response.raise_for_status()

            # Get file info from response
            content_type = response.headers.get('content-type', 'application/octet-stream')

            # Try to get filename from URL or Content-Disposition header
            content_disposition = response.headers.get('content-disposition', '')
            if 'filename=' in content_disposition:
                original_filename = content_disposition.split('filename=')[1].strip('"\'')
            else:
                # Extract from URL
                original_filename = url.split('/')[-1].split('?')[0] or 'downloaded_file'

            # Get file extension
            file_extension = Path(original_filename).suffix.lower().lstrip(".")

            # If no extension, try to guess from content-type
            if not file_extension:
                file_extension = mimetypes.guess_extension(content_type) or '.bin'
                file_extension = file_extension.lstrip('.')

            # Validate file extension
            if file_extension not in settings.allowed_extensions_list:
                raise HTTPException(
                    status_code=400,
                    detail=f"File type not allowed. Allowed types: {settings.allowed_extensions}"
                )

            # Check file size
            content_length = len(response.content)
            if content_length > settings.max_file_size_bytes:
                raise HTTPException(
                    status_code=413,
                    detail=f"File too large. Max size: {settings.max_file_size_mb}MB"
                )

            # Generate unique filename
            unique_id = str(uuid.uuid4())
            filename = f"{unique_id}.{file_extension}"
            file_path = os.path.join(settings.upload_dir, filename)

            # Save file
            with open(file_path, 'wb') as f:
                f.write(response.content)

            logger.info(f"Downloaded file from URL: {filename} ({content_length} bytes)")

            return file_path, original_filename, content_type, content_length

    except httpx.HTTPError as e:
        logger.error(f"Error downloading file from URL: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Failed to download file from URL: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Error processing URL download: {str(e)}")
        raise HTTPException(status_code=500, detail="Error downloading file from URL")
