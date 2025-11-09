"""Pydantic models for request/response validation."""
from datetime import datetime
from typing import Optional, Literal, Dict, Any, List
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


class PersonalInfo(BaseModel):
    """Personal information extracted from document."""
    name: Optional[str] = None
    birth_date: Optional[str] = None
    nationality: Optional[str] = None


class ContactInfo(BaseModel):
    """Contact information extracted from document."""
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    github: Optional[str] = None
    linkedin: Optional[str] = None
    website: Optional[str] = None


class SectionItem(BaseModel):
    """Individual section item with enhanced metadata."""
    section: str
    content: str
    items: List[str] = []
    confidence: float = Field(default=1.0, description="Confidence score 0-1")
    level: int = Field(default=1, description="Hierarchy level (1=main, 2=sub, etc.)")


class StructuredData(BaseModel):
    """Structured data extracted from document - works with ANY document type."""
    personal_info: PersonalInfo
    contact: ContactInfo
    sections: List[SectionItem] = []  # All sections detected dynamically
    raw_text: str


class ExtractionResponse(BaseModel):
    """Response model for successful extraction."""
    success: bool = True
    data: StructuredData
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
