"""Unit tests for heading detector."""

import pytest

from semantic_pdf_chunker.heading_detector import HeadingDetector


class TestHeadingDetector:
    """Tests for HeadingDetector class."""

    def test_default_initialization(self) -> None:
        """Test default detector initialization."""
        detector = HeadingDetector()

        assert detector.min_heading_length == 3
        assert detector.max_heading_length == 200
        assert len(detector.patterns) > 0

    def test_detect_numbered_headings(self) -> None:
        """Test detection of numbered headings."""
        detector = HeadingDetector()
        text = """
1. Introduction

Some content here.

2. Methods

More content.
"""
        headings = detector.detect_headings(text)

        assert len(headings) >= 2
        # Check that we found numbered headings
        heading_texts = [h[0] for h in headings]
        assert any("Introduction" in h for h in heading_texts)

    def test_detect_nested_numbered_headings(self) -> None:
        """Test detection of nested numbered headings."""
        detector = HeadingDetector()
        text = """
1. Main Section

1.1 Subsection

1.1.1 Sub-subsection

1.2 Another Subsection
"""
        headings = detector.detect_headings(text)

        # Should detect multiple levels
        levels = [h[1] for h in headings]
        assert 1 in levels  # Level 1
        assert 2 in levels  # Level 2

    def test_detect_caps_headings(self) -> None:
        """Test detection of ALL CAPS headings."""
        detector = HeadingDetector()
        text = """
EXECUTIVE SUMMARY

This is the summary content.

INTRODUCTION

This is the introduction.
"""
        headings = detector.detect_headings(text)

        # Should detect caps headings
        assert len(headings) >= 2

    def test_no_headings_in_plain_text(self) -> None:
        """Test that plain text without structure returns few/no headings."""
        detector = HeadingDetector()
        text = """
This is just a regular paragraph without any headings.
It continues with more text that flows naturally.
There are no numbered sections or capitalized titles.
"""
        headings = detector.detect_headings(text)

        # Should find few or no headings
        assert len(headings) <= 1

    def test_get_hierarchy(self) -> None:
        """Test building hierarchy from headings."""
        detector = HeadingDetector()
        headings = [
            ("1. Introduction", 1, 0),
            ("1.1 Background", 2, 50),
            ("1.2 Scope", 2, 100),
            ("2. Methods", 1, 150),
        ]

        hierarchy = detector.get_hierarchy(headings)

        assert hierarchy["title"] == "Document"
        assert len(hierarchy["children"]) == 2  # Two level-1 sections

    def test_get_parent_heading(self) -> None:
        """Test getting parent heading."""
        detector = HeadingDetector()
        headings = [
            ("1. Introduction", 1, 0),
            ("1.1 Background", 2, 50),
            ("1.2 Scope", 2, 100),
        ]

        parent = detector.get_parent_heading(headings, 1)  # Parent of "1.1 Background"

        assert parent == "1. Introduction"

    def test_get_parent_heading_no_parent(self) -> None:
        """Test getting parent when no parent exists."""
        detector = HeadingDetector()
        headings = [
            ("1. Introduction", 1, 0),
            ("2. Methods", 1, 50),
        ]

        parent = detector.get_parent_heading(headings, 1)

        assert parent is None  # Same level, no parent

    def test_extract_sections(self) -> None:
        """Test extracting sections from text."""
        detector = HeadingDetector()
        text = """1. Introduction

Introduction content here.

2. Methods

Methods content here.
"""
        headings = detector.detect_headings(text)
        sections = detector.extract_sections(text, headings)

        assert len(sections) >= 2
        assert sections[0]["title"]
        assert sections[0]["content"]

    def test_extract_sections_no_headings(self) -> None:
        """Test extracting sections with no headings."""
        detector = HeadingDetector()
        text = "Just some plain text without headings."

        sections = detector.extract_sections(text, [])

        assert len(sections) == 1
        assert sections[0]["title"] == "Content"


class TestHeadingDetectorEdgeCases:
    """Edge case tests for HeadingDetector."""

    def test_empty_text(self) -> None:
        """Test with empty text."""
        detector = HeadingDetector()
        headings = detector.detect_headings("")

        assert headings == []

    def test_very_long_heading(self) -> None:
        """Test rejection of very long headings."""
        detector = HeadingDetector(max_heading_length=50)
        text = "1. " + "A" * 100 + "\n\nContent."

        headings = detector.detect_headings(text)

        # Should reject the overly long heading
        assert len(headings) == 0

    def test_heading_too_short(self) -> None:
        """Test rejection of very short headings."""
        detector = HeadingDetector(min_heading_length=10)
        text = "1. Hi\n\nContent."

        headings = detector.detect_headings(text)

        # Should reject the short heading
        assert len(headings) == 0
