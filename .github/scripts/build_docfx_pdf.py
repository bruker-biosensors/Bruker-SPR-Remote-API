#!/usr/bin/env python3
"""Build the DocFX PDF and replace its navigation outline with heading bookmarks."""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
import uuid
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.generic import Fit, NameObject


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "docfx-documentation"
PDF_PATH = OUTPUT_DIR / "API_Doku.pdf"
MARKER_PREFIX = "https://docfx-outline.invalid/docfx-pdf-outline/"
HEADING_RE = re.compile(
    r"(?P<opening><h(?P<level>[1-6])\b[^>]*>)(?P<body>.*?)(?P<closing></h(?P=level)\s*>)",
    re.IGNORECASE | re.DOTALL,
)
STYLE_RE = re.compile(r"</head\s*>", re.IGNORECASE)


@dataclass(frozen=True)
class HeadingMarker:
    uri: str
    order: int
    level: int
    title: str


@dataclass(frozen=True)
class PdfHeading:
    marker: HeadingMarker
    page_number: int
    left: float
    top: float


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._ignored = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in {"script", "style"}:
            self._ignored += 1

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in {"script", "style"} and self._ignored:
            self._ignored -= 1

    def handle_data(self, data: str) -> None:
        if not self._ignored:
            self.parts.append(data)


