"""Pytest configuration and fixtures for semantic-pdf-chunker tests."""

import tempfile
from pathlib import Path

import pytest
from pypdf import PdfWriter


@pytest.fixture
def temp_dir() -> Path:
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def sample_pdf(temp_dir: Path) -> Path:
    """Create a sample PDF with minimal content."""
    pdf_path = temp_dir / "sample.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    writer.add_blank_page(width=612, height=792)

    with open(pdf_path, "wb") as f:
        writer.write(f)

    return pdf_path


@pytest.fixture
def structured_text() -> str:
    """Sample text with clear section structure."""
    return """
1. Introduction

This is the introduction section with some important content
that spans multiple lines and provides context for the document.

1.1 Background

The background section provides historical context and relevant
information that helps understand the main topics.

1.2 Scope

This document covers the following topics and areas of interest
that are relevant to the overall discussion.

2. Main Content

This section contains the primary content of the document with
detailed explanations and examples.

2.1 First Topic

Detailed discussion of the first main topic with supporting
information and evidence.

2.2 Second Topic

Exploration of the second topic with analysis and conclusions.

3. Conclusion

Final summary and conclusions based on the content presented
in the previous sections.
"""


@pytest.fixture
def unstructured_text() -> str:
    """Sample text without clear section headings."""
    return """
This is a paragraph of text that doesn't have clear section headings.
It just flows from one topic to another without formal structure.

Here is another paragraph that continues the discussion. It contains
information about various topics but lacks numbered or capitalized
headings that would indicate sections.

The text continues with more content that would need to be chunked
based on paragraph boundaries rather than semantic sections.

Finally, there is a concluding paragraph that wraps up the content
without any formal section markers.
"""
