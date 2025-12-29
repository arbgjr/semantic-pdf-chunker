"""Integration tests for PDF processing."""

from pathlib import Path

import pytest
from pypdf import PdfWriter

from semantic_pdf_chunker.chunker import SemanticChunker
from semantic_pdf_chunker.metadata_extractor import MetadataExtractor
from semantic_pdf_chunker.table_extractor import TableExtractor


class TestMetadataExtractorIntegration:
    """Integration tests for MetadataExtractor."""

    def test_extract_from_pdf(self, sample_pdf: Path) -> None:
        """Test extracting metadata from PDF."""
        extractor = MetadataExtractor()
        metadata = extractor.extract(str(sample_pdf))

        assert metadata.page_count == 2
        assert metadata.source_path == str(sample_pdf.absolute())

    def test_extract_nonexistent(self) -> None:
        """Test extracting from nonexistent PDF."""
        extractor = MetadataExtractor()

        with pytest.raises(FileNotFoundError):
            extractor.extract("/nonexistent/file.pdf")

    def test_get_page_count(self, sample_pdf: Path) -> None:
        """Test getting page count."""
        extractor = MetadataExtractor()
        count = extractor.get_page_count(str(sample_pdf))

        assert count == 2


class TestTableExtractorIntegration:
    """Integration tests for TableExtractor."""

    def test_extract_from_pdf_no_tables(self, sample_pdf: Path) -> None:
        """Test extracting from PDF without tables."""
        extractor = TableExtractor()
        tables = extractor.extract_tables(str(sample_pdf))

        # Empty PDF should have no tables
        assert tables == []

    def test_extract_nonexistent(self) -> None:
        """Test extracting from nonexistent PDF."""
        extractor = TableExtractor()

        with pytest.raises(FileNotFoundError):
            extractor.extract_tables("/nonexistent/file.pdf")

    def test_get_table_count(self, sample_pdf: Path) -> None:
        """Test getting table count."""
        extractor = TableExtractor()
        count = extractor.get_table_count(str(sample_pdf))

        assert count == 0


class TestSemanticChunkerPDFIntegration:
    """Integration tests for SemanticChunker with PDFs."""

    def test_chunk_empty_pdf(self, sample_pdf: Path) -> None:
        """Test chunking empty PDF."""
        chunker = SemanticChunker()
        result = chunker.chunk_pdf(str(sample_pdf))

        assert result.metadata.page_count == 2
        assert result.processing_time_ms >= 0

    def test_chunk_pdf_with_tables_disabled(self, sample_pdf: Path) -> None:
        """Test chunking with table extraction disabled."""
        chunker = SemanticChunker(extract_tables=False)
        result = chunker.chunk_pdf(str(sample_pdf))

        assert result.tables == []

    def test_chunk_result_completeness(self, sample_pdf: Path) -> None:
        """Test that chunk result has all expected fields."""
        chunker = SemanticChunker()
        result = chunker.chunk_pdf(str(sample_pdf))

        # Check all fields exist
        assert hasattr(result, "sections")
        assert hasattr(result, "tables")
        assert hasattr(result, "metadata")
        assert hasattr(result, "processing_time_ms")

        # Check metadata fields
        assert hasattr(result.metadata, "title")
        assert hasattr(result.metadata, "author")
        assert hasattr(result.metadata, "page_count")
        assert hasattr(result.metadata, "source_path")


class TestEndToEndPDFProcessing:
    """End-to-end tests for PDF processing pipeline."""

    def test_full_pipeline(self, temp_dir: Path) -> None:
        """Test full processing pipeline."""
        # Create a PDF
        pdf_path = temp_dir / "test.pdf"
        writer = PdfWriter()
        writer.add_blank_page(width=612, height=792)
        with open(pdf_path, "wb") as f:
            writer.write(f)

        # Process it
        chunker = SemanticChunker()
        result = chunker.chunk_pdf(str(pdf_path))

        # Verify results
        assert result.metadata.page_count == 1
        assert result.metadata.source_path == str(pdf_path.absolute())
        assert result.processing_time_ms >= 0
