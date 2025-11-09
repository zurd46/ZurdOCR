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

            structured_data = {
                "personal_info": TextParser._extract_personal_info(text),
                "contact": TextParser._extract_contact_info(text),
                "education": TextParser._extract_sections(
                    text,
                    ["Bildung", "Ausbildung", "Education", "Schulbildung", "Akademische Ausbildung", "BILDUNG"]
                ),
                "experience": TextParser._extract_sections(
                    text,
                    ["Berufserfahrung", "Erfahrung", "Experience", "Work Experience", "Beruflicher Werdegang", "BERUFSERFAHRUNG"]
                ),
                "skills": TextParser._extract_sections(
                    text,
                    ["Fähigkeiten", "Skills", "Kenntnisse", "Kompetenzen", "Technische Fähigkeiten", "TECHNISCHE FÄHIGKEITEN", "Technische Fähigkeiten"]
                ),
                "projects": TextParser._extract_sections(
                    text,
                    ["Projekte", "Projects", "Eigene Projekte", "PROJEKTE", "Projekte & Entwicklungen", "Projekte und Entwicklungen"]
                ),
                "certifications": TextParser._extract_sections(
                    text,
                    ["Zertifikate", "Zertifizierungen", "Certifications", "Weiterbildung", "ZERTIFIKATE"]
                ),
                "languages": TextParser._extract_sections(
                    text,
                    ["Sprachen", "Languages", "Sprachkenntnisse", "SPRACHEN"]
                ),
                "raw_text": text
            }

            logger.info(f"Parsed sections: {list(structured_data.keys())}")
            return structured_data

        except Exception as e:
            logger.error(f"Error parsing CV: {str(e)}", exc_info=True)
            # Return raw text even on error
            return {
                "personal_info": {},
                "contact": {},
                "education": [],
                "experience": [],
                "skills": [],
                "projects": [],
                "certifications": [],
                "languages": [],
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

        return contact

    @staticmethod
    def _extract_sections(text: str, section_headers: List[str]) -> List[Dict[str, Any]]:
        """
        Extract sections with COMPREHENSIVE header detection.

        This method tries multiple strategies to find and extract section content.
        """
        sections = []

        logger.info(f"Looking for sections: {section_headers}")

        for header in section_headers:
            # Try multiple header patterns - more flexible
            header_patterns = [
                rf'(?:^|\n)\s*{re.escape(header)}\s*(?:\n|:|$)',  # Exact match
                rf'(?:^|\n)\s*{re.escape(header.upper())}\s*(?:\n|:|$)',  # Uppercase
                rf'(?:^|\n)\s*{re.escape(header.lower())}\s*(?:\n|:|$)',  # Lowercase
                rf'(?:^|\n)\s*\*\*\s*{re.escape(header)}\s*\*\*\s*(?:\n|:|$)',  # Bold markdown
                rf'(?:^|\n)#{1,3}\s*{re.escape(header)}\s*(?:\n|$)',  # Markdown heading
                rf'(?:^|\n){re.escape(header)}\s*\n',  # Header directly followed by newline
            ]

            section_found = False
            for pattern in header_patterns:
                match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)

                if match:
                    logger.info(f"Found section: {header} at position {match.start()}")
                    section_found = True
                    start_idx = match.end()

                    # Find end of section - look for next major header
                    # All common CV section headers (comprehensive list)
                    all_headers = [
                        'Bildung', 'Ausbildung', 'Education', 'Schulbildung', 'BILDUNG',
                        'Berufserfahrung', 'Erfahrung', 'Experience', 'Work Experience', 'BERUFSERFAHRUNG',
                        'Fähigkeiten', 'Skills', 'Kenntnisse', 'Kompetenzen', 'Technische Fähigkeiten', 'TECHNISCHE FÄHIGKEITEN',
                        'Projekte', 'Projects', 'Projekte & Entwicklungen', 'PROJEKTE',
                        'Zertifikate', 'Certifications', 'Weiterbildung', 'ZERTIFIKATE',
                        'Sprachen', 'Languages', 'Sprachkenntnisse', 'SPRACHEN',
                        'Referenzen', 'References',
                        'Hobbys', 'Hobbies', 'Interessen', 'Interests',
                        'Profil', 'Profile', 'Zusammenfassung', 'Summary',
                        'PROGRAMMIERSPRACHEN', 'AI/ML-FRAMEWORKS', 'FRAMEWORKS & TOOLS'
                    ]

                    # Create pattern for next section
                    next_section_pattern = r'\n\s*(?:' + '|'.join(re.escape(h) for h in all_headers) + r')\s*(?:\n|:)'
                    next_match = re.search(next_section_pattern, text[start_idx:], re.IGNORECASE)

                    if next_match:
                        end_idx = start_idx + next_match.start()
                    else:
                        # Take rest of document or next 2000 chars
                        end_idx = min(start_idx + 2000, len(text))

                    content = text[start_idx:end_idx].strip()

                    if content:
                        items = TextParser._split_content_items(content)

                        section_data = {
                            "section": header,
                            "content": content,
                            "items": items
                        }

                        sections.append(section_data)
                        logger.info(f"Extracted {len(items)} items from {header}")

                    break  # Found section, stop trying patterns

            if section_found:
                break  # Found with one header variation, no need to try others

        return sections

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

        # Strategy 2: Date-based splitting (for experience/education)
        # Patterns: "MM/YYYY", "YYYY - YYYY", "seit YYYY", "ab YYYY"
        date_pattern = r'(?:^|\n)(?=\d{1,2}/\d{4}|\d{4}\s*[-–—]\s*(?:\d{4}|heute|present)|seit\s+\d{4}|ab\s+\d{4})'
        date_splits = re.split(date_pattern, content, flags=re.MULTILINE)
        if len(date_splits) > 1:
            items = [s.strip() for s in date_splits if s.strip() and len(s.strip()) > 10]
            if len(items) > 0:
                logger.info(f"Split by dates: found {len(items)} items")
                return items

        # Strategy 3: Double newlines (paragraphs)
        paragraphs = re.split(r'\n\s*\n+', content)
        if len(paragraphs) > 1:
            items = [p.strip() for p in paragraphs if p.strip() and len(p.strip()) > 10]
            if len(items) > 0:
                logger.info(f"Split by paragraphs: found {len(items)} items")
                return items

        # Strategy 4: Single newlines (for simple lists)
        lines = content.split('\n')
        if len(lines) > 1:
            items = [line.strip() for line in lines if line.strip() and len(line.strip()) > 5]
            if len(items) > 1:
                logger.info(f"Split by lines: found {len(items)} items")
                return items

        # Strategy 5: Return whole content as single item
        if content.strip():
            logger.info("Returning content as single item")
            return [content.strip()]

        return []


# Singleton instance
text_parser = TextParser()
