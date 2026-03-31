"""PDF inspection, rendering, text extraction, and image extraction helpers."""

from __future__ import annotations

import re
import struct
import zlib
from pathlib import Path
from typing import Any

try:
    import fitz  # type: ignore
except ImportError:  # pragma: no cover - exercised when PyMuPDF is unavailable
    fitz = None

try:
    from pypdf import PdfReader  # type: ignore
except ImportError:  # pragma: no cover - exercised when pypdf is unavailable
    PdfReader = None


def parse_pdf_version(data: bytes) -> str:
    """Parse the PDF header and return the declared version string."""
    header = data.splitlines()[0] if data else b""
    match = re.match(br"%PDF-(\d\.\d)", header)
    return match.group(1).decode("ascii") if match else "unknown"


def count_pages(data: bytes, pdf_path: Path | None = None) -> int:
    """Count PDF pages using native libraries first, then byte heuristics."""
    if pdf_path is not None and PdfReader is not None:
        try:
            reader = PdfReader(str(pdf_path))
            return max(len(reader.pages), 1)
        except Exception:
            pass
    matches = re.findall(br"/Type\s*/Page\b", data)
    return max(len(matches), 1)


def has_embedded_images(data: bytes, pdf_path: Path | None = None) -> bool:
    """Return whether the PDF appears to contain embedded image objects."""
    if pdf_path is not None and fitz is not None:
        try:
            with fitz.open(pdf_path) as doc:
                return any(page.get_images(full=True) for page in doc)
        except Exception:
            pass
    return b"/Subtype /Image" in data


def _extract_literal_strings(buffer: bytes) -> list[str]:
    """Extract literal string values from a PDF-like byte stream."""
    results: list[str] = []
    current = bytearray()
    depth = 0
    escaping = False

    for byte in buffer:
        if depth == 0:
            if byte == ord("("):
                depth = 1
                current = bytearray()
            continue

        if escaping:
            current.append(byte)
            escaping = False
            continue

        if byte == ord("\\"):
            escaping = True
            continue

        if byte == ord("("):
            depth += 1
            current.append(byte)
            continue

        if byte == ord(")"):
            depth -= 1
            if depth == 0:
                text = current.decode("latin-1", errors="ignore").strip()
                if text:
                    results.append(text)
                current = bytearray()
            else:
                current.append(byte)
            continue

        current.append(byte)

    return results


def _iter_candidate_streams(data: bytes) -> list[bytes]:
    """Yield candidate byte streams that may contain extractable PDF text."""
    streams = [data]
    for match in re.finditer(br"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        stream = match.group(1)
        header = data[max(0, match.start() - 512): match.start()]
        if b"/FlateDecode" in header:
            try:
                streams.append(zlib.decompress(stream))
            except zlib.error:
                continue
        else:
            streams.append(stream)
    return streams


def extract_text_fragments(data: bytes, pdf_path: Path | None = None) -> list[str]:
    """Extract line-like text fragments from a PDF."""
    if pdf_path is not None and PdfReader is not None:
        try:
            reader = PdfReader(str(pdf_path))
            fragments: list[str] = []
            for page in reader.pages:
                text = (page.extract_text() or "").strip()
                if not text:
                    continue
                for fragment in text.splitlines():
                    normalized = " ".join(fragment.split()).strip()
                    if normalized:
                        fragments.append(normalized)
            if fragments:
                return fragments
        except Exception:
            pass

    fragments: list[str] = []
    seen: set[str] = set()
    for buffer in _iter_candidate_streams(data):
        for fragment in _extract_literal_strings(buffer):
            normalized = " ".join(fragment.split())
            if len(normalized) < 2:
                continue
            if sum(char.isprintable() for char in normalized) / len(normalized) < 0.9:
                continue
            if normalized not in seen:
                seen.add(normalized)
                fragments.append(normalized)
    return fragments


def extract_text_pages(input_pdf: Path) -> list[dict[str, Any]]:
    """Extract page-by-page text records from a PDF."""
    data = input_pdf.read_bytes()
    page_count = count_pages(data, input_pdf)

    if PdfReader is not None:
        try:
            reader = PdfReader(str(input_pdf))
            pages: list[dict[str, Any]] = []
            for index, page in enumerate(reader.pages, start=1):
                raw_text = (page.extract_text() or "").strip()
                normalized_lines = [" ".join(line.split()).strip() for line in raw_text.splitlines() if line.strip()]
                text = "\n\n".join(normalized_lines).strip()
                pages.append(
                    {
                        "page_number": index,
                        "text": text,
                        "char_count": len(text),
                        "extraction_confidence": "high" if text else "low",
                    }
                )
            if pages:
                return pages
        except Exception:
            pass

    fragments = extract_text_fragments(data)
    return split_text_by_page(fragments, page_count)


def split_text_by_page(fragments: list[str], page_count: int) -> list[dict[str, Any]]:
    """Distribute loose text fragments across a known page count."""
    if not fragments:
        return [
            {
                "page_number": page_number,
                "text": "",
                "char_count": 0,
                "extraction_confidence": "low",
            }
            for page_number in range(1, page_count + 1)
        ]

    chunk_size = max(1, (len(fragments) + page_count - 1) // page_count)
    pages: list[dict[str, Any]] = []
    for index in range(page_count):
        chunk = fragments[index * chunk_size: (index + 1) * chunk_size]
        text = "\n\n".join(chunk).strip()
        pages.append(
            {
                "page_number": index + 1,
                "text": text,
                "char_count": len(text),
                "extraction_confidence": "medium" if text else "low",
            }
        )
    return pages


def _png_chunk(kind: bytes, payload: bytes) -> bytes:
    """Build a PNG chunk with a valid CRC."""
    crc = zlib.crc32(kind + payload) & 0xFFFFFFFF
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", crc)


def create_placeholder_png(path: Path, page_number: int, width: int = 600, height: int = 800) -> Path:
    """Create a deterministic placeholder PNG for a page."""
    seed = (page_number * 53) % 255
    color = bytes([(seed + 40) % 255, (seed + 110) % 255, (seed + 180) % 255])
    row = b"\x00" + (color * width)
    raw = row * height
    payload = [
        b"\x89PNG\r\n\x1a\n",
        _png_chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)),
        _png_chunk(b"IDAT", zlib.compress(raw, level=9)),
        _png_chunk(b"IEND", b""),
    ]
    path.write_bytes(b"".join(payload))
    return path


