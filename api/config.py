"""Configuration settings for the FastAPI OCR service."""
import os
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_env: str = "development"

    # Together AI
    together_api_key: str

    # Backend Service
    backend_url: str = "http://localhost:3001"
    backend_internal_secret: str = "change-this-secret-key-in-production"

    # File Upload
    max_file_size_mb: int = 10
    upload_dir: str = "./uploads"
    allowed_extensions: str = "pdf,docx,doc,png,jpg,jpeg,tiff"

    # OCR Configuration
    ocr_model: str = "meta-llama/Llama-Vision-Free"
    ocr_timeout: int = 300

    class Config:
        env_file = ".env"
        case_sensitive = False

    @property
    def max_file_size_bytes(self) -> int:
        """Convert MB to bytes."""
        return self.max_file_size_mb * 1024 * 1024

    @property
    def allowed_extensions_list(self) -> list:
        """Get allowed extensions as list."""
        return [ext.strip() for ext in self.allowed_extensions.split(",")]

    def ensure_upload_dir(self):
        """Ensure upload directory exists."""
        Path(self.upload_dir).mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.ensure_upload_dir()
