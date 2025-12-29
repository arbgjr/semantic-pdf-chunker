"""Protocol definitions for semantic PDF chunking."""

from typing import Protocol

from semantic_pdf_chunker.models import ChunkResult, SemanticSection


class ChunkerProtocol(Protocol):
    """Protocol for document chunking implementations."""

    def chunk_pdf(self, pdf_path: str) -> ChunkResult:
        """Chunk a PDF document into semantic sections.

        Args:
            pdf_path: Path to the PDF file.

        Returns:
            ChunkResult with sections, tables, and metadata.
        """
        ...

    def chunk_text(self, text: str, source: str = "") -> list[SemanticSection]:
        """Chunk plain text into semantic sections.

        Args:
            text: Plain text to chunk.
            source: Source identifier for the text.

        Returns:
            List of SemanticSection objects.
        """
        ...


class HeadingDetectorProtocol(Protocol):
    """Protocol for heading detection implementations."""

    def detect_headings(self, text: str) -> list[tuple[str, int, int]]:
        """Detect headings in text.

        Args:
            text: Text to analyze.

        Returns:
            List of tuples: (heading_text, hierarchy_level, position).
        """
        ...

    def get_hierarchy(self, headings: list[tuple[str, int, int]]) -> dict:
        """Build hierarchy tree from headings.

        Args:
            headings: List of detected headings.

        Returns:
            Dictionary representing the heading hierarchy.
        """
        ...


class TableExtractorProtocol(Protocol):
    """Protocol for table extraction implementations."""

    def extract_tables(self, pdf_path: str) -> list[str]:
        """Extract tables from PDF.

        Args:
            pdf_path: Path to PDF file.

        Returns:
            List of tables in markdown format.
        """
        ...

    def extract_tables_from_page(self, pdf_path: str, page_num: int) -> list[str]:
        """Extract tables from specific page.

        Args:
            pdf_path: Path to PDF file.
            page_num: Page number (0-indexed).

        Returns:
            List of tables in markdown format.
        """
        ...