class _StartTagParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tag: str | None = None
        self.attributes: list[tuple[str, str | None]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.tag = tag.lower()
        self.attributes = attrs


def _plain_heading_text(markup: str) -> str:
    extractor = _TextExtractor()
    extractor.feed(markup)
    return " ".join(" ".join(extractor.parts).split())


def _is_section_heading(opening: str, level: int) -> bool:
    if level != 4:
        return False
    parser = _StartTagParser()
    parser.feed(opening)
    return parser.tag == "h4" and any(
        name.lower() == "class" and value is not None and "section" in value.split()
        for name, value in parser.attributes
    )


def _add_heading_class(opening: str) -> str:
    class_match = re.search(r"\bclass\s*=\s*([\"'])(.*?)\1", opening, re.IGNORECASE)
    if class_match:
        classes = class_match.group(2).split()
        if "docfx-pdf-outline-heading" not in classes:
            classes.append("docfx-pdf-outline-heading")
        return opening[:class_match.start(2)] + " ".join(classes) + opening[class_match.end(2):]
    return opening[:-1] + ' class="docfx-pdf-outline-heading">'


def instrument_html(content: str, first_order: int, run_id: str) -> tuple[str, list[HeadingMarker]]:
    """Add invisible link rectangles to headings so PDF coordinates can be recovered."""
    markers: list[HeadingMarker] = []

    def replace_heading(match: re.Match[str]) -> str:
        level = int(match.group("level"))
        if _is_section_heading(match.group("opening"), level):
            return match.group(0)
        title = _plain_heading_text(match.group("body")) or "Untitled heading"
        order = first_order + len(markers)
        uri = f"{MARKER_PREFIX}{run_id}/{order}"
        markers.append(HeadingMarker(uri=uri, order=order, level=level, title=title))
        opening = _add_heading_class(match.group("opening"))
        anchor = (
            f'<a class="docfx-pdf-outline-marker" href="{uri}" '
            'aria-hidden="true" tabindex="-1"></a>'
        )
        return opening + match.group("body") + anchor + match.group("closing")

    instrumented = HEADING_RE.sub(replace_heading, content)
    if markers:
        style = (
            "<style>.docfx-pdf-outline-heading{position:relative!important}"
            ".docfx-pdf-outline-marker{position:absolute!important;inset:0!important;"
            "display:block!important;z-index:2147483647!important}</style>"
        )
        instrumented, count = STYLE_RE.subn(lambda match: style + match.group(0), instrumented, count=1)
        if count != 1:
            raise ValueError("Generated DocFX HTML is missing its closing head tag")
    return instrumented, markers


def _marker_from_annotation(annotation: object) -> str | None:
    action = annotation.get("/A")
    if action is None:
        return None
    action = action.get_object()
    uri = action.get("/URI")
    return str(uri) if uri is not None else None


def rewrite_pdf_outline(pdf_path: Path, markers: dict[str, HeadingMarker]) -> list[PdfHeading]:
    """Remove marker links and replace DocFX navigation bookmarks with heading bookmarks."""
    if not markers:
        raise ValueError("No headings were found in generated DocFX HTML")

    writer = PdfWriter(clone_from=str(pdf_path))
    headings: list[PdfHeading] = []
    found: set[str] = set()

    for page_number, page in enumerate(writer.pages):
        annotations = page.get("/Annots")
        if annotations is None:
            continue
        annotations = annotations.get_object()
        for reference in list(annotations):
            annotation = reference.get_object()
            uri = _marker_from_annotation(annotation)
            if not uri or not uri.startswith(MARKER_PREFIX):
                continue
            marker = markers.get(uri)
            if marker is None:
                raise ValueError(f"PDF contains an unknown temporary outline marker: {uri}")
            if uri in found:
                raise ValueError(f"PDF contains a duplicate temporary outline marker: {uri}")
            rectangle = annotation.get("/Rect")
            if rectangle is None or len(rectangle) != 4:
                raise ValueError(f"PDF outline marker has no usable page rectangle: {uri}")
            left = float(min(rectangle[0], rectangle[2]))
            top = float(max(rectangle[1], rectangle[3]))
            if left < 0 or top <= 0:
                raise ValueError(f"PDF outline marker has invalid page coordinates: {uri}")
            headings.append(PdfHeading(marker, page_number, left, top))
            found.add(uri)
            annotations.remove(reference)

    if not headings:
        raise ValueError("DocFX PDF contains no temporary heading links; refusing to publish an incomplete outline")
    missing = set(markers) - found
    if missing:
        raise ValueError(f"DocFX PDF is missing {len(missing)} of {len(markers)} heading markers")

    headings.sort(key=lambda heading: (heading.page_number, -heading.top, heading.left, heading.marker.order))
    writer.root_object.pop(NameObject("/Outlines"), None)
    outline_stack: list[tuple[int, object]] = []
    for heading in headings:
        while outline_stack and outline_stack[-1][0] >= heading.marker.level:
            outline_stack.pop()
        parent = outline_stack[-1][1] if outline_stack else None
        item = writer.add_outline_item(
            heading.marker.title,
            heading.page_number,
            parent=parent,
            fit=Fit.xyz(heading.left, heading.top),
        )
        outline_stack.append((heading.marker.level, item))

    file_descriptor, temporary_name = tempfile.mkstemp(suffix=".pdf", dir=pdf_path.parent)
    os.close(file_descriptor)
    temporary_path = Path(temporary_name)
    try:
        writer.write(temporary_path)
        processed = PdfReader(str(temporary_path))
        remaining_markers = [
            uri
            for page in processed.pages
            for annotation_ref in (page.get("/Annots") or [])
            if (uri := _marker_from_annotation(annotation_ref.get_object())) is not None
            and uri.startswith(MARKER_PREFIX)
        ]
        if remaining_markers:
            raise ValueError("Temporary outline links remain in the generated PDF")
        if not processed.outline:
            raise ValueError("Generated PDF has no heading bookmarks")
        os.replace(temporary_path, pdf_path)
    finally:
        temporary_path.unlink(missing_ok=True)
    return headings


def _instrument_output_html() -> tuple[dict[Path, bytes], dict[str, HeadingMarker]]:
    originals: dict[Path, bytes] = {}
    all_markers: dict[str, HeadingMarker] = {}
    run_id = uuid.uuid4().hex
    next_order = 0

    try:
        for html_path in sorted(OUTPUT_DIR.rglob("*.html")):
            original = html_path.read_bytes()
            content = original.decode("utf-8")
            instrumented, markers = instrument_html(content, next_order, run_id)
            if not markers:
                continue
            originals[html_path] = original
            html_path.write_bytes(instrumented.encode("utf-8"))
            all_markers.update((marker.uri, marker) for marker in markers)
            next_order += len(markers)
    except Exception:
        _restore_html(originals)
        raise
    return originals, all_markers


def _restore_html(originals: dict[Path, bytes]) -> None:
    for html_path, content in originals.items():
        html_path.write_bytes(content)


def main() -> None:
    originals: dict[Path, bytes] = {}
    try:
        originals, markers = _instrument_output_html()
        if not markers:
            raise RuntimeError(f"No HTML headings were found under {OUTPUT_DIR}")
        subprocess.run(["dotnet", "docfx", "pdf"], cwd=ROOT, check=True)
        headings = rewrite_pdf_outline(PDF_PATH, markers)
        print(f"Added {len(headings)} heading bookmarks to {PDF_PATH}")
    finally:
        _restore_html(originals)


if __name__ == "__main__":
    main()