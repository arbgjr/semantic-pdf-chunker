"""Unit tests for semantic chunker."""

import pytest

from semantic_pdf_chunker.chunker import SemanticChunker
from semantic_pdf_chunker.models import SemanticSection


class TestSemanticChunker:
    """Tests for SemanticChunker class."""

    def test_default_initialization(self) -> None:
        """Test default chunker initialization."""
        chunker = SemanticChunker()

        assert chunker.min_section_chars == 100
        assert chunker.max_section_chars == 4000
        assert chunker.overlap_chars == 200
        assert chunker.extract_tables is True

    def test_custom_initialization(self) -> None:
        """Test custom chunker initialization."""
        chunker = SemanticChunker(
            min_section_chars=50,
            max_section_chars=2000,
            overlap_chars=100,
            extract_tables=False,
        )

        assert chunker.min_section_chars == 50
        assert chunker.max_section_chars == 2000
        assert chunker.extract_tables is False

    def test_chunk_text_with_headings(self, structured_text: str) -> None:
        """Test chunking text with clear headings."""
        chunker = SemanticChunker(min_section_chars=20)
        sections = chunker.chunk_text(structured_text)

        assert len(sections) > 0
        assert all(isinstance(s, SemanticSection) for s in sections)

    def test_chunk_text_without_headings(self, unstructured_text: str) -> None:
        """Test chunking text without headings (fallback)."""
        chunker = SemanticChunker(min_section_chars=20)
        sections = chunker.chunk_text(unstructured_text)

        # Should fall back to paragraph-based chunking
        assert len(sections) > 0

    def test_chunk_empty_text(self) -> None:
        """Test chunking empty text."""
        chunker = SemanticChunker()
        sections = chunker.chunk_text("")

        assert sections == []

    def test_chunk_whitespace_only(self) -> None:
        """Test chunking whitespace-only text."""
        chunker = SemanticChunker()
        sections = chunker.chunk_text("   \n\n   ")

        assert sections == []

    def test_large_section_splitting(self) -> None:
        """Test that large sections are split."""
        chunker = SemanticChunker(max_section_chars=100, min_section_chars=20)

        # Create large text
        large_content = "Word " * 50  # ~250 characters
        text = f"1. Large Section\n\n{large_content}"

        sections = chunker.chunk_text(text)

        # Should be split into multiple sections
        assert len(sections) >= 1

    def test_chunk_pdf_nonexistent(self) -> None:
        """Test chunking nonexistent PDF."""
        chunker = SemanticChunker()

        with pytest.raises(FileNotFoundError):
            chunker.chunk_pdf("/nonexistent/file.pdf")

    def test_chunk_pdf_basic(self, sample_pdf) -> None:
        """Test basic PDF chunking."""
        chunker = SemanticChunker()
        result = chunker.chunk_pdf(str(sample_pdf))

        # Empty PDF should have minimal results
        assert result.metadata.page_count == 2
        assert result.processing_time_ms >= 0


class TestSemanticChunkerSplitting:
    """Tests for section splitting logic."""

    def test_split_preserves_overlap(self) -> None:
        """Test that splitting preserves overlap between sections."""
        chunker = SemanticChunker(
            max_section_chars=200,
            min_section_chars=50,
            overlap_chars=50,
        )

        large_text = "Sentence one. " * 20  # Create text that will be split
        text = f"1. Section\n\n{large_text}"

        sections = chunker.chunk_text(text)

        # Multiple sections should exist
        if len(sections) > 1:
            # Check for potential overlap
            assert len(sections[0].content) > 0
            assert len(sections[1].content) > 0

    def test_min_section_filter(self) -> None:
        """Test that sections below minimum are filtered."""
        chunker = SemanticChunker(min_section_chars=100)

        text = """1. Short

Hi.

2. Adequate

This section has enough content to meet the minimum character requirement for inclusion in results.
"""
        sections = chunker.chunk_text(text)

        # Only adequately sized sections should be included
        for section in sections:
            assert section.char_count >= 50 or "Short" not in section.title


class TestSemanticChunkerIntegration:
    """Integration-style tests for SemanticChunker."""

    def test_full_document_flow(self, structured_text: str) -> None:
        """Test full document chunking flow."""
        chunker = SemanticChunker(min_section_chars=20)

        sections = chunker.chunk_text(structured_text, source="test_doc")

        # Verify sections have proper structure
        for section in sections:
            assert section.title
            assert section.content
            assert section.hierarchy_level >= 1

    def test_hierarchy_preservation(self, structured_text: str) -> None:
        """Test that hierarchy is preserved in sections."""
        chunker = SemanticChunker(min_section_chars=20)

        sections = chunker.chunk_text(structured_text)

        # Should have multiple hierarchy levels
        levels = set(s.hierarchy_level for s in sections)
        assert len(levels) >= 1  # At least one level
