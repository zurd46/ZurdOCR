"""Text parsing service for structured data extraction."""
import re
import logging
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)


class TextParser:
    """Service for parsing extracted text into structured data with comprehensive extraction."""

    @staticmethod
    def parse_cv(text: str) -> Dict[str, Any]:
        """
        Parse CV/Resume text into structured data - COMPREHENSIVE extraction.

        Args:
            text: Extracted text from document

        Returns:
            Structured dictionary with ALL parsed information
        """
        try:
            logger.info("Starting comprehensive CV parsing...")

            # Dynamische Sektion-Erkennung - findet ALLE Sektionen automatisch
            # Funktioniert mit JEDEM PDF-Typ (Rechnung, CV, Vertrag, etc.)
            all_sections = TextParser._detect_all_sections(text)

            structured_data = {
                "personal_info": TextParser._extract_personal_info(text),
                "contact": TextParser._extract_contact_info(text),
                "sections": all_sections,  # Alle Sektionen ohne Kategorisierung
                "raw_text": text
            }

            logger.info(f"Parsed sections: {list(structured_data.keys())}")
            return structured_data

        except Exception as e:
            logger.error(f"Error parsing document: {str(e)}", exc_info=True)
            # Return raw text even on error
            return {
                "personal_info": {},
                "contact": {},
                "sections": [],
                "raw_text": text
            }

    @staticmethod
    def _extract_personal_info(text: str) -> Dict[str, Optional[str]]:
        """Extract personal information with comprehensive patterns."""
        info = {
            "name": None,
            "birth_date": None,
            "nationality": None
        }

        lines = [l.strip() for l in text.split('\n') if l.strip()]

        # Extract name - look in first 10 lines for capitalized names
        skip_keywords = ['lebenslauf', 'cv', 'resume', 'persönliche', 'daten', 'personal']
        for line in lines[:10]:
            # Skip headers
            if any(kw in line.lower() for kw in skip_keywords):
                continue

            words = line.split()
            # Name is typically 2-4 words, each starting with capital
            if 2 <= len(words) <= 4:
                if all(w[0].isupper() or w[0] in 'ÄÖÜ' for w in words if w):
                    # No special characters except letters and spaces
                    if re.match(r'^[A-Za-zÄäÖöÜüß\s-]+$', line):
                        info['name'] = line
                        logger.info(f"Extracted name: {line}")
                        break

        # Extract birth date - multiple patterns
        birth_patterns = [
            r'(?:Geburtsdatum|Geboren|Geburtstag|Birth\s*Date)[\s:]*(\d{1,2}[./-]\d{1,2}[./-]\d{2,4})',
            r'\b(\d{2}\.\d{2}\.\d{4})\b',
            r'\b(\d{1,2}[./-]\d{1,2}[./-]\d{4})\b'
        ]
        for pattern in birth_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                info['birth_date'] = match.group(1)
                logger.info(f"Extracted birth date: {match.group(1)}")
                break

        # Extract nationality
        nationality_patterns = [
            r'(?:Nationalität|Staatsangehörigkeit|Nationality)[\s:]*([A-Za-zäöüß]+)',
            r'\b(Schweiz|Schweizerisch|Schweizer|Deutschland|Deutsch|Deutscher|Österreich|Österreichisch)\b'
        ]
        for pattern in nationality_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                info['nationality'] = match.group(1)
                logger.info(f"Extracted nationality: {match.group(1)}")
                break

        return info

    @staticmethod
    def _extract_languages(text: str) -> List[str]:
        """Extract language skills from text."""
        languages = []

        # Common language patterns
        language_patterns = [
            r'(Deutsch|German)[\s:]*(?:\()?([Mm]uttersprache|[Nn]ative|[Cc]\d+|[Ff]ließend|[Ff]luent)',
            r'(Englisch|English)[\s:]*(?:\()?([Mm]uttersprache|[Nn]ative|[Cc]\d+|[Ff]ließend|[Ff]luent)',
            r'(Französisch|French)[\s:]*(?:\()?([Mm]uttersprache|[Nn]ative|[Cc]\d+|[Ff]ließend|[Ff]luent)',
            r'(Italienisch|Italian)[\s:]*(?:\()?([Mm]uttersprache|[Nn]ative|[Cc]\d+|[Ff]ließend|[Ff]luent)',
            r'(Spanisch|Spanish)[\s:]*(?:\()?([Mm]uttersprache|[Nn]ative|[Cc]\d+|[Ff]ließend|[Ff]luent)',
        ]

        for pattern in language_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                lang_entry = f"{match[0]}: {match[1]}"
                if lang_entry not in languages:
                    languages.append(lang_entry)
                    logger.info(f"Extracted language: {lang_entry}")

        return languages

    @staticmethod
    def _detect_all_sections(text: str) -> List[Dict[str, Any]]:
        """
        Automatically detect ALL sections with deduplication, hierarchy, and confidence scoring.
        Enhanced version with 4 major improvements.
        """
        sections = []

        # Patterns with confidence and hierarchy levels
        header_patterns = [
            (r'(?:^|\n)((?:[A-ZÄÖÜ][A-ZÄÖÜ\s&/-]{2,40}))(?:\n|:)', 0.95, 1),  # All caps = high conf, level 1
            (r'(?:^|\n)([A-ZÄÖÜ][a-zäöüß]+(?:\s+[A-ZÄÖÜa-zäöüß]+){0,4})(?:\n|:)', 0.85, 2),  # Title = med, level 2
            (r'(?:^|\n)\*\*\s*([A-ZÄÖÜa-zäöüß\s&/-]+)\s*\*\*', 0.90, 1),  # Bold = high conf
            (r'(?:^|\n)#{1,3}\s*([A-ZÄÖÜa-zäöüß\s&/-]+)', 0.90, 1),  # Markdown = high conf
        ]

        found_headers = []
        for pattern, confidence, level in header_patterns:
            for match in re.finditer(pattern, text, re.MULTILINE):
                header = match.group(1).strip()
                if len(header) > 2 and not re.match(r'^\d+$', header):
                    found_headers.append({
                        'header': header,
                        'start': match.start(),
                        'end': match.end(),
                        'confidence': confidence,
                        'level': level
                    })

        # Sort by position
        found_headers = sorted(found_headers, key=lambda x: x['start'])

        # IMPROVEMENT 1: Deduplication with fuzzy matching
        unique_headers = []
        for header in found_headers:
            is_duplicate = False
            for existing in unique_headers:
                # Check position proximity
                if abs(existing['start'] - header['start']) < 10:
                    is_duplicate = True
                    break
                # Check semantic similarity
                if TextParser._are_headers_similar(header['header'], existing['header']):
                    is_duplicate = True
                    break

            if not is_duplicate:
                unique_headers.append(header)

        logger.info(f"Detected {len(unique_headers)} unique section headers (deduplicated from {len(found_headers)})")

        # Extract content for each header
        for i, header_info in enumerate(unique_headers):
            start_pos = header_info['end']

            # Find end position
            if i + 1 < len(unique_headers):
                end_pos = unique_headers[i + 1]['start']
            else:
                end_pos = min(start_pos + 3000, len(text))

            content = text[start_pos:end_pos].strip()

            if content and len(content) > 10:
                # IMPROVEMENT 2: Better item splitting
                items = TextParser._split_content_items_improved(content)

                sections.append({
                    "section": header_info['header'],
                    "content": content,
                    "items": items,
                    "confidence": header_info['confidence'],  # IMPROVEMENT 4: Confidence scores
                    "level": header_info['level']  # IMPROVEMENT 3: Hierarchy
                })

                logger.info(f"Section: {header_info['header']} (L{header_info['level']}, C={header_info['confidence']:.2f}, {len(items)} items)")

        return sections

    @staticmethod
    def _are_headers_similar(header1: str, header2: str, threshold: float = 0.8) -> bool:
        """Check if two headers are similar using word overlap (Jaccard similarity)."""
        words1 = set(header1.lower().split())
        words2 = set(header2.lower().split())

        if not words1 or not words2:
            return False

        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        similarity = intersection / union if union > 0 else 0

        return similarity >= threshold

    @staticmethod
    def _split_content_items_improved(content: str) -> List[str]:
        """
        IMPROVED: Split content into complete, meaningful chunks.
        Prioritizes semantic completeness over simple line breaks.
        """
        items = []

        # Strategy 1: Bullet points - keep complete bullets together
        bullet_patterns = [
            r'(?:^|\n)\s*[\u2022\u2023\u25E6\u2043\u2219\*\-•]\s*(.+?)(?=\n\s*[\u2022\u2023\u25E6\u2043\u2219\*\-•]|\n\n|$)',
            r'(?:^|\n)\s*\d+[\.)]\s*(.+?)(?=\n\s*\d+[\.)]|\n\n|$)',
        ]

        for pattern in bullet_patterns:
            matches = re.findall(pattern, content, re.DOTALL | re.MULTILINE)
            if matches:
                # Join lines within same bullet
                items = [' '.join(m.strip().split('\n')) for m in matches if m.strip() and len(m.strip()) > 5]
                if items:
                    return items

        # Strategy 2: Sentences
        sentences = re.findall(r'([^.!?]+[.!?]+)', content)
        if len(sentences) > 1:
            items = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 10]
            if items:
                return items

        # Strategy 3: Paragraphs (double newlines)
        paragraphs = re.split(r'\n\s*\n+', content)
        if len(paragraphs) > 1:
            items = [' '.join(p.strip().split('\n')) for p in paragraphs if p.strip() and len(p.strip()) > 10]
            if items:
                return items

        # Strategy 4: Date-based splitting
        date_splits = re.split(r'(?:^|\n)(?=\d{1,2}[/.]\d{4}|\d{4}\s*[-–—]\s*)', content, flags=re.MULTILINE)
        if len(date_splits) > 1:
            items = [' '.join(s.strip().split('\n')) for s in date_splits if s.strip() and len(s.strip()) > 15]
            if items:
                return items

        # Strategy 5: Smart line grouping
        lines = content.split('\n')
        if len(lines) > 1:
            smart_items = []
            current_item = []

            for line in lines:
                line = line.strip()
                if not line:
                    continue

                # Start new item if line looks like header or starts with capital
                if current_item and line[0].isupper() and not current_item[-1].endswith((',', 'und', 'oder', 'mit')):
                    smart_items.append(' '.join(current_item))
                    current_item = [line]
                else:
                    current_item.append(line)

            if current_item:
                smart_items.append(' '.join(current_item))

            items = [item for item in smart_items if len(item) > 10]
            if len(items) > 1:
                return items

        # Fallback: whole content
        return [content.strip()] if content.strip() else []

    @staticmethod
    def _filter_sections_by_keywords(sections: List[Dict[str, Any]], keywords: List[str]) -> List[Dict[str, Any]]:
        """
        Filter sections by matching keywords in section names.
        Case-insensitive matching.
        """
        filtered = []
        for section in sections:
            section_name_lower = section['section'].lower()
            if any(keyword.lower() in section_name_lower for keyword in keywords):
                filtered.append(section)
                logger.info(f"Matched section '{section['section']}' with keywords {keywords}")

        return filtered

    @staticmethod
    def _extract_contact_info(text: str) -> Dict[str, Optional[str]]:
        """Extract contact information with comprehensive patterns."""
        contact = {
            "email": None,
            "phone": None,
            "address": None,
            "github": None,
            "linkedin": None,
            "website": None
        }

        # Email - extract first email found
        email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
        if email_match:
            contact['email'] = email_match.group(0)
            logger.info(f"Extracted email: {email_match.group(0)}")

        # Phone - comprehensive patterns for international and local formats
        phone_patterns = [
            r'\+\d{1,3}\s*\d{2}\s*\d{3}\s*\d{2}\s*\d{2}',  # International with spaces
            r'\+\d{1,3}[\s\-]?\d{2}[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}',  # International
            r'0\d{2}[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}',  # Local Swiss/German
            r'\d{3}[\s\-]?\d{3}[\s\-]?\d{4}'  # US format
        ]
        for pattern in phone_patterns:
            match = re.search(pattern, text)
            if match:
                contact['phone'] = match.group(0).strip()
                logger.info(f"Extracted phone: {match.group(0)}")
                break

        # Address - comprehensive extraction
        # Look for patterns: Street, PLZ City, Country OR just PLZ City
        address_patterns = [
            # Full address with street and postal code
            r'([A-ZÄÖÜ][a-zäöüß]+(?:strasse|straße|str\.|weg|gasse|platz)?\s+\d+[a-z]?,?\s+[A-ZÄÖÜ][a-zäöüß]+\s+\d{4,5},?\s+[A-ZÄÖÜ][a-zäöüß]+)',
            # Just postal code and city
            r'\b(\d{4,5}\s+[A-ZÄÖÜ][a-zäöüß]+)',
        ]

        for pattern in address_patterns:
            match = re.search(pattern, text)
            if match:
                contact['address'] = match.group(1).strip()
                logger.info(f"Extracted address: {contact['address']}")
                break

        # Fallback: Try line-by-line for postal codes
        if not contact['address']:
            lines = text.split('\n')
            for i, line in enumerate(lines):
                # Swiss/German postal code (4-5 digits)
                if re.search(r'\b\d{4,5}\s+[A-Za-zäöüß]+', line):
                    # Try to get street from previous line
                    address_parts = []
                    if i > 0:
                        prev_line = lines[i-1].strip()
                        # Check if previous line looks like a street
                        if len(prev_line) < 60 and not '@' in prev_line and not 'http' in prev_line.lower():
                            # Check if it contains typical street patterns
                            if any(s in prev_line.lower() for s in ['strasse', 'straße', 'str.', 'weg', 'gasse', 'platz']) or re.search(r'\d+', prev_line):
                                address_parts.append(prev_line)
                    address_parts.append(line.strip())
                    contact['address'] = ', '.join(address_parts)
                    logger.info(f"Extracted address (fallback): {contact['address']}")
                    break

        # GitHub - multiple patterns
        github_patterns = [
            r'github\.com/([A-Za-z0-9_-]+)',
            r'(?:GitHub|Github)[\s:]+([A-Za-z0-9_-]+)',
            r'@([A-Za-z0-9_-]+)\s*\(github\)',  # @username (github) format
        ]
        for pattern in github_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                username = match.group(1)
                # Avoid capturing URLs from certificates
                if 'academy' not in username.lower() and 'certificate' not in username.lower():
                    contact['github'] = f"https://github.com/{username}"
                    logger.info(f"Extracted GitHub: {contact['github']}")
                    break

        # LinkedIn - multiple patterns
        linkedin_patterns = [
            r'linkedin\.com/in/([A-Za-z0-9_-]+)',
            r'linkedin\.com/pub/([A-Za-z0-9_-]+)',
            r'(?:LinkedIn|Linkedin)[\s:]+([A-Za-z0-9_-]+)',
            r'@([A-Za-z0-9_-]+)\s*\(linkedin\)',  # @username (linkedin) format
        ]
        for pattern in linkedin_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                username = match.group(1)
                contact['linkedin'] = f"https://linkedin.com/in/{username}"
                logger.info(f"Extracted LinkedIn: {contact['linkedin']}")
                break

        # Website - multiple patterns
        website_patterns = [
            r'(?:Website|Homepage|Web)[\s:]*([a-zA-Z0-9.-]+\.[a-z]{2,}(?:/[^\s]*)?)',
            r'(?:https?://)([a-zA-Z0-9.-]+\.[a-z]{2,}(?:/[^\s]*)?)',
        ]
        for pattern in website_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                website = match.group(1)
                # Skip GitHub, LinkedIn, email domains, and certificate URLs
                skip_domains = ['github.com', 'linkedin.com', 'gmail.com', 'outlook.com', 'academy.langchain.com']
                if not any(skip in website.lower() for skip in skip_domains):
                    if not website.startswith('http'):
                        website = 'https://' + website
                    contact['website'] = website
                    logger.info(f"Extracted website: {website}")
                    break

        # Try to extract LinkedIn from inline mentions
        if not contact['linkedin']:
            # Look for LinkedIn profile mentions in the text
            linkedin_inline = re.search(r'linkedin[\.com/]*([a-zA-Z0-9_-]{3,})', text, re.IGNORECASE)
            if linkedin_inline and linkedin_inline.group(1):
                username = linkedin_inline.group(1)
                # Filter out common false positives
                if username.lower() not in ['academy', 'learning', 'profile', 'company']:
                    contact['linkedin'] = f"https://linkedin.com/in/{username}"
                    logger.info(f"Extracted LinkedIn (inline): {contact['linkedin']}")

        return contact


    @staticmethod
    def _split_content_items(content: str) -> List[str]:
        """
        Split section content into individual items using MULTIPLE strategies.
        """
        items = []

        # Strategy 1: Bullet points and list markers
        bullet_patterns = [
            r'(?:^|\n)\s*[-•▪▸►★]\s*(.+?)(?=\n\s*[-•▪▸►★]|\Z)',  # Bullets
            r'(?:^|\n)\s*\d+\.\s*(.+?)(?=\n\s*\d+\.|\Z)',  # Numbered
            r'(?:^|\n)\s*\*\s*(.+?)(?=\n\s*\*|\Z)',  # Asterisks
        ]

        for pattern in bullet_patterns:
            matches = re.findall(pattern, content, re.DOTALL)
            if matches:
                items = [m.strip() for m in matches if m.strip() and len(m.strip()) > 5]
                if len(items) > 0:
                    logger.info(f"Split by bullets: found {len(items)} items")
                    return items

        # Strategy 2: Project name splitting (for projects sections)
        # Look for project names followed by descriptions (common pattern: Title\nDescription)
        project_pattern = r'(?:^|\n)([A-Z][A-Za-z0-9\s\-]+(?:\s+[-–—]\s+[A-Za-z\s]+)?)\n(?=[A-Z])'
        project_splits = re.split(project_pattern, content, flags=re.MULTILINE)
        if len(project_splits) > 3:  # At least 2 projects (title + content pairs)
            items = []
            for i in range(1, len(project_splits), 2):
                if i + 1 < len(project_splits):
                    project_title = project_splits[i].strip()
                    project_content = project_splits[i + 1].strip()
                    if project_content and len(project_content) > 20:
                        items.append(f"{project_title}\n{project_content}")
            if len(items) > 0:
                logger.info(f"Split by project titles: found {len(items)} items")
                return items

        # Strategy 3: Date-based splitting (for experience/education)
        # Patterns: "MM/YYYY", "YYYY - YYYY", "seit YYYY", "ab YYYY", standalone years
        date_pattern = r'(?:^|\n)(?=\d{1,2}/\d{4}|\d{4}\s*[-–—]\s*(?:\d{4}|heute|present|PRESENT)|seit\s+\d{4}|ab\s+\d{4}|\b\d{4}\n)'
        date_splits = re.split(date_pattern, content, flags=re.MULTILINE)
        if len(date_splits) > 1:
            items = [s.strip() for s in date_splits if s.strip() and len(s.strip()) > 10]
            if len(items) > 0:
                logger.info(f"Split by dates: found {len(items)} items")
                return items

        # Strategy 4: Double newlines (paragraphs)
        paragraphs = re.split(r'\n\s*\n+', content)
        if len(paragraphs) > 1:
            items = [p.strip() for p in paragraphs if p.strip() and len(p.strip()) > 10]
            if len(items) > 0:
                logger.info(f"Split by paragraphs: found {len(items)} items")
                return items

        # Strategy 5: Single newlines (for simple lists)
        lines = content.split('\n')
        if len(lines) > 1:
            items = [line.strip() for line in lines if line.strip() and len(line.strip()) > 5]
            if len(items) > 1:
                logger.info(f"Split by lines: found {len(items)} items")
                return items

        # Strategy 6: Return whole content as single item
        if content.strip():
            logger.info("Returning content as single item")
            return [content.strip()]

        return []


# Singleton instance
text_parser = TextParser()
