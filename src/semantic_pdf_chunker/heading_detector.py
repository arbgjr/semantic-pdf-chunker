"""Heading detection for semantic document analysis."""

import logging
import re
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class HeadingPattern:
    """Pattern for detecting headings."""

    pattern: re.Pattern
    level: int
    name: str


class HeadingDetector:
    """Detects section headings in document text.

    Identifies headings based on:
    - Numbered patterns (1., 1.1, 1.1.1)
    - Capitalized lines
    - Common heading patterns
    """

    # Default heading patterns (ordered by specificity)
    DEFAULT_PATTERNS = [
        # Numbered headings: 1.1.1.1 (level 4)
        HeadingPattern(
            re.compile(r"^(\d+\.\d+\.\d+\.\d+)\s+(.+)$", re.MULTILINE),
            level=4,
            name="numbered_4",
        ),
        # Numbered headings: 1.1.1 (level 3)
        HeadingPattern(
            re.compile(r"^(\d+\.\d+\.\d+)\s+(.+)$", re.MULTILINE),
            level=3,
            name="numbered_3",
        ),
        # Numbered headings: 1.1 (level 2)
        HeadingPattern(
            re.compile(r"^(\d+\.\d+)\s+(.+)$", re.MULTILINE),
            level=2,
            name="numbered_2",
        ),
        # Numbered headings: 1. (level 1)
        HeadingPattern(
            re.compile(r"^(\d+\.)\s+(.+)$", re.MULTILINE),
            level=1,
            name="numbered_1",
        ),
        # Roman numerals: I., II., III.
        HeadingPattern(
            re.compile(r"^([IVXLCDM]+\.)\s+(.+)$", re.MULTILINE),
            level=1,
            name="roman",
        ),
        # Letter headings: A., B., C.
        HeadingPattern(
            re.compile(r"^([A-Z]\.)\s+(.+)$", re.MULTILINE),
            level=2,
            name="letter",
        ),
        # ALL CAPS headings (short lines, likely titles)
        HeadingPattern(
            re.compile(r"^([A-Z][A-Z\s]{5,50})$", re.MULTILINE),
            level=1,
            name="caps",
        ),
    ]

    def __init__(
        self,
        patterns: list[HeadingPattern] | None = None,
        min_heading_length: int = 3,
        max_heading_length: int = 200,
    ) -> None:
        """Initialize heading detector.

        Args:
            patterns: Custom heading patterns. Uses defaults if not provided.
            min_heading_length: Minimum heading text length.
            max_heading_length: Maximum heading text length.
        """
        self.patterns = patterns or self.DEFAULT_PATTERNS
        self.min_heading_length = min_heading_length
        self.max_heading_length = max_heading_length

    def detect_headings(self, text: str) -> list[tuple[str, int, int]]:
        """Detect headings in text.

        Args:
            text: Text to analyze.

        Returns:
            List of tuples: (heading_text, hierarchy_level, position).
        """
        headings = []
        seen_positions = set()

        for pattern in self.patterns:
            for match in pattern.pattern.finditer(text):
                position = match.start()

                # Avoid duplicate headings at same position
                if position in seen_positions:
                    continue

                # Extract heading text
                groups = match.groups()
                if len(groups) >= 2:
                    heading_text = f"{groups[0]} {groups[1]}".strip()
                else:
                    heading_text = match.group(0).strip()

                # Validate heading
                if not self._is_valid_heading(heading_text):
                    continue

                headings.append((heading_text, pattern.level, position))
                seen_positions.add(position)

        # Sort by position
        headings.sort(key=lambda h: h[2])

        logger.debug(f"Detected {len(headings)} headings")
        return headings

    def get_hierarchy(self, headings: list[tuple[str, int, int]]) -> dict:
        """Build hierarchy tree from headings.

        Args:
            headings: List of detected headings.

        Returns:
            Dictionary representing the heading hierarchy.
        """
        if not headings:
            return {}

        root = {"title": "Document", "level": 0, "children": [], "position": 0}
        stack = [root]

        for heading_text, level, position in headings:
            node = {
                "title": heading_text,
                "level": level,
                "children": [],
                "position": position,
            }

            # Find appropriate parent
            while len(stack) > 1 and stack[-1]["level"] >= level:
                stack.pop()

            # Add as child of current parent
            stack[-1]["children"].append(node)
            stack.append(node)

        return root

    def get_parent_heading(
        self, headings: list[tuple[str, int, int]], current_index: int
    ) -> str | None:
        """Get parent heading for a given heading.

        Args:
            headings: List of headings.
            current_index: Index of current heading.

        Returns:
            Parent heading text or None.
        """
        if current_index <= 0 or current_index >= len(headings):
            return None

        current_level = headings[current_index][1]

        # Look backwards for first heading with lower level
        for i in range(current_index - 1, -1, -1):
            if headings[i][1] < current_level:
                return headings[i][0]

        return None

    def _is_valid_heading(self, text: str) -> bool:
        """Check if text is a valid heading.

        Args:
            text: Heading text to validate.

        Returns:
            True if valid heading.
        """
        if not text:
            return False

        length = len(text)
        if length < self.min_heading_length or length > self.max_heading_length:
            return False

        # Reject if it looks like a sentence (ends with period after word)
        if re.match(r".*[a-z]\.$", text):
            return False

        # Reject if it's just numbers or punctuation
        if re.match(r"^[\d\s\.\-:]+$", text):
            return False

        return True

    def extract_sections(
        self, text: str, headings: list[tuple[str, int, int]]
    ) -> list[dict]:
        """Extract sections based on headings.

        Args:
            text: Full document text.
            headings: Detected headings.

        Returns:
            List of section dictionaries with title, content, level.
        """
        if not headings:
            # No headings - return entire text as single section
            return [{"title": "Content", "content": text, "level": 1}]

        sections = []
        text_length = len(text)

        for i, (heading_text, level, position) in enumerate(headings):
            # Determine section end
            if i + 1 < len(headings):
                end_position = headings[i + 1][2]
            else:
                end_position = text_length

            # Extract content (skip the heading line itself)
            heading_end = text.find("\n", position)
            if heading_end == -1:
                heading_end = position + len(heading_text)

            content = text[heading_end:end_position].strip()

            sections.append(
                {
                    "title": heading_text,
                    "content": content,
                    "level": level,
                    "parent": self.get_parent_heading(headings, i),
                }
            )

        return sections
