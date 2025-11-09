"""Client for communicating with Node.js backend."""
import logging
from datetime import datetime
from typing import Optional
import httpx

from config import settings

logger = logging.getLogger(__name__)


class BackendClient:
    """Client for logging extractions to Node.js backend."""

    def __init__(self):
        self.base_url = settings.backend_url
        self.timeout = httpx.Timeout(10.0)

    async def validate_api_key(self, api_key: str) -> bool:
        """
        Validate API key with backend and increment usage count.

        Args:
            api_key: API key to validate

        Returns:
            True if valid, False otherwise
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/internal/validate-key",
                    json={"apiKey": api_key},
                    headers={
                        "Content-Type": "application/json",
                        "X-Internal-Secret": settings.backend_internal_secret
                    }
                )

                if response.status_code == 200:
                    data = response.json()
                    return data.get("valid", False)
                else:
                    logger.error(f"API key validation failed: {response.status_code}")
                    return False

        except Exception as e:
            logger.error(f"Error validating API key: {str(e)}")
            return False

    async def log_extraction(
        self,
        extraction_id: str,
        extracted_content: str,
        file_name: str,
        original_file_name: str,
        file_size: int,
        mime_type: str,
        page_count: Optional[int],
        extraction_type: str,
        api_key: str,
        ip_address: str,
        status: str,
        error_message: Optional[str],
        processing_time: float,
        user_agent: Optional[str] = None
    ) -> bool:
        """
        Log extraction to backend database.

        Args:
            extraction_id: Unique ID for extraction
            extracted_content: The extracted text
            file_name: Stored filename
            original_file_name: Original filename
            file_size: File size in bytes
            mime_type: MIME type
            page_count: Number of pages
            extraction_type: Type of extraction
            api_key: API key used (will be hashed by backend)
            ip_address: Client IP (will be hashed by backend)
            status: success/failed/partial
            error_message: Error message if any
            processing_time: Processing time in milliseconds
            user_agent: User agent string

        Returns:
            True if logged successfully, False otherwise
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/internal/log-extraction",
                    json={
                        "extractionId": extraction_id,
                        "extractedContent": extracted_content,
                        "fileName": file_name,
                        "originalFileName": original_file_name,
                        "fileSize": file_size,
                        "mimeType": mime_type,
                        "pageCount": page_count,
                        "extractionType": extraction_type,
                        "apiKey": api_key,
                        "ipAddress": ip_address,
                        "status": status,
                        "errorMessage": error_message,
                        "processingTime": processing_time,
                        "userAgent": user_agent,
                        "timestamp": datetime.utcnow().isoformat()
                    },
                    headers={
                        "Content-Type": "application/json",
                        "X-Internal-Secret": settings.backend_internal_secret
                    }
                )

                if response.status_code == 201:
                    logger.info(f"Logged extraction {extraction_id} to backend")
                    return True
                else:
                    logger.error(
                        f"Failed to log extraction: {response.status_code} - {response.text}"
                    )
                    return False

        except Exception as e:
            logger.error(f"Error logging to backend: {str(e)}")
            return False


backend_client = BackendClient()
