"""Semantic PDF Chunker - Intelligent document chunking for RAG systems."""

__version__ = "0.1.0"

from semantic_pdf_chunker.models import (
    ChunkResult,
    PDFMetadata,
    SemanticSection,
)
from semantic_pdf_chunker.protocols import (
    ChunkerProtocol,
    HeadingDetectorProtocol,
)
from semantic_pdf_chunker.chunker import SemanticChunker
from semantic_pdf_chunker.heading_detector import HeadingDetector
from semantic_pdf_chunker.table_extractor import TableExtractor
from semantic_pdf_chunker.metadata_extractor import MetadataExtractor

__all__ = [
    # Models
    "PDFMetadata",
    "SemanticSection",
    "ChunkResult",
    # Protocols
    "ChunkerProtocol",
    "HeadingDetectorProtocol",
    # Services
    "SemanticChunker",
    "HeadingDetector",
    "TableExtractor",
    "MetadataExtractor",
]
