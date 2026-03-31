"""Tests for PDF parsing, rendering, and placeholder helpers."""

from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]

import sys

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from service.core.pdf_tools import (  # noqa: E402
    count_pages,
    create_placeholder_png,
    extract_images,
    extract_text_fragments,
    has_embedded_images,
    parse_pdf_version,
    split_text_by_page,
)


class PdfToolsTests(unittest.TestCase):
    """Verify the lower-level PDF helper behavior used by the workflow."""
    def setUp(self) -> None:
        self.input_pdf = REPO_ROOT / "tests" / "fixtures" / "input" / "minimal.pdf"
        self.data = self.input_pdf.read_bytes()
        self.temp_dir = Path(tempfile.mkdtemp(prefix="pdf-tools-"))

    def tearDown(self) -> None:
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_parse_pdf_version_and_page_count(self) -> None:
        self.assertEqual(parse_pdf_version(self.data), "1.4")
        self.assertEqual(count_pages(self.data), 1)

    def test_extract_text_fragments_reads_literal_strings(self) -> None:
        fragments = extract_text_fragments(self.data)
        self.assertEqual(fragments, ["Hello PDF Workflow", "This is a sample report."])

    def test_has_embedded_images_false_for_minimal_fixture(self) -> None:
        self.assertFalse(has_embedded_images(self.data))

    def test_split_text_by_page_creates_page_records(self) -> None:
        pages = split_text_by_page(["alpha", "beta"], 2)
        self.assertEqual(len(pages), 2)
        self.assertEqual(pages[0]["page_number"], 1)
        self.assertEqual(pages[0]["text"], "alpha")
        self.assertEqual(pages[1]["text"], "beta")

    def test_create_placeholder_png_writes_png_signature(self) -> None:
        png_path = self.temp_dir / "page_01.png"
        create_placeholder_png(png_path, page_number=1)
        self.assertTrue(png_path.exists())
        self.assertEqual(png_path.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")

    def test_extract_images_returns_empty_index_for_text_only_pdf(self) -> None:
        image_index, warnings = extract_images(self.data, self.temp_dir / "images")
        self.assertEqual(image_index, [])
        self.assertEqual(warnings, [])


if __name__ == "__main__":
    unittest.main()
