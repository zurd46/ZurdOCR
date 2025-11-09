"""OCR service using PaddleOCR for document extraction."""
import base64
import io
import logging
from pathlib import Path
from typing import Tuple, Optional
from together import Together
from PIL import Image
import PyPDF2
import fitz  # PyMuPDF
from docx import Document
import numpy as np
from paddleocr import PaddleOCR

from config import settings

logger = logging.getLogger(__name__)


class OCRService:
    """Service for extracting text from various file formats using PaddleOCR."""

    def __init__(self):
        """Initialize OCR service with PaddleOCR and Together AI as fallback."""
        # Initialize PaddleOCR (will be loaded on first use per language)
        self.paddle_ocr_instances = {}

        # Together AI as fallback
        self.client = Together(api_key=settings.together_api_key)
        self.model = settings.ocr_model

    def _get_paddle_ocr(self, lang: str = 'en') -> PaddleOCR:
        """Get or create PaddleOCR instance for specific language."""
        if lang not in self.paddle_ocr_instances:
            logger.info(f"Initializing PaddleOCR for language: {lang}")
            self.paddle_ocr_instances[lang] = PaddleOCR(
                use_angle_cls=True,
                lang=lang,
                use_gpu=False,  # Set to True if GPU available
                show_log=False
            )
        return self.paddle_ocr_instances[lang]

    async def extract_from_file(
        self,
        file_path: str,
        mime_type: str,
        language: str = "en"
    ) -> Tuple[str, Optional[int]]:
        """
        Extract text from file based on mime type.

        Args:
            file_path: Path to the file
            mime_type: MIME type of the file
            language: OCR language code (en, de, fr, etc.)

        Returns:
            Tuple of (extracted_text, page_count)
        """
        if mime_type == "application/pdf":
            return await self._extract_from_pdf(file_path, language)
        elif mime_type in [
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "application/msword"
        ]:
            return await self._extract_from_docx(file_path)
        elif mime_type.startswith("image/"):
            return await self._extract_from_image(file_path, language)
        else:
            raise ValueError(f"Unsupported mime type: {mime_type}")

    async def _extract_from_pdf(self, file_path: str, language: str = "en") -> Tuple[str, int]:
        """
        Extract text from PDF using PyPDF2 for text-based PDFs
        and PaddleOCR for image-based (scanned) PDFs.

        Args:
            file_path: Path to PDF file
            language: OCR language code (en, de, german, french, etc.)
        """
        try:
            # First, try text extraction with PyPDF2
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                page_count = len(pdf_reader.pages)

                extracted_texts = []
                pages_needing_ocr = []

                logger.info(f"Processing PDF with {page_count} pages")

                for page_num, page in enumerate(pdf_reader.pages):
                    # Try text extraction first
                    text = page.extract_text()

                    if text and len(text.strip()) > 50:  # If substantial text exists
                        extracted_texts.append(f"--- Page {page_num + 1} ---\n{text}")
                        logger.info(f"Page {page_num + 1}: Extracted {len(text)} characters via PyPDF2")
                    else:
                        # No text or minimal text - mark for OCR
                        logger.info(f"Page {page_num + 1}: Minimal/no text, will use OCR")
                        pages_needing_ocr.append(page_num)
                        extracted_texts.append(None)  # Placeholder

            # If we have pages needing OCR, use PyMuPDF + PaddleOCR
            if pages_needing_ocr:
                logger.info(f"Processing {len(pages_needing_ocr)} pages with PaddleOCR (language: {language})")

                # Get PaddleOCR instance for the specified language
                ocr = self._get_paddle_ocr(language)

                # Open PDF with PyMuPDF
                pdf_document = fitz.open(file_path)

                for page_num in pages_needing_ocr:
                    try:
                        # Get the page
                        page = pdf_document[page_num]

                        # Render page to image (300 DPI for good quality)
                        mat = fitz.Matrix(300/72, 300/72)  # 300 DPI
                        pix = page.get_pixmap(matrix=mat)

                        # Convert to numpy array for PaddleOCR
                        img_data = pix.tobytes("png")
                        image = Image.open(io.BytesIO(img_data))

                        # Convert to RGB if necessary
                        if image.mode != "RGB":
                            image = image.convert("RGB")

                        # Convert PIL Image to numpy array
                        img_array = np.array(image)

                        # Run PaddleOCR
                        logger.info(f"Running PaddleOCR for page {page_num + 1}")
                        result = ocr.ocr(img_array, cls=True)

                        # Extract text from OCR results
                        ocr_text_lines = []
                        if result and result[0]:
                            for line in result[0]:
                                if line and len(line) >= 2:
                                    text = line[1][0]  # Extract text from tuple
                                    ocr_text_lines.append(text)

                        ocr_text = "\n".join(ocr_text_lines)

                        extracted_texts[page_num] = f"--- Page {page_num + 1} (PaddleOCR) ---\n{ocr_text}"
                        logger.info(f"Page {page_num + 1}: Extracted {len(ocr_text)} characters via PaddleOCR")

                    except Exception as e:
                        logger.error(f"Error processing page {page_num + 1} with OCR: {str(e)}")
                        extracted_texts[page_num] = f"--- Page {page_num + 1} ---\n[Error during OCR: {str(e)}]"

                pdf_document.close()

            # Filter out None values and join all texts
            full_text = "\n\n".join([t for t in extracted_texts if t is not None])

            logger.info(f"PDF extraction complete: {len(full_text)} total characters")
            return full_text, page_count

        except Exception as e:
            logger.error(f"Error extracting from PDF: {str(e)}", exc_info=True)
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
