"""Unit tests for data models."""

from datetime import datetime

import pytest

from semantic_pdf_chunker.models import ChunkResult, PDFMetadata, SemanticSection


class TestPDFMetadata:
    """Tests for PDFMetadata model."""

    def test_default_values(self) -> None:
        """Test default metadata values."""
        metadata = PDFMetadata()

        assert metadata.title is None
        assert metadata.author is None
        assert metadata.creation_date is None
        assert metadata.page_count == 0
        assert metadata.source_path == ""
        assert metadata.keywords == []

    def test_custom_values(self) -> None:
        """Test custom metadata values."""
        creation = datetime(2024, 1, 15)
        metadata = PDFMetadata(
            title="Test Document",
            author="Test Author",
            creation_date=creation,
            page_count=10,
            source_path="/path/to/doc.pdf",
            subject="Testing",
            keywords=["test", "document"],
        )

        assert metadata.title == "Test Document"
        assert metadata.author == "Test Author"
        assert metadata.creation_date == creation
        assert metadata.page_count == 10
        assert metadata.keywords == ["test", "document"]


class TestSemanticSection:
    """Tests for SemanticSection model."""

    def test_create_section(self) -> None:
        """Test creating a semantic section."""
        section = SemanticSection(
            title="Introduction",
            content="This is the introduction content.",
            hierarchy_level=1,
            page_start=0,
            page_end=1,
        )

        assert section.title == "Introduction"
        assert section.hierarchy_level == 1
        assert section.is_table is False

    def test_char_count(self) -> None:
        """Test character count property."""
        section = SemanticSection(
            title="Test",
            content="Hello World",  # 11 characters
        )

        assert section.char_count == 11

    def test_word_count(self) -> None:
        """Test word count property."""
        section = SemanticSection(
            title="Test",
            content="This is a test with seven words",
        )

        assert section.word_count == 7

    def test_nested_section(self) -> None:
        """Test nested section with parent."""
        section = SemanticSection(
            title="1.1 Background",
            content="Background content...",
            hierarchy_level=2,
            parent_title="1. Introduction",
        )

        assert section.parent_title == "1. Introduction"
        assert section.hierarchy_level == 2

    def test_table_section(self) -> None:
        """Test section marked as table."""
        section = SemanticSection(
            title="Data Table",
            content="| Col1 | Col2 |\n|---|---|\n| A | B |",
            is_table=True,
        )

        assert section.is_table is True


class TestChunkResult:
    """Tests for ChunkResult model."""

    def test_empty_result(self) -> None:
        """Test empty chunk result."""
        result = ChunkResult()

        assert result.total_sections == 0
        assert result.total_tables == 0
        assert result.total_chars == 0
        assert result.processing_time_ms == 0

    def test_result_with_sections(self) -> None:
        """Test chunk result with sections."""
        sections = [
            SemanticSection(title="S1", content="Content one"),
            SemanticSection(title="S2", content="Content two"),
        ]

        result = ChunkResult(
            sections=sections,
            processing_time_ms=100,
        )

        assert result.total_sections == 2
        assert result.total_chars == len("Content one") + len("Content two")

    def test_result_with_tables(self) -> None:
        """Test chunk result with tables."""
        tables = [
            "| A | B |\n|---|---|\n| 1 | 2 |",
            "| X | Y |\n|---|---|\n| 3 | 4 |",
        ]

        result = ChunkResult(tables=tables)

        assert result.total_tables == 2

    def test_result_with_metadata(self) -> None:
        """Test chunk result with metadata."""
        metadata = PDFMetadata(
            title="Test Doc",
            page_count=5,
        )

        result = ChunkResult(metadata=metadata)

        assert result.metadata.title == "Test Doc"
        assert result.metadata.page_count == 5
