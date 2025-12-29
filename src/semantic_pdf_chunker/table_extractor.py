"""Table extraction from PDF documents."""

import logging
from pathlib import Path

import pdfplumber

logger = logging.getLogger(__name__)


class TableExtractor:
    """Extracts tables from PDF documents and converts to markdown."""

    def __init__(
        self,
        min_rows: int = 2,
        min_cols: int = 2,
        include_header: bool = True,
    ) -> None:
        """Initialize table extractor.

        Args:
            min_rows: Minimum rows to consider as table.
            min_cols: Minimum columns to consider as table.
            include_header: Whether to treat first row as header.
        """
        self.min_rows = min_rows
        self.min_cols = min_cols
        self.include_header = include_header

    def extract_tables(self, pdf_path: str) -> list[str]:
        """Extract all tables from PDF.

        Args:
            pdf_path: Path to PDF file.

        Returns:
            List of tables in markdown format.
        """
        path = Path(pdf_path)
        if not path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

        tables = []

        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    page_tables = self._extract_from_page(page, page_num)
                    tables.extend(page_tables)

            logger.info(f"Extracted {len(tables)} tables from {pdf_path}")
            return tables

        except Exception as e:
            logger.error(f"Failed to extract tables from {pdf_path}: {e}")
            raise

    def extract_tables_from_page(self, pdf_path: str, page_num: int) -> list[str]:
        """Extract tables from specific page.

        Args:
            pdf_path: Path to PDF file.
            page_num: Page number (0-indexed).

        Returns:
            List of tables in markdown format.
        """
        path = Path(pdf_path)
        if not path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

        try:
            with pdfplumber.open(pdf_path) as pdf:
                if page_num >= len(pdf.pages):
                    raise ValueError(f"Page {page_num} does not exist in PDF")

                page = pdf.pages[page_num]
                return self._extract_from_page(page, page_num)

        except Exception as e:
            logger.error(f"Failed to extract tables from page {page_num}: {e}")
            raise

    def _extract_from_page(self, page, page_num: int) -> list[str]:
        """Extract tables from a pdfplumber page.

        Args:
            page: pdfplumber page object.
            page_num: Page number for logging.

        Returns:
            List of markdown tables.
        """
        tables = []
        raw_tables = page.extract_tables()

        for table_idx, table in enumerate(raw_tables):
            if not self._is_valid_table(table):
                continue

            markdown = self._to_markdown(table)
            if markdown:
                tables.append(markdown)
                logger.debug(f"Extracted table {table_idx} from page {page_num}")

        return tables

    def _is_valid_table(self, table: list[list]) -> bool:
        """Check if table meets minimum requirements.

        Args:
            table: Raw table data.

        Returns:
            True if table is valid.
        """
        if not table:
            return False

        row_count = len(table)
        if row_count < self.min_rows:
            return False

        # Check column count (use first row)
        col_count = len(table[0]) if table[0] else 0
        if col_count < self.min_cols:
            return False

        # Check for non-empty content
        has_content = any(
            any(cell and str(cell).strip() for cell in row) for row in table
        )

        return has_content

    def _to_markdown(self, table: list[list]) -> str:
        """Convert table to markdown format.

        Args:
            table: Raw table data.

        Returns:
            Markdown formatted table.
        """
        if not table:
            return ""

        lines = []

        # Process each row
        for row_idx, row in enumerate(table):
            # Clean cells
            cells = [self._clean_cell(cell) for cell in row]

            # Create row
            line = "| " + " | ".join(cells) + " |"
            lines.append(line)

            # Add separator after header row
            if row_idx == 0 and self.include_header:
                separator = "| " + " | ".join(["---"] * len(cells)) + " |"
                lines.append(separator)

        return "\n".join(lines)

    def _clean_cell(self, cell) -> str:
        """Clean and format cell content.

        Args:
            cell: Raw cell value.

        Returns:
            Cleaned cell string.
        """
        if cell is None:
            return ""

        text = str(cell).strip()

        # Remove newlines within cells
        text = text.replace("\n", " ")

        # Escape pipe characters
        text = text.replace("|", "\\|")

        # Limit cell length
        max_length = 100
        if len(text) > max_length:
            text = text[: max_length - 3] + "..."

        return text

    def get_table_count(self, pdf_path: str) -> int:
        """Get count of tables in PDF without full extraction.

        Args:
            pdf_path: Path to PDF file.

        Returns:
            Number of tables.
        """
        count = 0

        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    raw_tables = page.extract_tables()
                    count += sum(
                        1 for table in raw_tables if self._is_valid_table(table)
                    )
        except Exception as e:
            logger.warning(f"Failed to count tables: {e}")

        return count