def render_pdf_pages(input_pdf: Path, output_dir: Path) -> tuple[list[dict[str, Any]], list[str]]:
    """Render each PDF page to a screenshot image, with placeholder fallback."""
    output_dir.mkdir(parents=True, exist_ok=True)
    rendered_pages: list[dict[str, Any]] = []
    warnings: list[str] = []

    if fitz is not None:
        try:
            with fitz.open(input_pdf) as doc:
                for page_number, page in enumerate(doc, start=1):
                    pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                    path = output_dir / f"page_{page_number:02d}.png"
                    pixmap.save(path)
                    rendered_pages.append(
                        {
                            "page_number": page_number,
                            "filename": path.name,
                            "path": str(path),
                            "width": pixmap.width,
                            "height": pixmap.height,
                            "render_mode": "pymupdf",
                        }
                    )
                if rendered_pages:
                    return rendered_pages, warnings
        except Exception as exc:
            warnings.append(f"PyMuPDF rendering failed: {exc}")

    data = input_pdf.read_bytes()
    for page_number in range(1, count_pages(data, input_pdf) + 1):
        path = output_dir / f"page_{page_number:02d}.png"
        create_placeholder_png(path, page_number)
        rendered_pages.append(
            {
                "page_number": page_number,
                "filename": path.name,
                "path": str(path),
                "width": 600,
                "height": 800,
                "render_mode": "placeholder",
            }
        )
    warnings.append("Fell back to placeholder screenshots because PyMuPDF is unavailable.")
    return rendered_pages, warnings


def extract_images(data: bytes, output_dir: Path, pdf_path: Path | None = None) -> tuple[list[dict[str, Any]], list[str]]:
    """Extract embedded images from a PDF into an output directory."""
    output_dir.mkdir(parents=True, exist_ok=True)
    image_index: list[dict[str, Any]] = []
    warnings: list[str] = []
    image_counter = 0

    if pdf_path is not None and fitz is not None:
        try:
            with fitz.open(pdf_path) as doc:
                for page_number, page in enumerate(doc, start=1):
                    for image_info in page.get_images(full=True):
                        xref = image_info[0]
                        extracted = doc.extract_image(xref)
                        extension = extracted.get("ext", "bin")
                        if extension == "jpeg":
                            extension = "jpg"
                        image_counter += 1
                        image_id = f"image_{image_counter:03d}"
                        filename = f"{image_id}.{extension}"
                        path = output_dir / filename
                        path.write_bytes(extracted["image"])
                        image_index.append(
                            {
                                "image_id": image_id,
                                "filename": filename,
                                "path": str(path),
                                "extension": extension,
                                "page_number": page_number,
                                "width": extracted.get("width"),
                                "height": extracted.get("height"),
                                "type_hint": "image",
                                "extraction_method": "pymupdf",
                                "source_object": xref,
                            }
                        )
            return image_index, warnings
        except Exception as exc:
            warnings.append(f"PyMuPDF image extraction failed: {exc}")

    for match in re.finditer(br"(\d+)\s+(\d+)\s+obj(.*?)endobj", data, re.S):
        body = match.group(3)
        if b"/Subtype /Image" not in body:
            continue

        stream_match = re.search(br"stream\r?\n(.*?)\r?\nendstream", body, re.S)
        if not stream_match:
            warnings.append(f"Image object {match.group(1).decode('ascii')} has no readable stream")
            continue

        extension = None
        if b"/DCTDecode" in body:
            extension = "jpg"
        elif b"/JPXDecode" in body:
            extension = "jp2"

        if extension is None:
            warnings.append(
                f"Skipped image object {match.group(1).decode('ascii')} because its filter is not supported without extra dependencies"
            )
            continue

        image_counter += 1
        image_id = f"image_{image_counter:03d}"
        filename = f"{image_id}.{extension}"
        path = output_dir / filename
        path.write_bytes(stream_match.group(1))
        width_match = re.search(br"/Width\s+(\d+)", body)
        height_match = re.search(br"/Height\s+(\d+)", body)

        image_index.append(
            {
                "image_id": image_id,
                "filename": filename,
                "path": str(path),
                "extension": extension,
                "page_number": None,
                "width": int(width_match.group(1)) if width_match else None,
                "height": int(height_match.group(1)) if height_match else None,
                "type_hint": "image",
                "extraction_method": "direct-pdf-stream",
                "source_object": int(match.group(1)),
            }
        )

    return image_index, warnings
