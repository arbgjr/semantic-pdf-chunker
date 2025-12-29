"""Semantic PDF chunker - main orchestration module."""

import logging
import time
from pathlib import Path

from pypdf import PdfReader

from semantic_pdf_chunker.heading_detector import HeadingDetector
from semantic_pdf_chunker.metadata_extractor import MetadataExtractor
from semantic_pdf_chunker.models import ChunkResult, SemanticSection
from semantic_pdf_chunker.table_extractor import TableExtractor

logger = logging.getLogger(__name__)


class SemanticChunker:
    """Semantic document chunker for improved RAG retrieval.

    Chunks documents by logical sections rather than fixed-size chunks,
    preserving semantic boundaries and document structure.
    """

    def __init__(
        self,
        min_section_chars: int = 100,
        max_section_chars: int = 4000,
        overlap_chars: int = 200,
        extract_tables: bool = True,
    ) -> None:
        """Initialize semantic chunker.

        Args:
            min_section_chars: Minimum characters per section.
            max_section_chars: Maximum characters per section.
            overlap_chars: Character overlap between sections.
            extract_tables: Whether to extract tables separately.
        """
        self.min_section_chars = min_section_chars
        self.max_section_chars = max_section_chars
        self.overlap_chars = overlap_chars
        self.extract_tables = extract_tables

        self._heading_detector = HeadingDetector()
        self._table_extractor = TableExtractor()
        self._metadata_extractor = MetadataExtractor()

    def chunk_pdf(self, pdf_path: str) -> ChunkResult:
        """Chunk a PDF document into semantic sections.

        Args:
            pdf_path: Path to the PDF file.

        Returns:
            ChunkResult with sections, tables, and metadata.
        """
        start_time = time.time()
        path = Path(pdf_path)

        if not path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

        logger.info(f"Chunking PDF: {pdf_path}")

        # Extract metadata
        metadata = self._metadata_extractor.extract(pdf_path)

        # Extract full text from PDF
        full_text = self._extract_text(pdf_path)

        # Chunk the text
        sections = self.chunk_text(full_text, str(path))

        # Add page information to sections
        sections = self._add_page_info(sections, pdf_path)

        # Extract tables if enabled
        tables = []
        if self.extract_tables:
            try:
                tables = self._table_extractor.extract_tables(pdf_path)
            except Exception as e:
                logger.warning(f"Table extraction failed: {e}")

        processing_time_ms = int((time.time() - start_time) * 1000)

        result = ChunkResult(
            sections=sections,
            tables=tables,
            metadata=metadata,
            processing_time_ms=processing_time_ms,
        )

        logger.info(
            f"Chunked {pdf_path}: {len(sections)} sections, "
            f"{len(tables)} tables in {processing_time_ms}ms"
        )

        return result

    def chunk_text(self, text: str, source: str = "") -> list[SemanticSection]:
        """Chunk plain text into semantic sections.

        Args:
            text: Plain text to chunk.
            source: Source identifier for the text.

        Returns:
            List of SemanticSection objects.
        """
        if not text.strip():
            return []

        # Detect headings
        headings = self._heading_detector.detect_headings(text)

        # Extract sections based on headings
        raw_sections = self._heading_detector.extract_sections(text, headings)

        # Convert to SemanticSection objects
        sections = []
        for raw in raw_sections:
            content = raw["content"]

            # Split large sections
            if len(content) > self.max_section_chars:
                sub_sections = self._split_large_section(
                    title=raw["title"],
                    content=content,
                    level=raw["level"],
                    parent=raw.get("parent"),
                )
                sections.extend(sub_sections)
            elif len(content) >= self.min_section_chars:
                sections.append(
                    SemanticSection(
                        title=raw["title"],
                        content=content,
                        hierarchy_level=raw["level"],
                        parent_title=raw.get("parent"),
                    )
                )

        # Handle case with no sections
        if not sections and text.strip():
            # Fallback to paragraph-based chunking
            sections = self._chunk_by_paragraphs(text)

        return sections

    def _extract_text(self, pdf_path: str) -> str:
        """Extract full text from PDF.

        Args:
            pdf_path: Path to PDF file.

        Returns:
            Full text content.
        """
        try:
            reader = PdfReader(pdf_path)
            text_parts = []

            for page in reader.pages:
                try:
                    page_text = page.extract_text() or ""
                    text_parts.append(page_text)
                except Exception as e:
                    logger.warning(f"Failed to extract text from page: {e}")
                    text_parts.append("")

            return "\n\n".join(text_parts)

        except Exception as e:
            logger.error(f"Failed to extract text from {pdf_path}: {e}")
            raise

    def _split_large_section(
        self,
        title: str,
        content: str,
        level: int,
        parent: str | None,
    ) -> list[SemanticSection]:
        """Split a large section into smaller chunks.

        Args:
            title: Section title.
            content: Section content.
            level: Hierarchy level.
            parent: Parent section title.

        Returns:
            List of smaller sections.
        """
        sections = []
        paragraphs = content.split("\n\n")

        current_chunk = []
        current_length = 0
        chunk_index = 0

        for para in paragraphs:
            para_length = len(para)

            if current_length + para_length > self.max_section_chars and current_chunk:
                # Create section from current chunk
                chunk_content = "\n\n".join(current_chunk)
                chunk_title = f"{title} (Part {chunk_index + 1})" if chunk_index > 0 else title

                sections.append(
                    SemanticSection(
                        title=chunk_title,
                        content=chunk_content,
                        hierarchy_level=level,
                        parent_title=parent,
                    )
                )

                # Start new chunk with overlap
                overlap_text = self._get_overlap_text(chunk_content)
                current_chunk = [overlap_text] if overlap_text else []
                current_length = len(overlap_text) if overlap_text else 0
                chunk_index += 1

            current_chunk.append(para)
            current_length += para_length

        # Add remaining content
        if current_chunk:
            chunk_content = "\n\n".join(current_chunk)
            if len(chunk_content) >= self.min_section_chars:
                chunk_title = f"{title} (Part {chunk_index + 1})" if chunk_index > 0 else title
                sections.append(
                    SemanticSection(
                        title=chunk_title,
                        content=chunk_content,
                        hierarchy_level=level,
                        parent_title=parent,
                    )
                )

        return sections

    def _get_overlap_text(self, text: str) -> str:
        """Get overlap text from end of section.

        Args:
            text: Full section text.

        Returns:
            Overlap text.
        """
        if len(text) <= self.overlap_chars:
            return ""

        # Try to break at sentence boundary
        overlap_region = text[-self.overlap_chars * 2 :]
        sentences = overlap_region.split(". ")

        if len(sentences) > 1:
            return ". ".join(sentences[-2:])

        return text[-self.overlap_chars :]

    def _chunk_by_paragraphs(self, text: str) -> list[SemanticSection]:
        """Fallback chunking by paragraphs.

        Args:
            text: Text to chunk.

        Returns:
            List of sections based on paragraphs.
        """
        paragraphs = text.split("\n\n")
        sections = []
        current_chunk = []
        current_length = 0
        chunk_index = 0

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            para_length = len(para)

            if current_length + para_length > self.max_section_chars and current_chunk:
                chunk_content = "\n\n".join(current_chunk)
                sections.append(
                    SemanticSection(
                        title=f"Section {chunk_index + 1}",
                        content=chunk_content,
                        hierarchy_level=1,
                    )
                )
                current_chunk = []
                current_length = 0
                chunk_index += 1

            current_chunk.append(para)
            current_length += para_length

        # Add remaining
        if current_chunk:
            chunk_content = "\n\n".join(current_chunk)
            if len(chunk_content) >= self.min_section_chars:
                sections.append(
                    SemanticSection(
                        title=f"Section {chunk_index + 1}",
                        content=chunk_content,
                        hierarchy_level=1,
                    )
                )

        return sections

    def _add_page_info(
        self, sections: list[SemanticSection], pdf_path: str
    ) -> list[SemanticSection]:
        """Add page number information to sections.

        This is a simplified implementation that estimates page numbers.

        Args:
            sections: List of sections.
            pdf_path: Path to PDF file.

        Returns:
            Sections with page information.
        """
        try:
            reader = PdfReader(pdf_path)
            page_count = len(reader.pages)

            # Simple estimation based on content position
            total_chars = sum(s.char_count for s in sections)
            chars_per_page = total_chars / page_count if page_count > 0 else total_chars

            cumulative_chars = 0
            for section in sections:
                if chars_per_page > 0:
                    section.page_start = int(cumulative_chars / chars_per_page)
                    cumulative_chars += section.char_count
                    section.page_end = min(
                        int(cumulative_chars / chars_per_page), page_count - 1
                    )

        except Exception as e:
            logger.warning(f"Failed to add page info: {e}")

        return sections
