"""Data models for semantic PDF chunking."""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class PDFMetadata:
    """Metadata extracted from PDF document.

    Attributes:
        title: Document title.
        author: Document author.
        creation_date: Date document was created.
        page_count: Total number of pages.
        source_path: Original file path.
        subject: Document subject/topic.
        keywords: Keywords from PDF metadata.
    """

    title: str | None = None
    author: str | None = None
    creation_date: datetime | None = None
    page_count: int = 0
    source_path: str = ""
    subject: str | None = None
    keywords: list[str] = field(default_factory=list)


@dataclass
class SemanticSection:
    """A semantic section extracted from a document.

    Represents a logical section with hierarchy information.

    Attributes:
        title: Section heading/title.
        content: Text content of the section.
        hierarchy_level: Depth in document hierarchy (1=top level).
        page_start: Page where section starts (0-indexed).
        page_end: Page where section ends (0-indexed).
        parent_title: Title of parent section (if nested).
        is_table: Whether this section contains tabular data.
        metadata: Additional section metadata.
    """

    title: str
    content: str
    hierarchy_level: int = 1
    page_start: int = 0
    page_end: int = 0
    parent_title: str | None = None
    is_table: bool = False
    metadata: dict = field(default_factory=dict)

    @property
    def char_count(self) -> int:
        """Return character count of content."""
        return len(self.content)

    @property
    def word_count(self) -> int:
        """Return approximate word count of content."""
        return len(self.content.split())


@dataclass
class ChunkResult:
    """Result of chunking a PDF document.

    Attributes:
        sections: List of semantic sections.
        tables: List of extracted tables (as markdown).
        metadata: Document metadata.
        processing_time_ms: Time taken to process in milliseconds.
    """

    sections: list[SemanticSection] = field(default_factory=list)
    tables: list[str] = field(default_factory=list)
    metadata: PDFMetadata = field(default_factory=PDFMetadata)
    processing_time_ms: int = 0

    @property
    def total_sections(self) -> int:
        """Return total number of sections."""
        return len(self.sections)

    @property
    def total_tables(self) -> int:
        """Return total number of tables."""
        return len(self.tables)

    @property
    def total_chars(self) -> int:
        """Return total character count across all sections."""
        return sum(section.char_count for section in self.sections)
