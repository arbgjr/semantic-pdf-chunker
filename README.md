# semantic-pdf-chunker

Semantic PDF chunking for improved RAG retrieval.

## Features

- **Semantic Chunking**: Chunk by logical sections, not fixed sizes
- **Heading Detection**: Automatic detection of numbered and formatted headings
- **Table Extraction**: Extract tables as markdown
- **Metadata Extraction**: Title, author, creation date, keywords
- **Hierarchy Preservation**: Maintain document structure in chunks

## Installation

```bash
pip install semantic-pdf-chunker
```

Or install from GitHub:

```bash
pip install git+https://github.com/arbgjr/semantic-pdf-chunker.git@main
```

## Quick Start

### Basic PDF Chunking

```python
from semantic_pdf_chunker import SemanticChunker

chunker = SemanticChunker()
result = chunker.chunk_pdf("document.pdf")

print(f"Found {result.total_sections} sections")
print(f"Found {result.total_tables} tables")
print(f"Processing time: {result.processing_time_ms}ms")

for section in result.sections:
    print(f"[{section.hierarchy_level}] {section.title}")
    print(f"  {section.content[:100]}...")
```

### Chunk Plain Text

```python
from semantic_pdf_chunker import SemanticChunker

chunker = SemanticChunker()
text = """
1. Introduction

This is the introduction section.

1.1 Background

Background information here.

2. Methods

Description of methods.
"""

sections = chunker.chunk_text(text)
for section in sections:
    print(f"{section.title}: {section.word_count} words")
```

### Custom Configuration

```python
from semantic_pdf_chunker import SemanticChunker

chunker = SemanticChunker(
    min_section_chars=100,     # Minimum section size
    max_section_chars=4000,    # Maximum section size
    overlap_chars=200,         # Overlap between split sections
    extract_tables=True,       # Extract tables separately
)

result = chunker.chunk_pdf("document.pdf")
```

### Extract Tables Only

```python
from semantic_pdf_chunker import TableExtractor

extractor = TableExtractor()
tables = extractor.extract_tables("document.pdf")

for table in tables:
    print(table)  # Markdown formatted table
```

### Extract Metadata Only

```python
from semantic_pdf_chunker import MetadataExtractor

extractor = MetadataExtractor()
metadata = extractor.extract("document.pdf")

print(f"Title: {metadata.title}")
print(f"Author: {metadata.author}")
print(f"Pages: {metadata.page_count}")
print(f"Keywords: {metadata.keywords}")
```

## API Reference

### SemanticChunker

Main chunking class.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `min_section_chars` | `int` | `100` | Minimum characters per section |
| `max_section_chars` | `int` | `4000` | Maximum characters per section |
| `overlap_chars` | `int` | `200` | Overlap between split sections |
| `extract_tables` | `bool` | `True` | Extract tables separately |

**Methods:**

| Method | Description |
|--------|-------------|
| `chunk_pdf(path)` | Chunk PDF file |
| `chunk_text(text)` | Chunk plain text |

### ChunkResult

Result of chunking operation.

| Field | Type | Description |
|-------|------|-------------|
| `sections` | `list[SemanticSection]` | Extracted sections |
| `tables` | `list[str]` | Tables in markdown |
| `metadata` | `PDFMetadata` | Document metadata |
| `processing_time_ms` | `int` | Processing time |

### SemanticSection

A semantic section from the document.

| Field | Type | Description |
|-------|------|-------------|
| `title` | `str` | Section heading |
| `content` | `str` | Section text |
| `hierarchy_level` | `int` | Depth in hierarchy (1=top) |
| `page_start` | `int` | Start page (0-indexed) |
| `page_end` | `int` | End page (0-indexed) |
| `parent_title` | `str\|None` | Parent section title |
| `is_table` | `bool` | Whether section is a table |

### PDFMetadata

Document metadata.

| Field | Type | Description |
|-------|------|-------------|
| `title` | `str\|None` | Document title |
| `author` | `str\|None` | Document author |
| `creation_date` | `datetime\|None` | Creation date |
| `page_count` | `int` | Number of pages |
| `source_path` | `str` | File path |
| `keywords` | `list[str]` | Document keywords |

## Heading Detection

The heading detector recognizes:

- **Numbered headings**: `1.`, `1.1`, `1.1.1`, etc.
- **Roman numerals**: `I.`, `II.`, `III.`, etc.
- **Letter headings**: `A.`, `B.`, `C.`, etc.
- **ALL CAPS**: Short capitalized lines

Custom patterns can be added via the `HeadingDetector` class.

## RAG Integration

For RAG systems, semantic chunking provides better retrieval than fixed-size chunks:

```python
from semantic_pdf_chunker import SemanticChunker

chunker = SemanticChunker(
    min_section_chars=200,   # Ensure meaningful chunks
    max_section_chars=2000,  # Fit in context windows
    overlap_chars=100,       # Maintain context continuity
)

result = chunker.chunk_pdf("knowledge_base.pdf")

# Each section is a semantic unit
for section in result.sections:
    # Store in vector database
    embedding = embed(section.content)
    store(
        text=section.content,
        metadata={
            "title": section.title,
            "hierarchy": section.hierarchy_level,
            "parent": section.parent_title,
        }
    )
```

## Development

```bash
# Clone repository
git clone https://github.com/arbgjr/semantic-pdf-chunker.git
cd semantic-pdf-chunker

# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run tests with coverage
pytest --cov=semantic_pdf_chunker --cov-report=html

# Type checking
mypy src/

# Linting
ruff check src/
```

## License

MIT License
