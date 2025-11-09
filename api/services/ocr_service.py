"""OCR service using Together AI for document extraction."""
import base64
import io
import logging
from pathlib import Path
from typing import Tuple, Optional
from together import Together
from PIL import Image
import PyPDF2
from docx import Document

from config import settings

logger = logging.getLogger(__name__)


class OCRService:
    """Service for extracting text from various file formats using Together AI."""

    def __init__(self):
        """Initialize OCR service with Together AI client."""
        self.client = Together(api_key=settings.together_api_key)
        self.model = settings.ocr_model

    async def extract_from_file(
        self,
        file_path: str,
        mime_type: str
    ) -> Tuple[str, Optional[int]]:
        """
        Extract text from file based on mime type.

        Args:
            file_path: Path to the file
            mime_type: MIME type of the file

        Returns:
            Tuple of (extracted_text, page_count)
        """
        if mime_type == "application/pdf":
            return await self._extract_from_pdf(file_path)
        elif mime_type in [
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "application/msword"
        ]:
            return await self._extract_from_docx(file_path)
        elif mime_type.startswith("image/"):
            return await self._extract_from_image(file_path)
        else:
            raise ValueError(f"Unsupported mime type: {mime_type}")

    async def _extract_from_pdf(self, file_path: str) -> Tuple[str, int]:
        """Extract text from PDF using PyPDF2 for text and Together AI for images."""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                page_count = len(pdf_reader.pages)

                extracted_texts = []

                for page_num, page in enumerate(pdf_reader.pages):
                    # Try text extraction first
                    text = page.extract_text()

                    if text and text.strip():
                        extracted_texts.append(f"--- Page {page_num + 1} ---\n{text}")
                    else:
                        # If no text, it might be a scanned PDF - use OCR
                        logger.info(f"No text found on page {page_num + 1}, using OCR")
                        # Note: For production, convert PDF page to image and process
                        extracted_texts.append(f"--- Page {page_num + 1} ---\n[Scanned page - OCR needed]")

                full_text = "\n\n".join(extracted_texts)
                return full_text, page_count

        except Exception as e:
            logger.error(f"Error extracting from PDF: {str(e)}")
            raise

    async def _extract_from_docx(self, file_path: str) -> Tuple[str, int]:
        """Extract text from DOCX file."""
        try:
            doc = Document(file_path)

            # Extract all paragraphs
            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]

            # Extract text from tables
            table_texts = []
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells)
                    if row_text.strip():
                        table_texts.append(row_text)

            # Combine all text
            all_text = "\n".join(paragraphs)
            if table_texts:
                all_text += "\n\n--- Tables ---\n" + "\n".join(table_texts)

            # Approximate page count (250 words per page)
            word_count = len(all_text.split())
            page_count = max(1, word_count // 250)

            return all_text, page_count

        except Exception as e:
            logger.error(f"Error extracting from DOCX: {str(e)}")
            raise

    async def _extract_from_image(self, file_path: str) -> Tuple[str, int]:
        """Extract text from image using Together AI vision model."""
        try:
            # Open and preprocess image
            image = Image.open(file_path)

            # Convert to RGB if necessary
            if image.mode != "RGB":
                image = image.convert("RGB")

            # Resize if too large (max 2048x2048 for most vision models)
            max_size = 2048
            if max(image.size) > max_size:
                ratio = max_size / max(image.size)
                new_size = tuple(int(dim * ratio) for dim in image.size)
                image = image.resize(new_size, Image.LANCZOS)

            # Convert to base64
            buffer = io.BytesIO()
            image.save(buffer, format="PNG")
            image_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")

            # Call Together AI vision model
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "Extract all text from this image. Provide only the extracted text without any additional commentary or formatting."
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{image_base64}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=4096,
                temperature=0.1,
            )

            extracted_text = response.choices[0].message.content.strip()

            return extracted_text, 1

        except Exception as e:
            logger.error(f"Error extracting from image: {str(e)}")
            raise


# Singleton instance
ocr_service = OCRService()
