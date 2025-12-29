"""PDF metadata extraction."""

import logging
from datetime import datetime
from pathlib import Path

from pypdf import PdfReader

from semantic_pdf_chunker.models import PDFMetadata

logger = logging.getLogger(__name__)


class MetadataExtractor:
    """Extracts metadata from PDF documents."""

    def extract(self, pdf_path: str) -> PDFMetadata:
        """Extract metadata from PDF file.

        Args:
            pdf_path: Path to PDF file.

        Returns:
            PDFMetadata with extracted information.
        """
        path = Path(pdf_path)
        if not path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

        try:
            reader = PdfReader(pdf_path)
            info = reader.metadata

            metadata = PDFMetadata(
                source_path=str(path.absolute()),
                page_count=len(reader.pages),
            )

            if info:
                metadata.title = self._safe_get(info, "/Title")
                metadata.author = self._safe_get(info, "/Author")
                metadata.subject = self._safe_get(info, "/Subject")
                metadata.creation_date = self._parse_date(
                    self._safe_get(info, "/CreationDate")
                )
                metadata.keywords = self._parse_keywords(
                    self._safe_get(info, "/Keywords")
                )

            logger.debug(
                f"Extracted metadata from {pdf_path}: "
                f"title={metadata.title}, pages={metadata.page_count}"
            )

            return metadata

        except Exception as e:
            logger.warning(f"Failed to extract metadata from {pdf_path}: {e}")
            # Return minimal metadata on failure
            return PDFMetadata(
                source_path=str(path.absolute()),
                page_count=0,
            )

    def _safe_get(self, info, key: str) -> str | None:
        """Safely get value from PDF info dictionary.

        Args:
            info: PDF metadata info object.
            key: Key to retrieve.

        Returns:
            Value as string or None.
        """
        try:
            value = info.get(key)
            if value:
                return str(value).strip()
            return None
        except Exception:
            return None

    def _parse_date(self, date_str: str | None) -> datetime | None:
        """Parse PDF date string to datetime.

        PDF dates are typically in format: D:YYYYMMDDHHmmss

        Args:
            date_str: PDF date string.

        Returns:
            datetime object or None.
        """
        if not date_str:
            return None

        try:
            # Remove 'D:' prefix if present
            if date_str.startswith("D:"):
                date_str = date_str[2:]

            # Try common formats
            formats = [
                "%Y%m%d%H%M%S",  # Full datetime
                "%Y%m%d%H%M",  # Without seconds
                "%Y%m%d",  # Date only
            ]

            # Remove timezone info if present
            date_str = date_str.split("+")[0].split("-")[0].split("Z")[0]

            for fmt in formats:
                try:
                    return datetime.strptime(date_str[: len(fmt) - 2], fmt)
                except ValueError:
                    continue

            return None

        except Exception as e:
            logger.debug(f"Failed to parse date '{date_str}': {e}")
            return None

    def _parse_keywords(self, keywords_str: str | None) -> list[str]:
        """Parse keywords string to list.

        Args:
            keywords_str: Comma or semicolon separated keywords.

        Returns:
            List of keywords.
        """
        if not keywords_str:
            return []

        # Split by common separators
        keywords = []
        for sep in [";", ",", "|"]:
            if sep in keywords_str:
                keywords = [k.strip() for k in keywords_str.split(sep)]
                break

        if not keywords:
            keywords = [keywords_str.strip()]

        # Filter empty strings
        return [k for k in keywords if k]

    def get_page_count(self, pdf_path: str) -> int:
        """Get page count without full metadata extraction.

        Args:
            pdf_path: Path to PDF file.

        Returns:
            Number of pages.
        """
        try:
            reader = PdfReader(pdf_path)
            return len(reader.pages)
        except Exception as e:
            logger.warning(f"Failed to get page count: {e}")
            return 0
