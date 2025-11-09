"""Main FastAPI application for OCR extraction."""
import logging
import time
import uuid
from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import settings
from models import (
    ExtractionResponse, ErrorResponse, HealthResponse, FileMetadata,
    StructuredData, PersonalInfo, ContactInfo, SectionItem
)
from services import ocr_service
from services.text_parser import text_parser
from utils import validate_and_save_file, cleanup_file, get_file_size, backend_client

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    logger.info("Starting OCR Extraction API...")
    logger.info(f"Environment: {settings.api_env}")
    logger.info(f"Upload directory: {settings.upload_dir}")
    yield
    logger.info("Shutting down OCR Extraction API...")


# Create FastAPI app
app = FastAPI(
    title="OCR Extraction API",
    description="Secure OCR data extraction API using Together AI",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure based on your needs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error=exc.detail,
            detail=str(exc.detail)
        ).model_dump()
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions."""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Internal server error",
            detail="An unexpected error occurred"
        ).model_dump()
    )


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow()
    )


@app.post("/api/extract", response_model=ExtractionResponse)
async def extract_text(
    request: Request,
    file: UploadFile = File(...),
    extraction_type: str = Form(default="full"),
    api_key: str = Form(..., alias="apiKey"),
    language: str = Form(default="en")
):
    """
    Extract text from uploaded document.

    Args:
        file: Uploaded file (PDF, DOCX, or image)
        extraction_type: Type of extraction (full or selective)
        api_key: API key for authentication
        language: OCR language code (en, de, german, fr, ch, etc.)

    Returns:
        ExtractionResponse with extracted text and metadata
    """
    start_time = time.time()
    file_path = None
    extraction_id = str(uuid.uuid4())

    try:
        # Validate API key format
        if not api_key or len(api_key) < 10:
            raise HTTPException(status_code=401, detail="Invalid API key")

        # Validate extraction type
        if extraction_type not in ["full", "selective"]:
            raise HTTPException(
                status_code=400,
                detail="extraction_type must be 'full' or 'selective'"
            )

        # Get client IP
        client_ip = request.client.host if request.client else "unknown"

        # Validate and save file
        file_path, original_filename, mime_type = await validate_and_save_file(file)
        file_size = get_file_size(file_path)

        logger.info(
            f"Processing extraction {extraction_id}: {original_filename} "
            f"({mime_type}, {file_size} bytes, language: {language})"
        )

        # Extract text using OCR service with language support
        extracted_text, page_count = await ocr_service.extract_from_file(
            file_path,
            mime_type,
            language
        )

        # Try to parse extracted text into structured data (optional - may not always work)
        try:
            parsed_data = text_parser.parse_cv(extracted_text)

            # Create structured data object from parsed results
            structured_data = StructuredData(
                personal_info=PersonalInfo(**parsed_data.get('personal_info', {})),
                contact=ContactInfo(**parsed_data.get('contact', {})),
                education=[SectionItem(**item) for item in parsed_data.get('education', [])],
                experience=[SectionItem(**item) for item in parsed_data.get('experience', [])],
                skills=[SectionItem(**item) for item in parsed_data.get('skills', [])],
                projects=[SectionItem(**item) for item in parsed_data.get('projects', [])],
                certifications=[SectionItem(**item) for item in parsed_data.get('certifications', [])],
                languages=[SectionItem(**item) for item in parsed_data.get('languages', [])],
                raw_text=extracted_text
            )
        except Exception as parse_error:
            # If parsing fails, return only raw text with empty structured fields
            logger.warning(f"Failed to parse document structure: {str(parse_error)}")
            structured_data = StructuredData(
                personal_info=PersonalInfo(),
                contact=ContactInfo(),
                education=[],
                experience=[],
                skills=[],
                projects=[],
                certifications=[],
                languages=[],
                raw_text=extracted_text
            )

        # Calculate processing time
        processing_time = (time.time() - start_time) * 1000  # Convert to ms

        # Create metadata
        metadata = FileMetadata(
            file_name=file_path.split("/")[-1],
            original_file_name=original_filename,
            file_size=file_size,
            mime_type=mime_type,
            page_count=page_count
        )

        # Log to backend (fire and forget)
        user_agent = request.headers.get("user-agent")
        await backend_client.log_extraction(
            extraction_id=extraction_id,
            extracted_content=extracted_text,
            file_name=metadata.file_name,
            original_file_name=original_filename,
            file_size=file_size,
            mime_type=mime_type,
            page_count=page_count,
            extraction_type=extraction_type,
            api_key=api_key,
            ip_address=client_ip,
            status="success",
            error_message=None,
            processing_time=processing_time,
            user_agent=user_agent
        )

        # Clean up file
        cleanup_file(file_path)

        return ExtractionResponse(
            data=structured_data,
            metadata=metadata,
            extraction_id=extraction_id,
            timestamp=datetime.utcnow(),
            processing_time=processing_time
        )

    except HTTPException:
        # Log failed extraction
        if file_path:
            processing_time = (time.time() - start_time) * 1000
            await backend_client.log_extraction(
                extraction_id=extraction_id,
                extracted_content="",
                file_name=file_path.split("/")[-1] if file_path else "unknown",
                original_file_name=file.filename or "unknown",
                file_size=0,
                mime_type="unknown",
                page_count=None,
                extraction_type=extraction_type,
                api_key=api_key,
                ip_address=request.client.host if request.client else "unknown",
                status="failed",
                error_message=str(HTTPException),
                processing_time=processing_time,
                user_agent=request.headers.get("user-agent")
            )
            cleanup_file(file_path)
        raise

    except Exception as e:
        logger.error(f"Error during extraction: {str(e)}", exc_info=True)

        # Log failed extraction
        if file_path:
            processing_time = (time.time() - start_time) * 1000
            await backend_client.log_extraction(
                extraction_id=extraction_id,
                extracted_content="",
                file_name=file_path.split("/")[-1] if file_path else "unknown",
                original_file_name=file.filename or "unknown",
                file_size=get_file_size(file_path) if file_path else 0,
                mime_type="unknown",
                page_count=None,
                extraction_type=extraction_type,
                api_key=api_key,
                ip_address=request.client.host if request.client else "unknown",
                status="failed",
                error_message=str(e),
                processing_time=processing_time,
                user_agent=request.headers.get("user-agent")
            )
            cleanup_file(file_path)

        raise HTTPException(status_code=500, detail="Error processing file")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_env == "development"
    )
