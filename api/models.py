"""Pydantic models for request/response validation."""
from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, Field


class ExtractionRequest(BaseModel):
    """Request model for extraction."""
    extraction_type: Literal["full", "selective"] = Field(
        default="full",
        description="Type of extraction to perform"
    )
    api_key: str = Field(..., description="API key for authentication")


class FileMetadata(BaseModel):
    """Metadata about the uploaded file."""
    file_name: str
    original_file_name: str
    file_size: int
    mime_type: str
    page_count: Optional[int] = None


class ExtractionResponse(BaseModel):
    """Response model for successful extraction."""
    success: bool = True
    extracted_text: str
    metadata: FileMetadata
    extraction_id: str
    timestamp: datetime
    processing_time: float
    message: Optional[str] = None


class ErrorResponse(BaseModel):
    """Response model for errors."""
    success: bool = False
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: datetime
    service: str = "OCR Extraction API"
    version: str = "1.0.0"
